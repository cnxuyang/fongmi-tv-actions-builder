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

Main build #9 cut the errors from 100 to 7 and exposed four more gaps, fixed
in this revision: the nested CueIndex type was skipped because
MatroskaExtractor.java already contains the substring "CueIndex" (a local
variable bestCueIndex), so the skip check now looks for "class CueIndex";
lvsehuiyicm's LibassFontFile stub has no nested Face type, which
ExternalFont.getFaceLabel needs; TrackSelectionRestorer has no nested
Selection type, which TrackUtil.toTrackRestoration returns; and
DefaultExtractorsFactory has no setMatroskaCueIndex method, which
ExoMediaSourceFactory calls. CueIndex/Face/Selection now also carry the
constructors and fields the app actually uses (CueIndex(Uri) + uri,
Face.index/inCollection/familyName/styleName, Selection(type, secondary,
selected, overrideResolver)).

Main build #10 then failed at :lib-common:compileReleaseJavaWithJavac:
"variable type might not have been initialized" on Selection's no-arg
constructor. The stub fields were declared final but the no-arg constructor
assigned none of them, which javac's definite-assignment check rejects. The
stub fields are therefore NOT final (CueIndex.uri likewise), so the no-arg
constructors compile; the multi-arg constructors still set every field.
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
    "    public int index;\n"
    "    public boolean inCollection;\n"
    "    public String familyName;\n"
    "    public String styleName;\n\n"
    "    public Face() {}\n\n"
    "    public Face(int index, boolean inCollection, String familyName, String styleName) {\n"
    "      this.index = index;\n"
    "      this.inCollection = inCollection;\n"
    "      this.familyName = familyName;\n"
    "      this.styleName = styleName;\n"
    "    }\n"
    "  }\n"
    "}\n"
)

STUBS = {
    "libraries/common/src/main/java/androidx/media3/common/util/TrackSelectionMatcher.java": stub(
        "androidx.media3.common.util", "TrackSelectionMatcher"
    ),
    "libraries/common/src/main/java/androidx/media3/common/util/AndroidFontConfig.java": stub(
        "androidx.media3.common.util", "AndroidFontConfig"
    ),
    "libraries/common/src/main/java/androidx/media3/common/TimeshiftTimeline.java": stub(
        "androidx.media3.common", "TimeshiftTimeline"
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/AudioPcmSource.java": stub(
        "androidx.media3.common.audio", "AudioPcmSource"
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/PlaybackPcmCapture.java": stub(
        "androidx.media3.common.audio", "PlaybackPcmCapture"
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/BufferedPlaybackPcmCapture.java": stub(
        "androidx.media3.common.audio", "BufferedPlaybackPcmCapture"
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/TimedPcmBuffer.java": stub(
        "androidx.media3.common.audio", "TimedPcmBuffer"
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/Pcm16MonoConverter.java": stub(
        "androidx.media3.common.audio", "Pcm16MonoConverter"
    ),
    "libraries/common/src/main/java/androidx/media3/common/text/SubtitleFontFile.java": stub(
        "androidx.media3.common.text", "SubtitleFontFile"
    ),
    "libraries/common/src/main/java/androidx/media3/common/text/WebvttWriter.java": stub(
        "androidx.media3.common.text", "WebvttWriter"
    ),
    "libraries/exoplayer_hls/src/main/java/androidx/media3/exoplayer/hls/HlsPlaybackTimeline.java": stub(
        "androidx.media3.exoplayer.hls", "HlsPlaybackTimeline"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/SubtitleTrackInfo.java": stub(
        "androidx.media3.exoplayer.text", "SubtitleTrackInfo"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/MatroskaSubtitleFileReader.java": stub(
        "androidx.media3.exoplayer.text", "MatroskaSubtitleFileReader"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/audio/CapturingAudioProcessor.java": stub(
        "androidx.media3.exoplayer.audio", "CapturingAudioProcessor"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/audio/ExoAudioEffectController.java": stub(
        "androidx.media3.exoplayer.audio", "ExoAudioEffectController"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/trackselection/PreloadAudioTrackSelection.java": stub(
        "androidx.media3.exoplayer.trackselection", "PreloadAudioTrackSelection"
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/preload/PreloadedMediaItemQueue.java": stub(
        "androidx.media3.exoplayer.source.preload", "PreloadedMediaItemQueue"
    ),
    "libraries/effect/src/main/java/androidx/media3/effect/VideoAdjustmentController.java": stub(
        "androidx.media3.effect", "VideoAdjustmentController"
    ),
    "libraries/transformer/src/main/java/androidx/media3/transformer/AudioClipReader.java": stub(
        "androidx.media3.transformer", "AudioClipReader"
    ),
    "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvEdl.java": stub(
        "androidx.media3.mpvplayer", "MpvEdl"
    ),
}

