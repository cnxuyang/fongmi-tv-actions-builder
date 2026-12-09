#!/usr/bin/env python3
"""Round 4 of the 5.9.3 media stubs (companion to add_593_stubs.py).

Main build #11 (run 48286276678) failed :app:compileLeanbackReleaseJavaWithJavac
with 13 errors, all "cannot find symbol" for four nested types that the 5.9.3
app code uses but neither yangxw8820/fongmi_media nor lvsehuiyicm's
stubs-media.zip provides:
  - androidx.media3.exoplayer.text.SubtitleTrackInfo.LiveOutput, an enum with
    NONE and BITMAP, plus the public liveOutput field read by PlayerManager;
  - androidx.media3.common.audio.AudioPcmSource.Stream, with queue(),
    generation(), format() and periodUid();
  - androidx.media3.common.audio.PlaybackPcmCapture.Status, an enum with
    AVAILABLE, PENDING, PASSTHROUGH, TUNNELING, NATIVE_CAPTURE_UNAVAILABLE
    and UNSUPPORTED_OUTPUT;
  - androidx.media3.common.audio.TimedPcmBuffer.Chunk, with startUs(),
    endUs() and pcm().

Everything else these classes need (stream()/capture()/drain(), getStatus(),
offer(), setInputListener()/clearInputListener(), hasOverflowed(), peek(),
remove(), the TimedPcmBuffer constructor taking the probe, the
BufferedPlaybackPcmCapture / CapturingAudioProcessor constructors and
MpvPlayer.getPlaybackPcmCapture()/getSubtitleTrackInfo()) already compiled in
build #11, so this script does NOT re-add them. It only inserts the missing
nested types (plus the liveOutput field). Every insertion is guarded by a
marker check, so a file already provided by stubs-media.zip keeps its own
methods and only gains the missing nested type; nothing is overwritten and
no file is replaced wholesale. All added fields are non-final so no-arg
constructors stay valid (cf. the build #10 definite-assignment failure).

Pcm16MonoConverter.encode()/finish() are the one exception: their call sites
pass a TimedPcmBuffer.Chunk, so build #11 could not prove they exist. They
are added only if the file has no byte[] encode()/finish() already; the
byte[] return type is forced by the call site queueEncodedAudio(byte[]).
"""

import os

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
AUDIO = os.path.join(
    "libraries", "common", "src", "main", "java",
    "androidx", "media3", "common", "audio")
TEXT = os.path.join(
    "libraries", "exoplayer", "src", "main", "java",
    "androidx", "media3", "exoplayer", "text")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def insert_member(path, marker, code):
    """Insert code before the final closing brace of the top-level type,
    unless marker is already present in the file."""
    text = _read(path)
    if marker in text:
        print(f"SKIP member already present in {path}: {marker}")
        return False
    idx = text.rfind("}")
    if idx < 0:
        raise SystemExit(f"FAIL: no closing brace in {path}")
    _write(path, text[:idx] + code + text[idx:])
    print(f"patched {path}: + {marker}")
    return True


LIVE_OUTPUT = """
    public enum LiveOutput {
        NONE, BITMAP
    }
"""

LIVE_OUTPUT_FIELD = """
    public LiveOutput liveOutput;
"""

STREAM = """
    public static class Stream {
        public TimedPcmBuffer queue() { return null; }
        public Object generation() { return null; }
        public AudioProcessor.AudioFormat format() { return null; }
        public Object periodUid() { return null; }
    }
"""

STATUS = """
    public enum Status {
        AVAILABLE, PENDING, PASSTHROUGH, TUNNELING,
        NATIVE_CAPTURE_UNAVAILABLE, UNSUPPORTED_OUTPUT
    }
"""

CHUNK = """
    public static class Chunk {
        public long startUs() { return 0; }
        public long endUs() { return 0; }
        public byte[] pcm() { return null; }
    }
"""

PCM16_METHODS = [
    ("byte[] encode(",
     "\n    public byte[] encode(byte[] pcm) { return null; }\n"),
    ("byte[] finish(",
     "\n    public byte[] finish() { return null; }\n"),
]


def main():
    subtitle = os.path.join(MEDIA, TEXT, "SubtitleTrackInfo.java")
    pcm_source = os.path.join(MEDIA, AUDIO, "AudioPcmSource.java")
    capture = os.path.join(MEDIA, AUDIO, "PlaybackPcmCapture.java")
    pcm_buffer = os.path.join(MEDIA, AUDIO, "TimedPcmBuffer.java")
    converter = os.path.join(MEDIA, AUDIO, "Pcm16MonoConverter.java")
    for path in (subtitle, pcm_source, capture, pcm_buffer, converter):
        if not os.path.exists(path):
            raise SystemExit(
                "FAIL: stub file missing, expected add_593_stubs.py to write it: "
                + path)
    insert_member(subtitle, "enum LiveOutput", LIVE_OUTPUT)
    insert_member(subtitle, "liveOutput", LIVE_OUTPUT_FIELD)
    insert_member(pcm_source, "class Stream", STREAM)
    insert_member(capture, "enum Status", STATUS)
    insert_member(pcm_buffer, "class Chunk", CHUNK)
    for marker, code in PCM16_METHODS:
        insert_member(converter, marker, code)
    checks = [
        (subtitle, "enum LiveOutput"),
        (subtitle, "liveOutput"),
        (pcm_source, "class Stream"),
        (capture, "enum Status"),
        (pcm_buffer, "class Chunk"),
        (converter, "byte[] encode("),
        (converter, "byte[] finish("),
    ]
    for path, marker in checks:
        if marker not in _read(path):
            raise SystemExit(f"FAIL: {marker} missing from {path}")
    print("OK round-4 5.9.3 media stubs added")


if __name__ == "__main__":
    main()
