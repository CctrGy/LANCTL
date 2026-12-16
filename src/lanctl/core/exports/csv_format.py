"""CSV rendering with the caller's schema and serialization dependencies."""


def render_csv(rows, fields, *, get_io, get_csv, get_fields):
    buffer = get_io().StringIO(newline="")
    writer = get_csv().DictWriter(
        buffer,
        fieldnames=fields or get_fields(),
        lineterminator="\n",
        extrasaction="ignore",
    )
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()
