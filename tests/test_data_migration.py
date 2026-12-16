import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lanctl.core.data_migration import ensure_data_layout, migrate_config_paths
from lanctl.core.file_transaction import atomic_write_bytes, locked_file


class DataMigrationTests(unittest.TestCase):
    def test_explicit_secret_root_is_respected_by_layout_initializer(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary).resolve()
            data, secrets = base / "data", base / "private-secrets"
            with (
                patch(
                    "lanctl.core.data_migration.application_directory", return_value=base / "app"
                ),
                patch.dict(
                    "os.environ",
                    {"LANCTL_DATA_DIR": str(data), "LANCTL_SECRET_DIR": str(secrets)},
                    clear=True,
                ),
            ):
                self.assertEqual(ensure_data_layout(), data)
            self.assertTrue(secrets.is_dir())
            self.assertFalse((data / "access").exists())

    def test_interrupted_copy_does_not_import_the_source_completion_marker(self):
        with tempfile.TemporaryDirectory() as temporary:
            installed = Path(temporary).resolve() / "installed"
            legacy = installed / "data" / "lc"
            (legacy / "config").mkdir(parents=True)
            source_marker = legacy / "config" / "migration-v2.complete"
            source_marker.write_text("LANCTL-DATA-V2\n", encoding="ascii")
            (legacy / "z-notes.txt").write_text("preserved data", encoding="utf-8")
            target = Path(temporary).resolve() / "new-data"
            marker = target / "config" / "migration-v2.complete"

            def interrupted(path, content):
                if path == target / "z-notes.txt":
                    raise OSError("interrupted legacy copy")
                return atomic_write_bytes(path, content)

            with (
                patch("lanctl.core.data_migration.application_directory", return_value=installed),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(target)}, clear=True),
            ):
                with (
                    patch("lanctl.core.data_migration.atomic_write_bytes", side_effect=interrupted),
                    self.assertRaisesRegex(OSError, "interrupted legacy copy"),
                ):
                    ensure_data_layout()
                self.assertFalse(marker.exists())
                ensure_data_layout()
            self.assertEqual((target / "z-notes.txt").read_text(encoding="utf-8"), "preserved data")
            self.assertTrue(marker.is_file())
            self.assertEqual(source_marker.read_text(encoding="ascii"), "LANCTL-DATA-V2\n")

    def test_live_legacy_locks_are_not_migrated_as_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            installed = Path(temporary).resolve() / "installed"
            legacy = installed / "data" / "lc"
            legacy.mkdir(parents=True)
            (legacy / "notes.txt").write_text("preserved data", encoding="utf-8")
            target = Path(temporary).resolve() / "new-data"
            with (
                patch("lanctl.core.data_migration.application_directory", return_value=installed),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(target)}, clear=True),
                locked_file(legacy / "config" / "migration-v2.complete"),
            ):
                ensure_data_layout()
            self.assertEqual((target / "notes.txt").read_text(encoding="utf-8"), "preserved data")
            self.assertTrue((target / "config" / "migration-v2.complete").is_file())
            self.assertTrue((legacy / "config" / "migration-v2.complete.lock").is_file())
            self.assertFalse(list(target.rglob("*.lock.lock")))

    def test_clean_install_creates_complete_valid_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "lanctl-data"
            with (
                patch(
                    "lanctl.core.data_migration.application_directory", return_value=Path(temporary)
                ),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(root)}, clear=True),
            ):
                current = ensure_data_layout()

            self.assertEqual(current, root.resolve())
            for relative in (
                "config/icons",
                "config/languages",
                "logs",
                "plugins/storage",
                "projects/workspaces",
                "automation",
                "access",
            ):
                self.assertTrue((root / relative).is_dir(), relative)

            for relative in (
                "config/config.json",
                "projects/workspaces/default/database/devices.json",
                "projects/workspaces/default/database/groups.json",
                "automation/recurrent-elements.json",
                "plugins/registry.json",
                "automation/wol-sequences.json",
                "projects/workspaces/default/monitoring/sessions.json",
                "projects/workspaces/default/monitoring/incidents.json",
                "projects/workspaces/default/monitoring/profiles.json",
                "projects/workspaces/default/monitoring/assignments.json",
                "config/cisco_profiles.json",
                "projects/workspaces/default/physical/idf.db",
            ):
                with self.subTest(relative=relative):
                    json.loads((root / relative).read_text(encoding="utf-8"))
            physical = json.loads(
                (root / "projects/workspaces/default/physical/idf.db").read_text(encoding="utf-8")
            )
            self.assertEqual(physical["format"], "LANWRE-IDF-DB")
            config = json.loads((root / "config/config.json").read_text(encoding="utf-8"))
            self.assertEqual(config["schemaVersion"], 2)
            self.assertEqual(
                config["projects"]["workspace"]["databases"]["devices"],
                "data/lc/projects/workspaces/default/database/devices.json",
            )
            expected_documents = {
                "automation/recurrent-elements.json": "lanctl.recurrent-elements",
                "automation/wol-sequences.json": "lanctl.wol-sequences",
                "config/cisco_profiles.json": "lanctl.cisco-profiles",
                "projects/workspaces/default/monitoring/profiles.json": ("lanctl.monitor-profiles"),
                "projects/workspaces/default/monitoring/assignments.json": (
                    "lanctl.monitor-assignments"
                ),
            }
            for relative, document_type in expected_documents.items():
                with self.subTest(document=relative):
                    document = json.loads((root / relative).read_text(encoding="utf-8"))
                    self.assertEqual(document["schemaVersion"], 1)
                    self.assertEqual(document["documentType"], document_type)

    def test_bootstrap_does_not_overwrite_existing_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "lanctl-data"
            database = root / "database/devices.json"
            database.parent.mkdir(parents=True)
            database.write_text('[{"IP":"192.0.2.1","MAC":"00:11:22:33:44:55"}]', encoding="utf-8")
            with (
                patch(
                    "lanctl.core.data_migration.application_directory", return_value=Path(temporary)
                ),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(root)}, clear=False),
            ):
                ensure_data_layout()
            self.assertIn("192.0.2.1", database.read_text(encoding="utf-8"))

    def test_misplaced_recurrent_elements_are_recovered_into_automation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "lanctl-data"
            root.mkdir(parents=True)
            (root / "recurrent-elements.json").write_text('[{"MAC":"00:11:22:33:44:55"}]')
            with (
                patch(
                    "lanctl.core.data_migration.application_directory", return_value=Path(temporary)
                ),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(root)}, clear=False),
            ):
                ensure_data_layout()
            recovered = root / "automation/recurrent-elements.json"
            document = json.loads(recovered.read_text(encoding="utf-8"))
            self.assertEqual(document["documentType"], "lanctl.recurrent-elements")
            self.assertEqual(document["elements"][0]["MAC"], "00:11:22:33:44:55")

    def test_legacy_directory_is_copied_without_deleting_original(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            legacy = root / "data/als"
            legacy.mkdir(parents=True)
            (legacy / "devices.json").write_text("legacy", encoding="utf-8")
            with (
                patch("lanctl.core.data_migration.application_directory", return_value=root),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(root / "data/lc")}, clear=False),
            ):
                current = ensure_data_layout()
            self.assertEqual(current, (root / "data/lc").resolve())
            self.assertEqual((root / "data/lc/database/devices.json").read_text(), "legacy")
            self.assertTrue(legacy.exists())

    def test_conflicting_legacy_file_stops_migration_without_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data/als").mkdir(parents=True)
            (root / "data/lc").mkdir(parents=True)
            (root / "data/als/devices.json").write_text("old", encoding="utf-8")
            (root / "data/lc/database").mkdir(parents=True)
            (root / "data/lc/database/devices.json").write_text("new", encoding="utf-8")
            with (
                patch("lanctl.core.data_migration.application_directory", return_value=root),
                patch.dict("os.environ", {"LANCTL_DATA_DIR": str(root / "data/lc")}, clear=False),
                self.assertRaisesRegex(ValueError, "conflictos"),
            ):
                ensure_data_layout()
            self.assertEqual((root / "data/lc/database/devices.json").read_text(), "new")
            self.assertEqual((root / "data/als/devices.json").read_text(), "old")

    def test_paths_inside_configuration_are_migrated_recursively(self):
        value = {"database": "data/als/devices.json", "items": [r"data\als\log"]}
        self.assertEqual(
            migrate_config_paths(value),
            {"database": "data/lc/devices.json", "items": [r"data\lc\log"]},
        )

    @unittest.skipUnless(sys.platform == "win32", "semántica Windows")
    def test_installed_legacy_data_is_copied_out_of_program_files(self):
        import lanctl.core.paths as paths

        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            installed = base / "Program Files/LANCTL"
            legacy = installed / "data/lc"
            legacy.mkdir(parents=True)
            (legacy / "devices.json").write_text("legacy", encoding="utf-8")
            program_data = base / "ProgramData"
            local_data = base / "LocalAppData"
            with (
                patch.object(paths.sys, "frozen", True, create=True),
                patch.object(paths.sys, "executable", str(installed / "LANCTL.exe")),
                patch.object(paths.platform, "system", return_value="Windows"),
                patch.dict(
                    "os.environ",
                    {"PROGRAMDATA": str(program_data), "LOCALAPPDATA": str(local_data)},
                    clear=True,
                ),
            ):
                ensure_data_layout()
            self.assertEqual((program_data / "LANCTL/database/devices.json").read_text(), "legacy")
            self.assertTrue((legacy / "devices.json").exists())
            self.assertFalse((installed / "data/lc/database").exists())


if __name__ == "__main__":
    unittest.main()
