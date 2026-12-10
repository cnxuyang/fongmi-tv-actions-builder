#!/usr/bin/env python3
"""Round 7 of the 5.9.3 media stubs (companion to add_593_stubs.py and
add_593_stubs_round4.py / round5.py / round6.py).

Main build #16 (run 48304158982, commit 8343cc1) still failed at
:app:compileLeanbackReleaseJavaWithJavac with "cannot find symbol"
errors (job log lines 1365-1699). This round adds exactly the members
the app calls, all verified against the fongmi branch app sources
(cnxuyang/TV) and the run-16 log. See the per-group notes below.

Two of the classes live in subpackages, not in the top-level package
directory: MpvVideoEqualizer is androidx.media3.mpvplayer.video (not
androidx.media3.mpvplayer) and VideoAdjustmentController is
androidx.media3.effect (libraries/effect). Its Effect parameter is
androidx.media3.common.Effect (no androidx.media3.common.effect
package exists in this media tree). Paths are resolved by basename
search under media/libraries as a fallback, and the existence check
reports every missing file at once.

Round 8 note: the TimedPcmBuffer.offer format parameter is
androidx.media3.common.audio.AudioProcessor.AudioFormat (the app's
AudioTranslationProbe imports that type), not android.media.AudioFormat.
"""
import os
import sys

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")
MPV_DIR = os.path.join(
    MEDIA, "libraries", "mpvplayer", "src", "main", "java",
    "androidx", "media3", "mpvplayer")
COMMON_DIR = os.path.join(
    MEDIA, "libraries", "common", "src", "main", "java",
    "androidx", "media3", "common")
EXO_DIR = os.path.join(
    MEDIA, "libraries", "exoplayer", "src", "main", "java",
    "androidx", "media3", "exoplayer")
UI_DIR = os.path.join(
    MEDIA, "libraries", "ui", "src", "main", "java",
    "androidx", "media3", "ui")
EFFECT_DIR = os.path.join(
    MEDIA, "libraries", "effect", "src", "main", "java",
    "androidx", "media3", "effect")

MPV = os.path.join(MPV_DIR, "MpvPlayer.java")
MPV_CFG = os.path.join(MPV_DIR, "MpvPlayerConfig.java")
MPV_SUB_OPTS = os.path.join(MPV_DIR, "MpvSubtitleOptions.java")
MPV_EDL = os.path.join(MPV_DIR, "MpvEdl.java")
EQ = os.path.join(MPV_DIR, "video", "MpvVideoEqualizer.java")
FONT = os.path.join(COMMON_DIR, "text", "SubtitleFontFile.java")
FONT_CFG = os.path.join(
    EXO_DIR, "util", "AndroidFontConfig.java")
PCMBUF = os.path.join(COMMON_DIR, "audio", "TimedPcmBuffer.java")
BUFPCM = os.path.join(
    COMMON_DIR, "audio", "BufferedPlaybackPcmCapture.java")
PCMCAP = os.path.join(
    COMMON_DIR, "audio", "PlaybackPcmCapture.java")
EXOPLAYER = os.path.join(EXO_DIR, "ExoPlayer.java")
PRELOAD_MGR = os.path.join(
    EXO_DIR, "source", "preload", "DefaultPreloadManager.java")
PRELOAD_TRACK = os.path.join(
    EXO_DIR, "source", "preload", "PreloadAudioTrackSelection.java")
DECODER_MGR = os.path.join(EXO_DIR, "decoder", "DecoderManager.java")
TRANSCRIPT_SES = os.path.join(
    EXO_DIR, "text", "SubtitleTranscriptSession.java")
LIBASS_CTL = os.path.join(
    EXO_DIR, "libass", "LibassSubtitleController.java")
LIBASS_SES = os.path.join(
    EXO_DIR, "libass", "LibassPlaybackSession.java")
EFFECT_CTL = os.path.join(
    EXO_DIR, "audio", "ExoAudioEffectController.java")
VIDEO_ADJ = os.path.join(EFFECT_DIR, "VideoAdjustmentController.java")
SUBVIEW = os.path.join(UI_DIR, "SubtitleView.java")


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


