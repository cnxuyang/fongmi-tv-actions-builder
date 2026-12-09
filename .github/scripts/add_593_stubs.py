#!/usr/bin/env python3
"""Add compile-time stubs for FongMi-private Media3 APIs used by the FongMi/TV
5.9.3 app but missing from yangxw8820/fongmi_media (release-1.11.0-fongmi) and
from lvsehuiyicm's stubs-media.zip.

Main build #8 failed at :app:compileLeanbackReleaseJavaWithJavac with 100x
"cannot find symbol" for these classes. The stubs only provide the types the
app references so the app compiles; methods are no-ops returning null/0/false.
The real implementations are not public. One exception:
FfmpegMotionInterpolationController is fetched as real source from
zhoujck/DIY_TvBox (the same source build-aars.yml already uses for the
decoder-ffmpeg AAR), because its nested FormatSupport/OutputState types are
used by the app's motion-interpolation settings UI.
"""

import os
import sys
import urllib.request

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
SRC = os.path.join(ROOT, "src")

NOTE = (
    "// Stub for a FongMi-private Media3 API used by the FongMi/TV 5.9.3 app.\n"
    "// The real implementation is not public; this compile-time stub only\n"
    "// provides the types the app references. Methods are no-ops.\n"
)


def stub(package, name, body=""):
    return (
        "package %s;\n\n%s\npublic class %s {\n  public %s() {}\n%s}\n"
        % (package, NOTE, name, name, body)
    )


def nested(name):
    return "  public static class %s {\n    public %s() {}\n  }\n" % (name, name)


LIBASS = (
    "package androidx.media3.exoplayer.libass;\n\n"
    + NOTE
    + "\nimport java.io.File;\n"
    "import java.io.IOException;\n"
    "import java.util.Collections;\n"
    "import java.util.List;\n\n"
    "public class LibassFontFile {\n"
    "  public LibassFontFile() {}\n\n"
    "  public static String getFamilyName(File file) throws IOException {\n"
    "    return null;\n"
    "  }\n\n"
    "  public static List<Face> listFaces(File file) {\n"
    "    return Collections.emptyList();\n"
    "  }\n\n"
    "  public static class Face {\n"
    "    public Face() {}\n"
    "  }\n"
    "}\n"
)

