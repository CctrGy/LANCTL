"""Terminal dimensions using caller-provided, lazily resolved dependencies."""


def columns(stream, fallback, *, get_stdout, get_viewport, get_size):
    stream = stream or get_stdout()
    if not getattr(stream, "isatty", lambda: False)():
        return None
    viewport = get_viewport()(stream)
    if viewport:
        return max(20, viewport[0])
    return max(20, get_size()(fallback=(fallback, 24)).columns)


def rows(stream, fallback, *, get_stdout, get_viewport, get_size):
    stream = stream or get_stdout()
    if not getattr(stream, "isatty", lambda: False)():
        return None
    viewport = get_viewport()(stream)
    if viewport:
        return max(6, viewport[1])
    return max(6, get_size()(fallback=(120, fallback)).lines)