NESTED = [
    (
        "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvPlayer.java",
        "AudioPassthroughChange",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        + nested("AudioPassthroughChange"),
    ),
    (
        "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvPlayer.java",
        "VideoOutputOption",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        + nested("VideoOutputOption"),
    ),
    (
        "libraries/common/src/main/java/androidx/media3/common/PlayerTransferState.java",
        "PlaybackSettings",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        + nested("PlaybackSettings"),
    ),
    (
        "libraries/extractor/src/main/java/androidx/media3/extractor/mkv/MatroskaExtractor.java",
        "CueIndex",
        "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
        "  public static class CueIndex {\n"
        "    public android.net.Uri uri;\n\n"
        "    public CueIndex() {}\n\n"
        "    public CueIndex(android.net.Uri uri) {\n"
        "      this.uri = uri;\n"
        "    }\n"
        "  }\n",
    ),
]

# Nested Selection type for TrackSelectionRestorer, with the exact constructor
# the 5.9.3 app uses in TrackUtil.toTrackRestoration():
#   new Selection(type, isSecondary, isSelected, tracks -> ...)
# The 4th argument is a lambda (Tracks -> TrackSelectionOverride), so the
# parameter is declared as a Function with fully-qualified types to avoid
# depending on the imports of the file being patched.
# NOTE: the fields are deliberately NOT final: a final field left unassigned
# by the no-arg constructor fails javac's definite-assignment check (this is
# what failed build #10 at :lib-common:compileReleaseJavaWithJavac).
SELECTION_CODE = (
    "  // Stub nested type used by the FongMi/TV 5.9.3 app.\n"
    "  public static class Selection {\n"
    "    public int type;\n"
    "    public boolean secondary;\n"
    "    public boolean selected;\n"
    "    public java.util.function.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> overrideResolver;\n\n"
    "    public Selection() {}\n\n"
    "    public Selection(int type, boolean secondary, boolean selected,\n"
    "        java.util.function.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> overrideResolver) {\n"
    "      this.type = type;\n"
    "      this.secondary = secondary;\n"
    "      this.selected = selected;\n"
    "      this.overrideResolver = overrideResolver;\n"
    "    }\n\n"
    "    public int getType() {\n"
    "      return type;\n"
    "    }\n\n"
    "    public boolean isSecondary() {\n"
    "      return secondary;\n"
    "    }\n\n"
    "    public boolean isSelected() {\n"
    "      return selected;\n"
    "    }\n\n"
    "    public androidx.media3.common.TrackSelectionOverride resolveOverride(\n"
    "        androidx.media3.common.Tracks tracks) {\n"
    "      return overrideResolver == null ? null : overrideResolver.apply(tracks);\n"
    "    }\n"
    "  }\n"
)

# Full TrackSelectionRestorer stub (used only when the file does not exist at
# all). PlayerManager calls clear(), restore(...), cancel(...) and
# onTracksChanged(...) on it; see the app's PlayerManager for the signatures.
TRACK_RESTORER_FULL = (
    "package androidx.media3.common.util;\n\n"
    + NOTE
    + "\nimport androidx.media3.common.Player;\n"
    "import androidx.media3.common.TrackSelectionOverride;\n"
    "import androidx.media3.common.Tracks;\n"
    "import java.util.List;\n"
    "import java.util.function.Consumer;\n\n"
    "public class TrackSelectionRestorer {\n"
    "  public TrackSelectionRestorer() {}\n\n"
    "  public void clear() {}\n\n"
    "  public void cancel(int type, boolean secondary) {}\n\n"
    "  public void restore(Player player, List<Selection> selections,\n"
    "      Consumer<TrackSelectionOverride> restoreSecondarySubtitle) {}\n\n"
    "  public void onTracksChanged(Player player, Tracks tracks,\n"
    "      Consumer<TrackSelectionOverride> restoreSecondarySubtitle) {}\n\n"
    + SELECTION_CODE
    + "}\n"
)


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
    assert os.path.exists(path), "missing media file for nested stub: %s" % rel
    text = open(path).read()
    # Match the class declaration, not the bare name: MatroskaExtractor.java
    # already contains the substring "CueIndex" (local variable bestCueIndex).
    if ("class " + marker) in text:
        print("SKIP nested %s already in %s" % (marker, rel))
        return
    stripped = text.rstrip()
    assert stripped.endswith("}"), "file does not end with }: %s" % rel
    text = stripped[:-1].rstrip() + "\n" + code + "}\n"
    open(path, "w").write(text)
    print("patched %s (+ nested %s)" % (rel, marker))


def patch_default_extractors_factory():
    rel = "libraries/extractor/src/main/java/androidx/media3/extractor/DefaultExtractorsFactory.java"
    path = os.path.join(MEDIA, rel)
    if not os.path.exists(path):
        print("WARN %s not found, skip setMatroskaCueIndex patch" % rel)
        return
    text = open(path).read()
    if "setMatroskaCueIndex" in text:
        print("SKIP setMatroskaCueIndex already in %s" % rel)
        return
    code = (
        "\n  private @androidx.annotation.Nullable androidx.media3.extractor.mkv.MatroskaExtractor.CueIndex matroskaCueIndex;\n"
        "\n"
        "  public synchronized DefaultExtractorsFactory setMatroskaCueIndex(\n"
        "      @androidx.annotation.Nullable androidx.media3.extractor.mkv.MatroskaExtractor.CueIndex cueIndex) {\n"
        "    this.matroskaCueIndex = cueIndex;\n"
        "    return this;\n"
        "  }\n"
    )
    stripped = text.rstrip()
    assert stripped.endswith("}"), "file does not end with }: %s" % rel
    text = stripped[:-1].rstrip() + "\n" + code + "}\n"
    open(path, "w").write(text)
    print("patched %s (+ setMatroskaCueIndex)" % rel)