def insert_into_nested(path, nested, marker, code):
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("skip (already present): %s :: %s" % (path, marker))
        return
    needle = "class %s" % nested
    start = text.find(needle)
    if start < 0:
        raise SystemExit("nested class %s not found in %s" % (nested, path))
    body_start = text.find("{", start)
    if body_start < 0:
        raise SystemExit("no opening brace for %s in %s" % (nested, path))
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
        raise SystemExit("unbalanced braces in nested type %s in %s" % (nested, path))
    if idx < 0:
        raise SystemExit("no closing brace for %s in %s" % (nested, path))
    text = text[:idx] + "\n        " + code + "\n    " + text[idx:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted: %s :: %s" % (path, marker))


def insert_enum_constants(path, nested, marker, constants):
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("skip (already present): %s :: %s" % (path, marker))
        return
    needle = "enum %s" % nested
    start = text.find(needle)
    if start < 0:
        needle = "class %s" % nested
        start = text.find(needle)
    if start < 0:
        raise SystemExit("nested type %s not found in %s" % (nested, path))
    brace = text.find("{", start)
    if brace < 0:
        raise SystemExit("no opening brace for %s in %s" % (nested, path))
    text = text[:brace + 1] + "\n        " + constants + text[brace + 1:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted: %s :: %s" % (path, marker))


def main():
    global MPV, MPV_CFG, MPV_SUB_OPTS, MPV_EDL, EQ, FONT, FONT_CFG
    global PCMBUF, BUFPCM, PCMCAP, EXOPLAYER, PRELOAD_MGR, PRELOAD_TRACK
    global DECODER_MGR, TRANSCRIPT_SES, LIBASS_CTL, LIBASS_SES
    global EFFECT_CTL, VIDEO_ADJ, SUBVIEW
    expected = [
        MPV, MPV_CFG, MPV_SUB_OPTS, MPV_EDL, EQ, FONT, FONT_CFG,
        PCMBUF, BUFPCM, PCMCAP, EXOPLAYER, PRELOAD_MGR, PRELOAD_TRACK,
        DECODER_MGR, TRANSCRIPT_SES, LIBASS_CTL, LIBASS_SES,
        EFFECT_CTL, VIDEO_ADJ, SUBVIEW,
    ]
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
    MPV = resolved[MPV]
    MPV_CFG = resolved[MPV_CFG]
    MPV_SUB_OPTS = resolved[MPV_SUB_OPTS]
    MPV_EDL = resolved[MPV_EDL]
    EQ = resolved[EQ]
    FONT = resolved[FONT]
    FONT_CFG = resolved[FONT_CFG]
    PCMBUF = resolved[PCMBUF]
    BUFPCM = resolved[BUFPCM]
    PCMCAP = resolved[PCMCAP]
    EXOPLAYER = resolved[EXOPLAYER]
    PRELOAD_MGR = resolved[PRELOAD_MGR]
    PRELOAD_TRACK = resolved[PRELOAD_TRACK]
    DECODER_MGR = resolved[DECODER_MGR]
    TRANSCRIPT_SES = resolved[TRANSCRIPT_SES]
    LIBASS_CTL = resolved[LIBASS_CTL]
    LIBASS_SES = resolved[LIBASS_SES]
    EFFECT_CTL = resolved[EFFECT_CTL]
    VIDEO_ADJ = resolved[VIDEO_ADJ]
    SUBVIEW = resolved[SUBVIEW]

    # --- MpvPlayer: 5.9.3 media-source API (run-16 log, MpvPlayerEngine) ---
    insert_member(MPV, "getPlaybackPcmCapture()",
                   "public androidx.media3.common.audio.PlaybackPcmCapture getPlaybackPcmCapture() { return null; }")
    insert_member(MPV, "setDolbyVisionOutputPolicy(int policy)",
                   "public com.google.common.util.concurrent.ListenableFuture<Boolean> setDolbyVisionOutputPolicy(int policy) { return null; }")
    insert_member(MPV, "setAudioPassthroughEnabled(boolean enabled)",
                   "public com.google.common.util.concurrent.ListenableFuture<Boolean> setAudioPassthroughEnabled(boolean enabled) { return null; }")
    insert_member(MPV, "getPendingVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option)",
                   "public Boolean getPendingVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option) { return null; }")
    insert_member(MPV, "setVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option, boolean enabled)",
                   "public com.google.common.util.concurrent.ListenableFuture<Boolean> setVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option, boolean enabled) { return null; }")
    insert_member(MPV, "setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible)",
                   "public void setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible) { }")
    insert_member(MPV, "getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override)",
                   "public androidx.media3.exoplayer.text.SubtitleTrackInfo getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override) { return null; }")
    insert_member(MPV, "getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override)",
                   "public androidx.media3.exoplayer.text.SubtitleTrackInfo.LiveOutput getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override) { return null; }")
    insert_member(MPV, "observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> listener)",
                   "public java.lang.Runnable observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> listener) { return null; }")
    insert_member(MPV, "observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener)",
                   "public java.lang.Runnable observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener) { return null; }")
    insert_member(MPV, "getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override)",
                   "public android.net.Uri getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override) { return null; }")
    insert_member(MPV, "canAddSubtitle()",
                   "public boolean canAddSubtitle() { return false; }")
    insert_member(MPV, "addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded)",
                   "public boolean addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded) { return false; }")
    insert_member(MPV, "setEndTrimDurationMs(long durationMs)",
                   "public void setEndTrimDurationMs(long durationMs) { }")
    insert_member(MPV, "isEndTrimManaged()",
                   "public boolean isEndTrimManaged() { return false; }")
    insert_member(MPV, "getUntrimmedDurationMs()",
                   "public long getUntrimmedDurationMs() { return 0; }")
    insert_member(MPV, "addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded)",
                   "public boolean addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded) { return false; }")
    insert_member(MPV, "setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters)",
                   "public boolean setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters) { return false; }")
    insert_member(MPV, "getPendingDolbyVisionOutputPolicy()",
                   "public Integer getPendingDolbyVisionOutputPolicy() { return null; }")
    insert_member(MPV, "canSetVideoOutput()",
                   "public boolean canSetVideoOutput() { return false; }")
    insert_member(MPV, "canSetVideoOutputOption()",
                   "public boolean canSetVideoOutputOption() { return false; }")
    insert_member(MPV, "canSetMotionInterpolationFps()",
                   "public boolean canSetMotionInterpolationFps() { return false; }")

    # --- MpvPlayer.VideoOutputOption: GPU_NEXT / VULKAN (nested class) ---
    insert_enum_constants(MPV, "VideoOutputOption", "GPU_NEXT",
                          "public static final VideoOutputOption GPU_NEXT = null; public static final VideoOutputOption VULKAN = null;")

    # --- AudioPassthroughChange: enabled + result fields (nested class) ---
    insert_member(MPV, "AudioPassthroughChange",
                   "public static final class AudioPassthroughChange { public final boolean enabled; public final com.google.common.util.concurrent.ListenableFuture<Void> result; public AudioPassthroughChange(boolean enabled, com.google.common.util.concurrent.ListenableFuture<Void> result) { this.enabled = enabled; this.result = result; } }")

    # --- MpvEdl.Builder ---
    insert_member(MPV_EDL, "public static final class Builder",
                   "public static final class Builder { public Builder addSegment(android.net.Uri uri, long durationMs) { return this; } public android.net.Uri build() { return null; } }")

    # --- MpvVideoEqualizer.fromSdrAdjustments (6 floats, video subpackage) ---
    insert_member(EQ, "fromSdrAdjustments(float x0, float x1, float x2, float x3, float x4, float x5)",
                   "public static MpvVideoEqualizer fromSdrAdjustments(float x0, float x1, float x2, float x3, float x4, float x5) { return null; }")

    # --- MpvPlayerConfig.Builder ---
    insert_into_nested(MPV_CFG, "Builder", "setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> exclusion)",
                       "public Builder setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> exclusion) { return this; }")
    insert_into_nested(MPV_CFG, "Builder", "setSubtitleLayoutDefaults(java.util.List<java.lang.String> defaults, double size, int position)",
                       "public Builder setSubtitleLayoutDefaults(java.util.List<java.lang.String> defaults, double size, int position) { return this; }")
    insert_into_nested(MPV_CFG, "Builder", "setProxyUrl(java.lang.String proxyUrl)",
                       "public Builder setProxyUrl(java.lang.String proxyUrl) { return this; }")
    insert_into_nested(MPV_CFG, "Builder", "setAllowMotionInterpolationOutputChange(boolean allow)",
                       "public Builder setAllowMotionInterpolationOutputChange(boolean allow) { return this; }")

    # --- MpvSubtitleOptions.Builder.setFontFile ---
    insert_into_nested(MPV_SUB_OPTS, "Builder", "setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile)",
                       "public Builder setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile) { return this; }")

    # --- SubtitleFontFile (File, int) ctor ---
    insert_member(FONT, "public SubtitleFontFile(java.io.File file, int index)",
                   "public SubtitleFontFile(java.io.File file, int index) { }")

    # --- AndroidFontConfig.writeForNative ---
    insert_member(FONT_CFG, "writeForNative(java.io.File config, java.io.File cache, java.util.List<java.io.File> directories)",
                   "public static java.io.File writeForNative(java.io.File config, java.io.File cache, java.util.List<java.io.File> directories) throws java.io.IOException { return null; }")

    # --- TimedPcmBuffer: (Object) ctor + offer ---
    insert_member(PCMBUF, "public TimedPcmBuffer(java.lang.Object sink)",
                   "public TimedPcmBuffer(java.lang.Object sink) { }")
    insert_member(PCMBUF, "offer(java.nio.ByteBuffer buffer, int size, androidx.media3.common.audio.AudioProcessor.AudioFormat format, int flags)",
                   "public void offer(java.nio.ByteBuffer buffer, int size, androidx.media3.common.audio.AudioProcessor.AudioFormat format, int flags) { }")

    # --- BufferedPlaybackPcmCapture (PlaybackPcmCapture) ctor ---
    insert_member(BUFPCM, "public BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture)",
                   "public BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture) { }")

    # --- ExoPlayer interface: default methods ---
    insert_member(EXOPLAYER, "setDolbyVisionOutputPolicy(int policy)",
                   "default void setDolbyVisionOutputPolicy(int policy) { }")
    insert_member(EXOPLAYER, "setAudioPassthroughEnabled(boolean enabled)",
                   "default void setAudioPassthroughEnabled(boolean enabled) { }")

    # --- DefaultPreloadManager: setDolbyVisionOutputPolicy / setAudioPassthroughEnabled ---
    insert_member(PRELOAD_MGR, "setDolbyVisionOutputPolicy(int policy)",
                   "public void setDolbyVisionOutputPolicy(int policy) { }")
    insert_member(PRELOAD_MGR, "setAudioPassthroughEnabled(boolean enabled)",
                   "public void setAudioPassthroughEnabled(boolean enabled) { }")

    # --- PreloadAudioTrackSelection ---
    insert_member(PRELOAD_TRACK, "createTrackSelector(android.app.Application application)",
                   "public static androidx.media3.exoplayer.trackselection.DecodeTrackSelector createTrackSelector(android.app.Application application) { return null; }")
    insert_member(PRELOAD_TRACK, "set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection)",
                   "public void set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection) { }")
    insert_member(PRELOAD_TRACK, "update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection)",
                   "public void update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection) { }")
    insert_member(PRELOAD_TRACK, "clear()",
                   "public void clear() { }")
    insert_member(PRELOAD_TRACK, "onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player)",
                   "public void onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player) { }")

    # --- DecoderManager.registerTrackSelector ---
    insert_member(DECODER_MGR, "registerTrackSelector(androidx.media3.exoplayer.trackselection.TrackSelector selector)",
                   "public void registerTrackSelector(androidx.media3.exoplayer.trackselection.TrackSelector selector) { }")

    # --- SubtitleTranscriptSession.getExternalSubtitle ---
    insert_member(TRANSCRIPT_SES, "getExternalSubtitle(androidx.media3.common.Format format)",
                   "public androidx.media3.common.MediaItem.SubtitleConfiguration getExternalSubtitle(androidx.media3.common.Format format) { return null; }")

    # --- LibassSubtitleController 5-arg ctor (delegates to the existing
    # 4-arg ctor so final fields such as player stay assigned) ---
    insert_member(LIBASS_CTL, "public LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> canAutoSelectSubtitle)",
                   "public LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> canAutoSelectSubtitle) { this(player, session, factory, output); }")

    # --- LibassPlaybackSession 1-arg ctor ---
    insert_member(LIBASS_SES, "public LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration)",
                   "public LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration) { }")

    # --- ExoAudioEffectController (Context) ctor + getProcessor ---
    insert_member(EFFECT_CTL, "public ExoAudioEffectController(android.content.Context context)",
                   "public ExoAudioEffectController(android.content.Context context) { }")
    insert_member(EFFECT_CTL, "getProcessor()",
                   "public androidx.media3.common.audio.AudioProcessor getProcessor() { return null; }")

    # --- VideoAdjustmentController (androidx.media3.effect):
    # (Consumer<List<Effect>>) ctor. Effect is androidx.media3.common.Effect. ---
    insert_member(VIDEO_ADJ, "VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects)",
                   "public VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects) { }")

    # --- SubtitleView.setTextSizeScale ---
    insert_member(SUBVIEW, "setTextSizeScale(float scale, float lineSpacing)",
                   "public void setTextSizeScale(float scale, float lineSpacing) { }")

    checks = [
        (MPV, "getPlaybackPcmCapture()"),
        (MPV, "setDolbyVisionOutputPolicy(int policy)"),
        (MPV, "setAudioPassthroughEnabled(boolean enabled)"),
        (MPV, "getPendingVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option)"),
        (MPV, "setVideoOutput(androidx.media3.mpvplayer.MpvPlayer.VideoOutputOption option, boolean enabled)"),
        (MPV, "setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible)"),
        (MPV, "getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> listener)"),
        (MPV, "observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener)"),
        (MPV, "getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "canAddSubtitle()"),
        (MPV, "addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded)"),
        (MPV, "setEndTrimDurationMs(long durationMs)"),
        (MPV, "isEndTrimManaged()"),
        (MPV, "getUntrimmedDurationMs()"),
        (MPV, "addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onAdded)"),
        (MPV, "setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters)"),
        (MPV, "getPendingDolbyVisionOutputPolicy()"),
        (MPV, "canSetVideoOutput()"),
        (MPV, "canSetVideoOutputOption()"),
        (MPV, "canSetMotionInterpolationFps()"),
        (MPV, "GPU_NEXT"),
        (MPV, "AudioPassthroughChange"),
        (MPV_EDL, "public static final class Builder"),
        (EQ, "fromSdrAdjustments(float x0, float x1, float x2, float x3, float x4, float x5)"),
        (MPV_CFG, "setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> exclusion)"),
        (MPV_CFG, "setSubtitleLayoutDefaults(java.util.List<java.lang.String> defaults, double size, int position)"),
        (MPV_CFG, "setProxyUrl(java.lang.String proxyUrl)"),
        (MPV_CFG, "setAllowMotionInterpolationOutputChange(boolean allow)"),
        (MPV_SUB_OPTS, "setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile)"),
        (FONT, "public SubtitleFontFile(java.io.File file, int index)"),
        (FONT_CFG, "writeForNative(java.io.File config, java.io.File cache, java.util.List<java.io.File> directories)"),
        (PCMBUF, "public TimedPcmBuffer(java.lang.Object sink)"),
        (PCMBUF, "offer(java.nio.ByteBuffer buffer, int size, androidx.media3.common.audio.AudioProcessor.AudioFormat format, int flags)"),
        (BUFPCM, "public BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture)"),
        (EXOPLAYER, "setDolbyVisionOutputPolicy(int policy)"),
        (EXOPLAYER, "setAudioPassthroughEnabled(boolean enabled)"),
        (PRELOAD_MGR, "setDolbyVisionOutputPolicy(int policy)"),
        (PRELOAD_MGR, "setAudioPassthroughEnabled(boolean enabled)"),
        (PRELOAD_TRACK, "createTrackSelector(android.app.Application application)"),
        (PRELOAD_TRACK, "set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection)"),
        (PRELOAD_TRACK, "update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> selection)"),
        (PRELOAD_TRACK, "clear()"),
        (PRELOAD_TRACK, "onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player)"),
        (DECODER_MGR, "registerTrackSelector(androidx.media3.exoplayer.trackselection.TrackSelector selector)"),
        (TRANSCRIPT_SES, "getExternalSubtitle(androidx.media3.common.Format format)"),
        (LIBASS_CTL, "public LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> canAutoSelectSubtitle)"),
        (LIBASS_SES, "public LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration)"),
        (EFFECT_CTL, "public ExoAudioEffectController(android.content.Context context)"),
        (EFFECT_CTL, "getProcessor()"),
        (VIDEO_ADJ, "VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects)"),
        (SUBVIEW, "setTextSizeScale(float scale, float lineSpacing)"),
    ]
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            print("FAIL: %s missing %s" % (path, marker))
            sys.exit(1)
    print("OK round-7 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
