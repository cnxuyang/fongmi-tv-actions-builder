#!/usr/bin/env python3
"""Round 9 of the 5.9.3 media stubs (companion to add_593_stubs.py and
add_593_stubs_round4.py / round5.py / round6.py / round7.py / round8.py).

Main build #25 (run 48458048846, commit 57c048e) failed at
:lib-exoplayer:compileReleaseJavaWithJavac with 6 errors:

1. LibassSubtitleController 5-arg ctor: SecondaryTextOutput is not in
   androidx.media3.exoplayer.trackselection. It is in
   androidx.media3.exoplayer.text (the app's ExoPlayerSession imports it
   from there, and stubs-media.zip provides it at
   libraries/exoplayer/.../exoplayer/text/SecondaryTextOutput.java).
   Fixed in round7 itself (FQN corrected to exoplayer.text).
2. LibassSubtitleController 2-arg methods (round8): SubtitleTranscriptSession
   is not visible to lib-exoplayer. The class is declared in package
   androidx.media3.exoplayer.text, but stubs-media.zip places the file at
   libraries/mpvplayer/src/main/java/androidx/media3/exoplayer/text/
   SubtitleTranscriptSession.java, i.e. inside the mpvplayer module's
   source tree, which lib-exoplayer does not depend on. This round MOVES
   the file into the exoplayer module (same package, same FQN), where it
   belongs; the mpvplayer module (which depends on exoplayer) and the app
   keep seeing it, and lib-exoplayer can now see it too. The move runs
   after round7/round8, so the getExternalSubtitle / bindToSource members
   they inserted travel with the file.
3. CapturingAudioProcessor does not override AudioProcessor.reset().
   This round adds the (empty) reset() method. The zip's class already
   implements the other AudioProcessor methods; only reset() was missing.
"""
import os
import shutil
import sys

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
EXO_DIR = os.path.join(
    MEDIA, "libraries", "exoplayer", "src", "main", "java",
    "androidx", "media3", "exoplayer")
EXO_TEXT_DIR = os.path.join(EXO_DIR, "text")
TRANSCRIPT_SES = os.path.join(EXO_TEXT_DIR, "SubtitleTranscriptSession.java")
CAPTAP = os.path.join(EXO_DIR, "audio", "CapturingAudioProcessor.java")


def find_file(name):
    for root, _dirs, files in os.walk(os.path.join(MEDIA, "libraries")):
        if name in files:
            return os.path.join(root, name)
    return None


def resolve_path(primary):
    if os.path.exists(primary):
        return primary
    found = find_file(os.path.basename(primary))
    if found:
        print("located by search: %s -> %s" % (primary, found))
        return found
    return primary


def insert_member(path, marker, code):
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("skip (already present): %s :: %s" % (path, marker))
        return
    idx = text.rfind("}")
    if idx < 0:
        raise SystemExit("no closing brace in %s" % path)
    text = text[:idx] + "\n    " + code + "\n" + text[idx:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted: %s :: %s" % (path, marker))


def move_file(src, dst):
    """Move src to dst (creating parent dirs). Verifies the move."""
    if os.path.abspath(src) == os.path.abspath(dst):
        print("skip (already at destination): %s" % dst)
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    if not os.path.exists(dst):
        raise SystemExit("move failed, destination missing: %s" % dst)
    if os.path.exists(src):
        raise SystemExit("move failed, source still exists: %s" % src)
    print("moved: %s -> %s" % (src, dst))


def main():
    global TRANSCRIPT_SES, CAPTAP
    expected = [TRANSCRIPT_SES, CAPTAP]
    resolved = {}
    missing = []
    for path in expected:
        resolved[path] = resolve_path(path)
        if not os.path.exists(resolved[path]):
            missing.append(resolved[path])
    if missing:
        print("FAIL: expected media file not found:")
        for path in missing:
            print("  " + path)
        sys.exit(1)
    TRANSCRIPT_SES = resolved[TRANSCRIPT_SES]
    CAPTAP = resolved[CAPTAP]

    # --- Relocate SubtitleTranscriptSession into the exoplayer module ---
    # Its package is androidx.media3.exoplayer.text, but stubs-media.zip
    # places it under the mpvplayer module, invisible to lib-exoplayer.
    # Move it to libraries/exoplayer/.../text/ (same FQN). Round7/round8
    # already inserted getExternalSubtitle / bindToSource into it; the
    # move carries those members along.
    dst = os.path.join(EXO_TEXT_DIR, "SubtitleTranscriptSession.java")
    if os.path.abspath(TRANSCRIPT_SES) != os.path.abspath(dst):
        text = open(TRANSCRIPT_SES, encoding="utf-8").read()
        if "package androidx.media3.exoplayer.text;" not in text:
            raise SystemExit(
                "SubtitleTranscriptSession has an unexpected package: %s"
                % TRANSCRIPT_SES)
        for marker in ("getExternalSubtitle(androidx.media3.common.Format format)",
                       "bindToSource("):
            if marker not in text:
                raise SystemExit(
                    "SubtitleTranscriptSession missing %s (round7/round8 "
                    "did not run first?)" % marker)
        move_file(TRANSCRIPT_SES, dst)
        TRANSCRIPT_SES = dst
    else:
        print("SubtitleTranscriptSession already in the exoplayer module")

    # --- CapturingAudioProcessor: implement AudioProcessor.reset() ---
    insert_member(CAPTAP, "public void reset()",
                  "public void reset() { }")

    checks = [
        (TRANSCRIPT_SES, "package androidx.media3.exoplayer.text;"),
        (TRANSCRIPT_SES, "getExternalSubtitle(androidx.media3.common.Format format)"),
        (TRANSCRIPT_SES, "bindToSource("),
        (TRANSCRIPT_SES, "setContentEnabled("),
        (CAPTAP, "public void reset()"),
    ]
    # The moved file must be the only copy: no SubtitleTranscriptSession
    # left under the mpvplayer module (duplicate class otherwise).
    stray = os.path.join(
        MEDIA, "libraries", "mpvplayer", "src", "main", "java",
        "androidx", "media3", "exoplayer", "text",
        "SubtitleTranscriptSession.java")
    if os.path.exists(stray):
        print("FAIL: stray SubtitleTranscriptSession still in mpvplayer: %s" % stray)
        sys.exit(1)
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            print("FAIL: %s missing %s" % (path, marker))
            sys.exit(1)
    print("OK round-9 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
