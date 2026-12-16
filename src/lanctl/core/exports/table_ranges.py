"""Visual table range boundary calculations."""


def range_boundaries(rows, section_ip_range, *, get_ipaddress):
    if not section_ip_range:
        return None, None
    try:
        raw_start, raw_end = section_ip_range.split("-", 1)
        start = get_ipaddress().IPv4Address(raw_start.strip())
        end = get_ipaddress().IPv4Address(raw_end.strip())
    except ValueError:
        return None, None

    indexes = set()
    for index, row in enumerate(rows):
        try:
            address = get_ipaddress().IPv4Address(str(row.get("IP", "")))
        except get_ipaddress().AddressValueError:
            continue
        if start <= address <= end:
            indexes.add(index)
    return (min(indexes), max(indexes)) if indexes else (None, None)
