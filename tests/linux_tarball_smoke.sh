#!/usr/bin/env bash
# Native frozen checks on disposable CI runners, never on a developer machine.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_OS:-}" == Linux && "$(id -u)" != 0 ]]
archive="$(realpath "${1:?archive}")"
version="${2:?version}"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-(alpha|beta|rc)\.[0-9]+)?$ ]]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sandbox="$(mktemp -d -t lanctl-tarball-check.XXXXXXXX)"
trap 'rm -rf -- "$sandbox"' EXIT
unset LANCTL_DATA_DIR LANCTL_SECRET_DIR LANCTL_SERVICE_MODE LANCTL_DATA_SCOPE
export XDG_DATA_HOME="$sandbox/xdg-data" XDG_CONFIG_HOME="$sandbox/xdg-config"
mkdir "$sandbox/portable" "$sandbox/fixtures" "$sandbox/bin"
tar -xzf "$archive" -C "$sandbox/portable"
portable="$sandbox/portable/LANCTL"
test -f "$portable/LANCTL.portable"
"$portable/lanip" demo --output "$sandbox/portable-demo"
test -f "$portable/data/lanctl/config/config.json"

# Only downloads are substituted: the real bootstrap verifies the built archive
# and installs it as root, then the ordinary runner account must be able to use it.
artifact="$(basename "$archive")"
cp "$archive" "$sandbox/fixtures/$artifact"
(cd "$sandbox/fixtures" && sha256sum "$artifact" > SHA256SUMS.txt)
printf '{"tag_name":"v%s","draft":false}\n' "$version" > "$sandbox/fixtures/release.json"
cat > "$sandbox/bin/curl" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
url='' output=''
while (($#)); do
  case "$1" in
    -o) output="$2"; shift 2;;
    https://*) url="$1"; shift;;
    *) shift;;
  esac
done
case "$url" in
  "https://api.github.com/repos/CctrGy/LANCTL/releases/tags/v$LANCTL_TEST_VERSION") file=release.json;;
  "https://github.com/CctrGy/LANCTL/releases/download/v$LANCTL_TEST_VERSION/$LANCTL_TEST_ARTIFACT") file="$LANCTL_TEST_ARTIFACT";;
  "https://github.com/CctrGy/LANCTL/releases/download/v$LANCTL_TEST_VERSION/SHA256SUMS.txt") file=SHA256SUMS.txt;;
  *) echo "Unexpected download: $url" >&2; exit 2;;
esac
cp "$LANCTL_TEST_FIXTURES/$file" "$output"
SH
chmod 0755 "$sandbox/bin/curl"
target="/opt/lanctl-$version"
test ! -e "$target"
sudo env PATH="$sandbox/bin:$PATH" LANCTL_TEST_VERSION="$version" \
  LANCTL_TEST_ARTIFACT="$artifact" LANCTL_TEST_FIXTURES="$sandbox/fixtures" \
  bash "$root/install.sh" --version "$version" --tarball --yes
[[ "$(stat -c '%u:%a' "$target")" == 0:755 ]]
test ! -e "$target/LANCTL/LANCTL.portable"
for launcher in lanctl lanip lanwire lanmon lanrack lanaccess; do
  [[ "$(readlink "/usr/local/bin/$launcher")" == "$target/LANCTL/$launcher" ]]
  [[ "$("/usr/local/bin/$launcher" --version)" == *" $version" ]]
  "/usr/local/bin/$launcher" --help > /dev/null
done
"$target/LANCTL/lanip" demo --output "$sandbox/installed-demo"
test -f "$XDG_DATA_HOME/lanctl/config/config.json"
test ! -e "$target/LANCTL/data"