STUBS = {
    "libraries/common/src/main/java/androidx/media3/common/util/TrackSelectionRestorer.java":
        stub("androidx.media3.common.util", "TrackSelectionRestorer"),
    "libraries/common/src/main/java/androidx/media3/common/util/TrackSelectionMatcher.java":
        stub("androidx.media3.common.util", "TrackSelectionMatcher"),
    "libraries/common/src/main/java/androidx/media3/common/util/AndroidFontConfig.java":
        stub("androidx.media3.common.util", "AndroidFontConfig"),
    "libraries/common/src/main/java/androidx/media3/common/TimeshiftTimeline.java":
        stub("androidx.media3.common", "TimeshiftTimeline"),
    "libraries/common/src/main/java/androidx/media3/common/audio/AudioPcmSource.java":
        stub("androidx.media3.common.audio", "AudioPcmSource", nested("Stream")),
    "libraries/common/src/main/java/androidx/media3/common/audio/PlaybackPcmCapture.java":
        stub("androidx.media3.common.audio", "PlaybackPcmCapture", nested("Status")),
    "libraries/common/src/main/java/androidx/media3/common/audio/BufferedPlaybackPcmCapture.java":
        stub("androidx.media3.common.audio", "BufferedPlaybackPcmCapture"),
    "libraries/common/src/main/java/androidx/media3/common/audio/TimedPcmBuffer.java":
        stub("androidx.media3.common.audio", "TimedPcmBuffer", nested("Chunk")),
    "libraries/common/src/main/java/androidx/media3/common/audio/Pcm16MonoConverter.java":
        stub("androidx.media3.common.audio", "Pcm16MonoConverter"),
    "libraries/common/src/main/java/androidx/media3/common/text/SubtitleFontFile.java":
        stub("androidx.media3.common.text", "SubtitleFontFile"),
    "libraries/common/src/main/java/androidx/media3/common/text/WebvttWriter.java":
        stub("androidx.media3.common.text", "WebvttWriter"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/libass/LibassFontFile.java":
        LIBASS,
    "libraries/exoplayer_hls/src/main/java/androidx/media3/exoplayer/hls/HlsPlaybackTimeline.java":
        stub("androidx.media3.exoplayer.hls", "HlsPlaybackTimeline"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/SubtitleTrackInfo.java":
        stub("androidx.media3.exoplayer.text", "SubtitleTrackInfo", nested("LiveOutput")),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/MatroskaSubtitleFileReader.java":
        stub("androidx.media3.exoplayer.text", "MatroskaSubtitleFileReader"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/audio/CapturingAudioProcessor.java":
        stub("androidx.media3.exoplayer.audio", "CapturingAudioProcessor"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/audio/ExoAudioEffectController.java":
        stub("androidx.media3.exoplayer.audio", "ExoAudioEffectController"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/trackselection/PreloadAudioTrackSelection.java":
        stub("androidx.media3.exoplayer.trackselection", "PreloadAudioTrackSelection"),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/preload/PreloadedMediaItemQueue.java":
        stub("androidx.media3.exoplayer.source.preload", "PreloadedMediaItemQueue"),
    "libraries/effect/src/main/java/androidx/media3/effect/VideoAdjustmentController.java":
        stub("androidx.media3.effect", "VideoAdjustmentController"),
    "libraries/transformer/src/main/java/androidx/media3/transformer/AudioClipReader.java":
        stub("androidx.media3.transformer", "AudioClipReader"),
    "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvEdl.java":
        stub("androidx.media3.mpvplayer", "MpvEdl"),
}

NESTED = [
    (
        "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvPlayer.java",
        "AudioPassthroughChange",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        "  public static class AudioPassthroughChange {\n"
        "    public AudioPassthroughChange() {}\n"
        "  }\n",
    ),
    (
        "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvPlayer.java",
        "VideoOutputOption",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        "  public static class VideoOutputOption {\n"
        "    public VideoOutputOption() {}\n"
        "  }\n",
    ),
    (
        "libraries/common/src/main/java/androidx/media3/common/PlayerTransferState.java",
        "PlaybackSettings",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        "  public static class PlaybackSettings {\n"
        "    public PlaybackSettings() {}\n"
        "  }\n",
    ),
    (
        "libraries/extractor/src/main/java/androidx/media3/extractor/mkv/MatroskaExtractor.java",
        "CueIndex",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        "  public static class CueIndex {\n"
        "    public CueIndex() {}\n"
        "  }\n",
    ),
]


def write_stub(rel, content):
    path = os.path.join(MEDIA, rel)
    if os.path.exists(path):
        print("SKIP (already exists): %s" % rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    print("wrote %s" % rel)


def append_nested(rel, marker, code):
    path = os.path.join(MEDIA, rel)
    assert os.path.exists(path), "missing file to patch: %s" % rel
    text = open(path).read()
    if marker in text:
        print("SKIP nested %s already in %s" % (marker, rel))
        return
    stripped = text.rstrip()
    assert stripped.endswith("}"), "file does not end with }: %s" % rel
    text = stripped[:-1].rstrip() + "\n" + code + "}\n"
    open(path, "w").write(text)
    print("patched %s (+ nested %s)" % (rel, marker))


def fetch_ffmpeg_controller():
    dest = os.path.join(
        MEDIA,
        "libraries/decoder_ffmpeg/src/main/java/androidx/media3/decoder/ffmpeg/"
        "FfmpegMotionInterpolationController.java",
    )
    if os.path.exists(dest):
        print("SKIP FfmpegMotionInterpolationController already exists")
        return
    base = (
        "DIY/fongmi/app/src/main/java/androidx/media3/decoder/ffmpeg/"
        "FfmpegMotionInterpolationController.java"
    )
    for branch in ("main", "master"):
        url = (
            "https://raw.githubusercontent.com/zhoujck/DIY_TvBox/%s/%s" % (branch, base)
        )
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read().decode("utf-8")
        except Exception as e:
            print("fetch FfmpegMotionInterpolationController @%s failed: %s" % (branch, e))
            continue
        if "class FfmpegMotionInterpolationController" in data:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w") as f:
                f.write(data)
            print("fetched FfmpegMotionInterpolationController from DIY_TvBox@%s" % branch)
            return
        print("fetched FfmpegMotionInterpolationController @%s but content check failed" % branch)
    sys.exit("FAILED to fetch FfmpegMotionInterpolationController from zhoujck/DIY_TvBox")


def add_app_deps():
    path = os.path.join(SRC, "app/build.gradle")
    app = open(path).read()
    anchor = "    coreLibraryDesugaring libs.desugar"
    assert anchor in app, "coreLibraryDesugaring anchor not found in app/build.gradle"
    ins = ""
    for dep in ("effect", "decoder-ffmpeg"):
        line = "    implementation project(':lib-%s')\n" % dep
        if line not in app:
            ins += line
    if ins:
        app = app.replace(anchor, ins + anchor, 1)
        open(path, "w").write(app)
    print("added app deps for lib-effect / lib-decoder-ffmpeg (if missing)")


def main():
    for rel, content in STUBS.items():
        write_stub(rel, content)
    for rel, marker, code in NESTED:
        append_nested(rel, marker, code)
    fetch_ffmpeg_controller()
    add_app_deps()
    print("OK 5.9.3 media stubs added")


main()
