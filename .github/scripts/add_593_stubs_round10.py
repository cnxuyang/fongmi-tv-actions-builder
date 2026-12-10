#!/usr/bin/env python3
"""Round 10 of the 5.9.3 media stubs (companion to add_593_stubs.py and
add_593_stubs_round4.py / round5.py / round6.py / round7.py / round8.py /
round9.py).

Main build #26 (run 48460752799, commit 577e7d1) failed at
:lib-exoplayer:compileReleaseJavaWithJavac with exactly 4 errors:

1. SubtitleTranscriptSession.java (moved into the exoplayer module by
   round9) still imports androidx.media3.mpvplayer.MpvSubtitleContentLoader
   and declares setLoader(MpvSubtitleContentLoader). The exoplayer module
   does not depend on the mpvplayer module, so that package is invisible
   here. This round removes the import and widens the setLoader parameter
   to java.lang.Object (any caller passing a loader still compiles).
2. SubtitleTranscriptSession.java calls new SubtitleTranscript() (no args),
   but round8 added only a (MediaItem) ctor, which removed the implicit
   default ctor. This round adds an explicit no-arg ctor to
   SubtitleTranscript (alongside the (MediaItem) one).
3. CapturingAudioProcessor does not implement the AudioProcessor interface
   methods. javac reports only one missing method per class at a time
   (reset() in build #25, isEnded() in build #26), so this round adds ALL
   of them at once: configure, isActive, queueInput, queueEndOfStream,
   getOutput, isEnded, flush and reset. Signatures verified against
   androidx.media3.common.audio.AudioProcessor (fongmi_media
   release-1.11.0-fongmi): configure throws UnhandledAudioFormatException;
   flush() and flush(StreamMetadata) are default methods, so only the
   no-arg flush() is added (as a no-op, since the default throws).
   insert_member skips a method whose declaration marker is already
   present, so re-running is safe.
"""
import os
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
TRANSCRIPT = os.path.join(EXO_TEXT_DIR, "SubtitleTranscript.java")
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


def replace_once(path, old, new):
    """Replace the first occurrence of old with new; skip if absent."""
    text = open(path, encoding="utf-8").read()
    if old not in text:
        print("skip (not present): %s :: %s" % (path, old))
        return
    text = text.replace(old, new, 1)
    open(path, "w", encoding="utf-8").write(text)
    print("replaced: %s :: %s -> %s" % (path, old, new))


def main():
    global TRANSCRIPT_SES, TRANSCRIPT, CAPTAP
    expected = [TRANSCRIPT_SES, TRANSCRIPT, CAPTAP]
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
    TRANSCRIPT = resolved[TRANSCRIPT]
    CAPTAP = resolved[CAPTAP]

    # --- SubtitleTranscriptSession: drop the mpvplayer dependency ---
    # The file now lives in the exoplayer module (round9 moved it), but it
    # still imports MpvSubtitleContentLoader and takes it in setLoader.
    # Remove the import and widen the parameter to Object; callers pass a
    # loader (an Object) either way, so they keep compiling.
    replace_once(TRANSCRIPT_SES,
                 "import androidx.media3.mpvplayer.MpvSubtitleContentLoader;",
                 "")
    replace_once(TRANSCRIPT_SES,
                 "MpvSubtitleContentLoader loader",
                 "java.lang.Object loader")
    ses_text = open(TRANSCRIPT_SES, encoding="utf-8").read()
    if "MpvSubtitleContentLoader" in ses_text:
        raise SystemExit(
            "SubtitleTranscriptSession still references "
            "MpvSubtitleContentLoader: %s" % TRANSCRIPT_SES)

    # --- SubtitleTranscript: restore the no-arg ctor ---
    # Round8 added only a (MediaItem) ctor, which removed the implicit
    # default ctor, but SubtitleTranscriptSession calls new SubtitleTranscript().
    insert_member(TRANSCRIPT, "public SubtitleTranscript()",
                  "public SubtitleTranscript() { }")

    # --- CapturingAudioProcessor: implement all AudioProcessor methods ---
    # Markers use the return type + method name so a delegating call such
    # as processor.isEnded() does not count as the declaration.
    insert_member(CAPTAP, "AudioFormat configure(",
                  "public androidx.media3.common.audio.AudioProcessor.AudioFormat configure(androidx.media3.common.audio.AudioProcessor.AudioFormat inputAudioFormat) throws androidx.media3.common.audio.AudioProcessor.UnhandledAudioFormatException { return inputAudioFormat; }")
    insert_member(CAPTAP, "boolean isActive()",
                  "public boolean isActive() { return false; }")
    insert_member(CAPTAP, "void queueInput(",
                  "public void queueInput(java.nio.ByteBuffer inputBuffer) { }")
    insert_member(CAPTAP, "void queueEndOfStream()",
                  "public void queueEndOfStream() { }")
    insert_member(CAPTAP, "ByteBuffer getOutput()",
                  "public java.nio.ByteBuffer getOutput() { return androidx.media3.common.audio.AudioProcessor.EMPTY_BUFFER; }")
    insert_member(CAPTAP, "boolean isEnded()",
                  "public boolean isEnded() { return false; }")
    insert_member(CAPTAP, "void flush()",
                  "public void flush() { }")
    insert_member(CAPTAP, "void reset()",
                  "public void reset() { }")

    checks = [
        (TRANSCRIPT_SES, "setLoader(java.lang.Object loader)"),
        (TRANSCRIPT_SES, "getExternalSubtitle(androidx.media3.common.Format format)"),
        (TRANSCRIPT_SES, "bindToSource("),
        (TRANSCRIPT_SES, "setContentEnabled("),
        (TRANSCRIPT, "public SubtitleTranscript()"),
        (TRANSCRIPT, "SubtitleTranscript(androidx.media3.common.MediaItem"),
        (CAPTAP, "AudioFormat configure("),
        (CAPTAP, "boolean isActive()"),
        (CAPTAP, "void queueInput("),
        (CAPTAP, "void queueEndOfStream()"),
        (CAPTAP, "ByteBuffer getOutput()"),
        (CAPTAP, "boolean isEnded()"),
        (CAPTAP, "void flush()"),
        (CAPTAP, "void reset()"),
    ]
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            print("FAIL: %s missing %s" % (path, marker))
            sys.exit(1)
    print("OK round-10 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
