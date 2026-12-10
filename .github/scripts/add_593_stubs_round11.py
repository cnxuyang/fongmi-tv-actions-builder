#!/usr/bin/env python3
"""Round 11 of the 5.9.3 media stubs (build #30 gaps).

Build #30 (run 48468559579, commit c2b0f8c) failed at
:app:compileLeanbackReleaseJavaWithJavac with 8 distinct errors. The four
return-type errors are fixed in round7 itself (commit c013adb):
addSubtitle/addSubtitleUnselected/setAudioEffectParameters now return
boolean, createTrackSelector now returns DecodeTrackSelector.
This round adds the two members that round7/round8 could not add:

1. MpvPlayer.AudioPassthroughChange fields. The base script
   add_593_stubs.py inserts an EMPTY nested class
   ``public static class AudioPassthroughChange {
   public AudioPassthroughChange() {} }`` into MpvPlayer.java, so round7's
   whole-class insert_member (marker "AudioPassthroughChange") always skips.
   The app (AudioSettingPanel.java:141/144) reads ``change.enabled``
   (boolean) and ``change.result`` (ListenableFuture<Void>). Insert both
   fields into the existing empty nested class (brace counting). The fields
   are non-final so the existing no-arg constructor stays valid.
2. SubtitleTranscript.replaceExternalSubtitle(SubtitleConfiguration).
   ExoMediaSourceFactory.java assigns ``transcript::replaceExternalSubtitle``
   to DefaultMediaSourceFactory.SideloadedSubtitleReplacementListener, but
   round8 only added registerExternalSubtitle() to SubtitleTranscript (and
   replaceExternalSubtitle() only to the interface and to MediaComponents).
   Add the method so the method reference resolves.
"""

import os
import sys


ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
MPV_DIR = os.path.join(
    MEDIA, "libraries", "mpvplayer", "src", "main", "java",
    "androidx", "media3", "mpvplayer",
)
EXO_DIR = os.path.join(
    MEDIA, "libraries", "exoplayer", "src", "main", "java",
    "androidx", "media3", "exoplayer",
)
MPV = os.path.join(MPV_DIR, "MpvPlayer.java")
TRANSCRIPT = os.path.join(EXO_DIR, "text", "SubtitleTranscript.java")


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


def insert_member(path, marker, code):
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("skip (already present):", os.path.basename(path), "->", marker[:60])
        return
    idx = text.rfind("}")
    if idx < 0:
        raise SystemExit("no closing brace in " + path)
    text = text[:idx] + "\n" + code + "\n" + text[idx:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted:", os.path.basename(path), "->", code[:60])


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
    global MPV, TRANSCRIPT
    MPV = resolve_path(MPV)
    TRANSCRIPT = resolve_path(TRANSCRIPT)
    expected = [MPV, TRANSCRIPT]
    missing = [p for p in expected if not os.path.isfile(p)]
    if missing:
        raise SystemExit("expected media file(s) not found: " + ", ".join(missing))

    # --- AudioPassthroughChange fields (nested in MpvPlayer) ---
    # The base script inserts an empty nested class; round7's whole-class
    # insert skips on the class name. Add the two fields the app reads.
    insert_into_nested(MPV, "AudioPassthroughChange",
                       "com.google.common.util.concurrent.ListenableFuture<Void> result;",
                       "public boolean enabled; public com.google.common.util.concurrent.ListenableFuture<Void> result;")

    # --- SubtitleTranscript.replaceExternalSubtitle ---
    # ExoMediaSourceFactory assigns transcript::replaceExternalSubtitle to
    # SideloadedSubtitleReplacementListener; round8 only added
    # registerExternalSubtitle here.
    insert_member(TRANSCRIPT, "void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)",
                  "public void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle) { }")

    checks = [
        (MPV, "public boolean enabled;"),
        (MPV, "com.google.common.util.concurrent.ListenableFuture<Void> result;"),
        (TRANSCRIPT, "void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)"),
        (TRANSCRIPT, "void registerExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)"),
    ]
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            raise SystemExit("check failed: %s not in %s" % (marker, path))
    print("OK round-11 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