def fetch_ffmpeg_controller():
    rel = "libraries/decoder_ffmpeg/src/main/java/androidx/media3/decoder/ffmpeg/FfmpegMotionInterpolationController.java"
    path = os.path.join(MEDIA, rel)
    if os.path.exists(path):
        print("SKIP (already exists): %s" % rel)
        return
    for branch in ("main", "master"):
        url = (
            "https://raw.githubusercontent.com/zhoujck/DIY_TvBox/%s/"
            "DIY/fongmi/app/src/main/java/androidx/media3/decoder/ffmpeg/"
            "FfmpegMotionInterpolationController.java" % branch
        )
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                body = r.read().decode("utf-8")
        except Exception as e:  # noqa: BLE001 - try the next branch
            print("fetch %s failed: %s" % (branch, e))
            continue
        if "class FfmpegMotionInterpolationController" not in body:
            print("fetch %s: marker missing" % branch)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(body)
        print("fetched FfmpegMotionInterpolationController from DIY_TvBox@%s" % branch)
        return
    raise RuntimeError("could not fetch FfmpegMotionInterpolationController")


def add_app_deps():
    path = os.path.join(SRC, "app", "build.gradle")
    text = open(path).read()
    for dep in ("lib-effect", "lib-decoder-ffmpeg"):
        line = "    implementation project(':%s')\n" % dep
        if line not in text:
            anchor = "    coreLibraryDesugaring libs.desugar"
            assert anchor in text, "anchor missing in app/build.gradle"
            text = text.replace(anchor, line + anchor, 1)
            print("added app dep for %s" % dep)
    open(path, "w").write(text)
    print("added app deps for lib-effect / lib-decoder-ffmpeg (if missing)")


def main():
    for rel, content in STUBS.items():
        write_stub(rel, content)
    # TrackSelectionRestorer needs more than the empty stub: the 5.9.3 app
    # calls clear()/restore()/cancel()/onTracksChanged() on it and builds
    # Selection objects via TrackUtil.toTrackRestoration(). If the file
    # already exists, only append the missing nested Selection type.
    restorer_rel = "libraries/common/src/main/java/androidx/media3/common/util/TrackSelectionRestorer.java"
    restorer_path = os.path.join(MEDIA, restorer_rel)
    if os.path.exists(restorer_path):
        append_nested(restorer_rel, "Selection", SELECTION_CODE)
    else:
        os.makedirs(os.path.dirname(restorer_path), exist_ok=True)
        with open(restorer_path, "w") as f:
            f.write(TRACK_RESTORER_FULL)
        print("wrote %s (+ Selection)" % restorer_rel)
    # LibassFontFile: lvsehuiyicm's stub has getFamilyName/listFaces but no
    # nested Face type; the 5.9.3 app reads face.index/inCollection/
    # familyName/styleName. Replace it with the fuller stub when Face is
    # missing (listFaces is unused inside the media modules).
    libass_rel = "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/libass/LibassFontFile.java"
    libass_path = os.path.join(MEDIA, libass_rel)
    if not os.path.exists(libass_path):
        os.makedirs(os.path.dirname(libass_path), exist_ok=True)
        with open(libass_path, "w") as f:
            f.write(LIBASS)
        print("wrote %s" % libass_rel)
    elif "class Face" not in open(libass_path).read():
        with open(libass_path, "w") as f:
            f.write(LIBASS)
        print("overwrite %s (+ Face)" % libass_rel)
    else:
        print("SKIP (already exists): %s" % libass_rel)
    for rel, marker, code in NESTED:
        append_nested(rel, marker, code)
    patch_default_extractors_factory()
    fetch_ffmpeg_controller()
    add_app_deps()
    # Loud verification: the three nested types that build #9 was missing
    # must actually be present now (a silent skip hid the CueIndex gap).
    checks = [
        ("libraries/extractor/src/main/java/androidx/media3/extractor/mkv/MatroskaExtractor.java", "class CueIndex"),
        ("libraries/exoplayer/src/main/java/androidx/media3/exoplayer/libass/LibassFontFile.java", "class Face"),
        ("libraries/common/src/main/java/androidx/media3/common/util/TrackSelectionRestorer.java", "class Selection"),
        ("libraries/extractor/src/main/java/androidx/media3/extractor/DefaultExtractorsFactory.java", "setMatroskaCueIndex"),
    ]
    for rel, marker in checks:
        text = open(os.path.join(MEDIA, rel)).read()
        assert marker in text, "MISSING %s in %s" % (marker, rel)
        print("verified %s in %s" % (marker, rel))
    print("OK 5.9.3 media stubs added")


main()
