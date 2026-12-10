#!/usr/bin/env python3
"""Round 12 of the 5.9.3 media stubs (build #32 gap).

Build #32 (run 48472852596, commit 79852a2) failed at
:app:compileLeanbackReleaseJavaWithJavac with a single distinct error:
ExoMediaSourceFactory.java:191 ``components::replaceExternalSubtitle`` is an
invalid method reference because LibassPlaybackSession.MediaComponents has
no replaceExternalSubtitle(SubtitleConfiguration) method.

Round8 tried to add the whole MediaComponents class with insert_member
(marker "MediaComponents"), but the class already exists in the media tree
(stubs-media.zip) with the extractorsFactory/subtitleParserFactory fields
the app reads, so the whole-class insert skipped on the class name and the
check (which only looked for the class name) passed spuriously. Same
pattern as AudioPassthroughChange in round11.

This round inserts just the missing method into the existing nested
MediaComponents class (brace counting).
"""

import os
import sys


ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
EXO_DIR = os.path.join(
    MEDIA, "libraries", "exoplayer", "src", "main", "java",
    "androidx", "media3", "exoplayer",
)
LIBASS_DIR = os.path.join(EXO_DIR, "libass")
LIBASS_SES = os.path.join(LIBASS_DIR, "LibassPlaybackSession.java")


def find_file(name):
    for base, dirs, files in os.walk(os.path.join(MEDIA, "libraries")):
        if name in files:
            return os.path.join(base, name)
    return None


def resolve_path(primary):
    if os.path.isfile(primary):
        return primary
    found = find_file(os.path.basename(primary))
    if found:
        print("located by search:", os.path.basename(primary), "->", found)
        return found
    raise SystemExit("expected media file not found: " + primary)


def insert_into_nested(path, nested, marker, code):
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("skip (already present):", nested, "->", marker[:60])
        return
    start = text.find("class " + nested)
    if start < 0:
        raise SystemExit("nested class not found: " + nested + " in " + path)
    body_start = text.find("{", start)
    if body_start < 0:
        raise SystemExit("no opening brace for " + nested + " in " + path)
    depth = 0
    idx = body_start
    while idx < len(text):
        ch = text[idx]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        idx += 1
    if idx >= len(text):
        raise SystemExit("unbalanced braces in " + nested + " in " + path)
    text = text[:idx] + "\n" + code + text[idx:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted into nested:", nested, "->", code[:60])


def main():
    global LIBASS_SES
    LIBASS_SES = resolve_path(LIBASS_SES)
    expected = [LIBASS_SES]
    missing = [p for p in expected if not os.path.isfile(p)]
    if missing:
        raise SystemExit("expected media file(s) not found: " + ", ".join(missing))

    # --- LibassPlaybackSession.MediaComponents.replaceExternalSubtitle ---
    # The class already exists (with extractorsFactory/subtitleParserFactory);
    # round8's whole-class insert skipped on the class name. Add only the
    # missing method so components::replaceExternalSubtitle resolves.
    insert_into_nested(LIBASS_SES, "MediaComponents",
                       "void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)",
                       "public void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle) { }")

    checks = [
        (LIBASS_SES, "void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)"),
        (LIBASS_SES, "MediaComponents createMediaComponentsForSource("),
    ]
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            raise SystemExit("check failed: %s not in %s" % (marker, path))
    print("OK round-12 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
