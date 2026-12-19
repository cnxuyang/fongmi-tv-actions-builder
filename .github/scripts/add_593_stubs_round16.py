#!/usr/bin/env python3
"""Round 16: fix the last two 5.9.5 compile errors.

1. Fetcher.Session.fetchSegment: round14 inserted fetchSegment somewhere in
   Fetcher.java but not inside the Session interface (app @Override still
   fails). Brace-match the exact Session span and insert there.
2. DiskPreloadManager.Builder.setCacheKeyFactory: round15 inserted into a
   nested Builder, but app still cannot find it (file likely has two Builder
   classes). Pick the Builder span that contains setPriorityTaskManager,
   which the app chain proves is the right one.
Diagnostics are printed so a failure leaves evidence in the build log.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MEDIA = os.path.join(ROOT, "media")


def find_file(name):
    for base, _dirs, files in os.walk(os.path.join(MEDIA, "libraries")):
        if name in files:
            return os.path.join(base, name)
    raise SystemExit("media file not found: " + name)


def brace_span(text, open_idx):
    """Return (start, end) of the brace block whose '{' is at open_idx."""
    depth = 0
    i = open_idx
    while i < len(text):
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return open_idx, i
        i += 1
    raise SystemExit("unbalanced braces")


def decl_span(text, pattern):
    m = re.search(pattern, text)
    if not m:
        return None
    open_idx = text.index("{", m.end())
    return brace_span(text, open_idx)


def fix_fetcher():
    path = find_file("Fetcher.java")
    text = open(path, encoding="utf-8").read()
    print("Fetcher.java:", path)
    for i, line in enumerate(text.splitlines(), 1):
        if re.search(r"\b(interface|class|fetchSegment|Session)\b", line):
            print("  L%d: %s" % (i, line.strip()[:160]))
    span = decl_span(text, r"\binterface\s+Session\b")
    if span is None:
        raise SystemExit("interface Session not found in Fetcher.java")
    body = text[span[0]:span[1]]
    additions = ""
    if "fetchSegment" not in body:
        additions += (
            "\n    // Stub added for the FongMi/TV 5.9.5 app.\n"
            "    default java.util.List<androidx.media3.ui.danmaku.Danmaku> fetchSegment(\n"
            "        int segmentNumber) throws java.io.IOException {\n"
            "      return java.util.Collections.emptyList();\n"
            "    }\n"
        )
    if not re.search(r"\bcancel\s*\(", body):
        additions += (
            "\n    // Stub added for the FongMi/TV 5.9.5 app.\n"
            "    default void cancel() {}\n"
        )
    if not additions:
        print("fetchSegment and cancel already inside Session span; body follows:")
        print(body[:2000])
        return
    text = text[:span[1]] + additions + "  " + text[span[1]:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted into Fetcher.Session:", additions.count("Stub added"), "methods")


def fix_disk_preload():
    path = find_file("DiskPreloadManager.java")
    text = open(path, encoding="utf-8").read()
    print("DiskPreloadManager.java:", path)
    builders = []
    for m in re.finditer(r"\bclass\s+Builder\b", text):
        open_idx = text.index("{", m.end())
        span = brace_span(text, open_idx)
        body = text[span[0]:span[1]]
        builders.append((span, body))
        print("  Builder at %d: setPriorityTaskManager=%s setCacheKeyFactory=%s"
              % (m.start(), "setPriorityTaskManager" in body,
                 "setCacheKeyFactory" in body))
    if not builders:
        raise SystemExit("no Builder class in DiskPreloadManager.java")
    target = None
    for span, body in builders:
        if "setPriorityTaskManager" in body:
            target = (span, body)
            break
    if target is None:
        target = builders[0]
        print("  WARNING: no Builder contains setPriorityTaskManager; using first")
    span, body = target
    if "setCacheKeyFactory" in body:
        print("setCacheKeyFactory already in target Builder")
        return
    code = (
        "\n    // Stub added for the FongMi/TV 5.9.5 app.\n"
        "    public Builder setCacheKeyFactory(\n"
        "        androidx.media3.datasource.cache.CacheKeyFactory cacheKeyFactory) {\n"
        "      return this;\n"
        "    }\n  "
    )
    text = text[:span[1]] + code + text[span[1]:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted setCacheKeyFactory into DiskPreloadManager.Builder")


def main():
    fix_fetcher()
    fix_disk_preload()
    print("OK round-16 stubs added")


if __name__ == "__main__":
    main()
