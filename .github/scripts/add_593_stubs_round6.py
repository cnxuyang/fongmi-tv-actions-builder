#!/usr/bin/env python3
"""Round 6 of the 5.9.3 media stubs (companion to add_593_stubs.py,
add_593_stubs_round4.py and add_593_stubs_round5.py).

Main build #15 (run 48299702295) failed :app:compileLeanbackReleaseJavaWithJavac
with 8 "cannot find symbol" errors, 1 missing constructor and 1 incompatible
types error. All of them sit one layer deeper than build #12: javac had held
these back behind the earlier errors, so "no error in an earlier round" is not
evidence a member exists. This round adds exactly what build #15 asked for:

  - AudioPcmSource: stream() -> Stream, called by AudioSubtitleTranslation
    (tap.stream(); Stream itself came from round 4);
  - TimedPcmBuffer: the public field token (Object), read by
    AudioSubtitleTranslation (queue.token != captureToken), plus
    setInputListener(LongConsumer), clearInputListener(LongConsumer),
    hasOverflowed() -> boolean, peek() -> Chunk and remove(), called by
    AudioTranslationProbe / RealtimeAudioTranslation (Chunk itself came
    from round 4);
  - Pcm16MonoConverter: the (AudioProcessor.AudioFormat, int) constructor,
    called by RealtimeAudioTranslation (the no-arg constructor stays);
  - DefaultSubtitleContentLoader (lib-exoplayer text package, provided by
    stubs-media.zip, not by round 1): the 2-argument constructor
    (DataSource.Factory, BooleanSupplier) and readFile(Uri) -> byte[],
    called by SubtitleFileContent. The 2nd argument is the method reference
    cancellation::isCancelled, a no-arg method returning boolean, so the
    parameter type is BooleanSupplier. load(MediaItem, Uri, Format) is NOT
    added here: build #15 reported no error for it, so the zip's loader
    already has it, and adding a duplicate would fail the build.

The AudioClipReader constructor fix (2nd parameter is a MediaSource.Factory,
not a DataSource.Factory) went into round 5 itself (commit fc1cebc), not
into this round.

Every insertion is guarded by a marker check, so a file already provided by
stubs-media.zip keeps its own members and only gains the missing ones;
nothing is overwritten and no file is replaced wholesale. All added fields
are non-final so no-arg constructors stay valid (cf. the build #10
definite-assignment failure). Types are written fully qualified in the
inserted code, so no imports have to be guessed. These are compile-time
stubs only: the methods return null / false / 0 and do nothing at runtime.
"""

import os

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
COMMON = os.path.join(
    "libraries", "common", "src", "main", "java",
    "androidx", "media3", "common")
AUDIO = os.path.join(COMMON, "audio")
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


def main():
    pcm_source = os.path.join(MEDIA, AUDIO, "AudioPcmSource.java")
    timed_buffer = os.path.join(MEDIA, AUDIO, "TimedPcmBuffer.java")
    converter = os.path.join(MEDIA, AUDIO, "Pcm16MonoConverter.java")
    loader = os.path.join(MEDIA, TEXT, "DefaultSubtitleContentLoader.java")
    for path in (pcm_source, timed_buffer, converter, loader):
        if not os.path.exists(path):
            raise SystemExit(
                "FAIL: file missing, expected it in the media checkout: "
                + path)
    insert_member(
        pcm_source, "public Stream stream() { return null; }",
        "\n    public Stream stream() { return null; }\n")
    insert_member(
        timed_buffer, "public Object token;",
        "\n    public Object token;\n")
    insert_member(
        timed_buffer,
        "public void setInputListener(java.util.function.LongConsumer "
        "listener) {}",
        "\n    public void setInputListener(java.util.function.LongConsumer "
        "listener) {}\n")
    insert_member(
        timed_buffer,
        "public void clearInputListener(java.util.function.LongConsumer "
        "listener) {}",
        "\n    public void clearInputListener(java.util.function.LongConsumer "
        "listener) {}\n")
    insert_member(
        timed_buffer, "public boolean hasOverflowed() { return false; }",
        "\n    public boolean hasOverflowed() { return false; }\n")
    insert_member(
        timed_buffer, "public Chunk peek() { return null; }",
        "\n    public Chunk peek() { return null; }\n")
    insert_member(
        timed_buffer, "public void remove() {}",
        "\n    public void remove() {}\n")
    insert_member(
        converter,
        "public Pcm16MonoConverter(androidx.media3.common.audio."
        "AudioProcessor.AudioFormat format, int sampleRate) {}",
        "\n    public Pcm16MonoConverter(androidx.media3.common.audio."
        "AudioProcessor.AudioFormat format, int sampleRate) {}\n")
    insert_member(
        loader,
        "public DefaultSubtitleContentLoader(androidx.media3.datasource."
        "DataSource.Factory factory, java.util.function.BooleanSupplier "
        "isCancelled) {}",
        "\n    public DefaultSubtitleContentLoader(androidx.media3.datasource."
        "DataSource.Factory factory, java.util.function.BooleanSupplier "
        "isCancelled) {}\n")
    insert_member(
        loader, "public byte[] readFile(android.net.Uri uri) { return null; }",
        "\n    public byte[] readFile(android.net.Uri uri) { return null; }\n")
    checks = [
        (pcm_source, "public Stream stream() { return null; }"),
        (timed_buffer, "public Object token;"),
        (timed_buffer,
         "public void setInputListener(java.util.function.LongConsumer "
         "listener) {}"),
        (timed_buffer,
         "public void clearInputListener(java.util.function.LongConsumer "
         "listener) {}"),
        (timed_buffer, "public boolean hasOverflowed() { return false; }"),
        (timed_buffer, "public Chunk peek() { return null; }"),
        (timed_buffer, "public void remove() {}"),
        (converter,
         "public Pcm16MonoConverter(androidx.media3.common.audio."
         "AudioProcessor.AudioFormat format, int sampleRate) {}"),
        (loader,
         "public DefaultSubtitleContentLoader(androidx.media3.datasource."
         "DataSource.Factory factory, java.util.function.BooleanSupplier "
         "isCancelled) {}"),
        (loader, "public byte[] readFile(android.net.Uri uri) "
         "{ return null; }"),
    ]
    for path, marker in checks:
        if marker not in _read(path):
            raise SystemExit(f"FAIL: {marker} missing from {path}")
    print("OK round-6 5.9.3 media stubs added")


if __name__ == "__main__":
    main()
