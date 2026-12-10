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
"""

import os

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
EDL = os.path.join(MPV_DIR, "MpvEdl.java")
EQ = os.path.join(MPV_DIR, "video", "MpvVideoEqualizer.java")
CFG = os.path.join(MPV_DIR, "MpvPlayerConfig.java")
SUBOPT = os.path.join(MPV_DIR, "MpvSubtitleOptions.java")
FONTFILE = os.path.join(COMMON_DIR, "text", "SubtitleFontFile.java")
FONTCFG = os.path.join(EXO_DIR, "util", "AndroidFontConfig.java")
PCMBUF = os.path.join(COMMON_DIR, "audio", "TimedPcmBuffer.java")
BUFPCM = os.path.join(
    COMMON_DIR, "audio", "BufferedPlaybackPcmCapture.java")
EXOPLAYER = os.path.join(EXO_DIR, "ExoPlayer.java")
PRELOAD = os.path.join(
    EXO_DIR, "source", "preload", "DefaultPreloadManager.java")
PRESEL = os.path.join(
    EXO_DIR, "trackselection", "PreloadAudioTrackSelection.java")
DECODER = os.path.join(EXO_DIR, "DecoderManager.java")
TRANSCRIPT = os.path.join(
    EXO_DIR, "text", "SubtitleTranscriptSession.java")
LIBASS_CTL = os.path.join(
    EXO_DIR, "libass", "LibassSubtitleController.java")
LIBASS_SES = os.path.join(
    EXO_DIR, "libass", "LibassPlaybackSession.java")
EFFECT_CTL = os.path.join(
    EXO_DIR, "audio", "ExoAudioEffectController.java")
VIDEO_ADJ = os.path.join(EFFECT_DIR, "VideoAdjustmentController.java")
SUBVIEW = os.path.join(UI_DIR, "SubtitleView.java")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def find_file(name):
    """Locate a Java file by basename under MEDIA/libraries (fallback when
    a class lives in a subpackage we did not guess). Returns the first
    match (sorted) or None."""
    root = os.path.join(MEDIA, "libraries")
    hits = []
    for dirpath, _dirnames, filenames in os.walk(root):
        if name in filenames:
            hits.append(os.path.join(dirpath, name))
    if not hits:
        return None
    hits.sort()
    return hits[0]


def resolve_path(primary):
    """Return `primary` if it exists, else the file found by basename
    search under MEDIA/libraries, else `primary` (so the existence check
    can report it as missing)."""
    if os.path.exists(primary):
        return primary
    found = find_file(os.path.basename(primary))
    if found is not None:
        print(f"located by search: {primary} -> {found}")
        return found
    return primary


def insert_member(path, marker, code):
    """Insert `code` (a Java member) just before the final closing brace of
    the top-level type in `path`, unless `marker` is already present."""
    text = read(path)
    if marker in text:
        print(f"skip (already present): {marker} in {path}")
        return
    idx = text.rfind("}")
    if idx < 0:
        raise SystemExit(f"FAIL: no closing brace in {path}")
    text = text[:idx] + code + text[idx:]
    write(path, text)
    print(f"inserted: {marker} into {path}")


def insert_into_nested(path, nested, marker, code):
    """Insert `code` into a nested type `nested` of the top-level type in
    `path`, just before that nested type's closing brace, unless `marker`
    is already present."""
    text = read(path)
    if marker in text:
        print(f"skip (already present): {marker} in {path}")
        return
    start = -1
    for kind in ("class ", "enum ", "interface "):
        start = text.find(kind + nested)
        if start >= 0:
            break
    if start < 0:
        raise SystemExit(f"FAIL: nested type {nested} not found in {path}")
    body_start = text.find("{", start)
    depth = 0
    i = body_start
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    if i >= len(text):
        raise SystemExit(
            f"FAIL: unbalanced braces in nested type {nested} in {path}")
    text = text[:i] + code + text[i:]
    write(path, text)
    print(f"inserted into {nested}: {marker} in {path}")


def insert_enum_constants(path, enum_name, constants):
    """Insert enum constants into a nested enum type in `path`. If the
    nested type turns out to be a class instead of an enum, add static
    final fields of that type instead."""
    text = read(path)
    missing = [c for c in constants if c not in text]
    if not missing:
        print(f"skip (already present): {constants} in {path}")
        return
    idx = text.find("enum " + enum_name)
    if idx >= 0:
        open_brace = text.find("{", idx)
        if open_brace < 0:
            raise SystemExit(
                f"FAIL: no brace after enum {enum_name} in {path}")
        code = "\n        " + ",\n        ".join(missing) + ",\n"
        write(path, text[:open_brace + 1] + code + text[open_brace + 1:])
        print(
            f"inserted enum constants {missing} into {enum_name} "
            f"in {path}")
        return
    for const in missing:
        insert_into_nested(
            path, enum_name, const,
            f"\n        public static final {enum_name} {const} = null;\n")


def main():
    global MPV, EDL, EQ, CFG, SUBOPT, FONTFILE, FONTCFG, PCMBUF, BUFPCM
    global EXOPLAYER, PRELOAD, PRESEL, DECODER, TRANSCRIPT, LIBASS_CTL
    global LIBASS_SES, EFFECT_CTL, VIDEO_ADJ, SUBVIEW
    MPV = resolve_path(MPV)
    EDL = resolve_path(EDL)
    EQ = resolve_path(EQ)
    CFG = resolve_path(CFG)
    SUBOPT = resolve_path(SUBOPT)
    FONTFILE = resolve_path(FONTFILE)
    FONTCFG = resolve_path(FONTCFG)
    PCMBUF = resolve_path(PCMBUF)
    BUFPCM = resolve_path(BUFPCM)
    EXOPLAYER = resolve_path(EXOPLAYER)
    PRELOAD = resolve_path(PRELOAD)
    PRESEL = resolve_path(PRESEL)
    DECODER = resolve_path(DECODER)
    TRANSCRIPT = resolve_path(TRANSCRIPT)
    LIBASS_CTL = resolve_path(LIBASS_CTL)
    LIBASS_SES = resolve_path(LIBASS_SES)
    EFFECT_CTL = resolve_path(EFFECT_CTL)
    VIDEO_ADJ = resolve_path(VIDEO_ADJ)
    SUBVIEW = resolve_path(SUBVIEW)
    files = [
        MPV, EDL, EQ, CFG, SUBOPT, FONTFILE, FONTCFG, PCMBUF, BUFPCM,
        EXOPLAYER, PRELOAD, PRESEL, DECODER, TRANSCRIPT, LIBASS_CTL,
        LIBASS_SES, EFFECT_CTL, VIDEO_ADJ, SUBVIEW,
    ]
    missing = [f for f in files if not os.path.exists(f)]
    if missing:
        raise SystemExit(
            "FAIL: expected media files not found: " + "; ".join(missing))

    # --- MpvPlayer: 22 methods (run #16 log, MpvPlayerEngine / panels) ---
    insert_member(MPV, "getPlaybackPcmCapture()", """
    public androidx.media3.common.audio.PlaybackPcmCapture getPlaybackPcmCapture() { return null; }
""")
    insert_member(MPV, "setDolbyVisionOutputPolicy(int policy)", """
    public com.google.common.util.concurrent.ListenableFuture<java.lang.Boolean> setDolbyVisionOutputPolicy(int policy) { return null; }
""")
    insert_member(MPV, "setAudioPassthroughEnabled(boolean enabled)", """
    public com.google.common.util.concurrent.ListenableFuture<java.lang.Boolean> setAudioPassthroughEnabled(boolean enabled) { return null; }
""")
    insert_member(MPV, "getPendingVideoOutput(VideoOutputOption option)", """
    public java.lang.Boolean getPendingVideoOutput(VideoOutputOption option) { return null; }
""")
    insert_member(MPV, "setVideoOutput(VideoOutputOption option, boolean apply)", """
    public com.google.common.util.concurrent.ListenableFuture<java.lang.Boolean> setVideoOutput(VideoOutputOption option, boolean apply) { return null; }
""")
    insert_member(MPV, "getPendingDolbyVisionOutputPolicy()", """
    public java.lang.Integer getPendingDolbyVisionOutputPolicy() { return null; }
""")
    insert_member(MPV, "canSetVideoOutput()", """
    public boolean canSetVideoOutput() { return false; }
""")
    insert_member(MPV, "canSetVideoOutputOption()", """
    public boolean canSetVideoOutputOption() { return false; }
""")
    insert_member(MPV, "canSetMotionInterpolationFps()", """
    public boolean canSetMotionInterpolationFps() { return false; }
""")
    insert_member(MPV, "setSubtitleOutputVisibility(boolean show, boolean external)", """
    public void setSubtitleOutputVisibility(boolean show, boolean external) { }
""")
    insert_member(MPV, "getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override)", """
    public androidx.media3.exoplayer.text.SubtitleTrackInfo getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override) { return null; }
""")
    insert_member(MPV, "getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override)", """
    public androidx.media3.exoplayer.text.SubtitleTrackInfo.LiveOutput getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override) { return null; }
""")
    insert_member(MPV, "observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> textConsumer)", """
    public java.lang.Runnable observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> textConsumer) { return null; }
""")
    insert_member(MPV, "observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> cueGroupConsumer)", """
    public java.lang.Runnable observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> cueGroupConsumer) { return null; }
""")
    insert_member(MPV, "getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override)", """
    public android.net.Uri getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override) { return null; }
""")
    insert_member(MPV, "canAddSubtitle()", """
    public boolean canAddSubtitle() { return false; }
""")
    insert_member(MPV, "addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted)", """
    public boolean addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted) { return false; }
""")
    insert_member(MPV, "setEndTrimDurationMs(long durationMs)", """
    public void setEndTrimDurationMs(long durationMs) { }
""")
    insert_member(MPV, "isEndTrimManaged()", """
    public boolean isEndTrimManaged() { return false; }
""")
    insert_member(MPV, "getUntrimmedDurationMs()", """
    public long getUntrimmedDurationMs() { return 0L; }
""")
    insert_member(MPV, "addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted)", """
    public boolean addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted) { return false; }
""")
    insert_member(MPV, "setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters)", """
    public boolean setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters) { return false; }
""")

    # --- MpvPlayer.VideoOutputOption: GPU_NEXT / VULKAN ---
    insert_enum_constants(MPV, "VideoOutputOption", ["GPU_NEXT", "VULKAN"])

    # --- MpvPlayer.AudioPassthroughChange: enabled / result fields ---
    insert_into_nested(MPV, "AudioPassthroughChange", "public boolean enabled;",
                       "\n        public boolean enabled;\n")
    insert_into_nested(MPV, "AudioPassthroughChange",
                       "public com.google.common.util.concurrent.ListenableFuture<java.lang.Void> result;",
                       "\n        public com.google.common.util.concurrent.ListenableFuture<java.lang.Void> result;\n")

    # --- MpvEdl.Builder (nested class did not exist yet) ---
    insert_member(EDL, "addSegment(android.net.Uri uri, long durationMs)", """
    public static class Builder {
        public Builder addSegment(android.net.Uri uri, long durationMs) { return this; }
        public android.net.Uri build() { return null; }
    }
""")

    # --- MpvVideoEqualizer.fromSdrAdjustments(6 floats) ---
    insert_member(EQ, "fromSdrAdjustments(float brightness, float contrast, float saturation, float hue, float sharpness, float gamma)", """
    public static MpvVideoEqualizer fromSdrAdjustments(float brightness, float contrast, float saturation, float hue, float sharpness, float gamma) { return null; }
""")

    # --- MpvPlayerConfig.Builder: 4 methods ---
    insert_into_nested(CFG, "Builder", "setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> predicate)", """
        public Builder setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> predicate) { return this; }
""")
    insert_into_nested(CFG, "Builder", "setSubtitleLayoutDefaults(java.util.List<java.lang.String> options, double scale, int margin)", """
        public Builder setSubtitleLayoutDefaults(java.util.List<java.lang.String> options, double scale, int margin) { return this; }
""")
    insert_into_nested(CFG, "Builder", "setProxyUrl(java.lang.String proxyUrl)", """
        public Builder setProxyUrl(java.lang.String proxyUrl) { return this; }
""")
    insert_into_nested(CFG, "Builder", "setAllowMotionInterpolationOutputChange(boolean allow)", """
        public Builder setAllowMotionInterpolationOutputChange(boolean allow) { return this; }
""")

    # --- MpvSubtitleOptions.Builder.setFontFile ---
    insert_into_nested(SUBOPT, "Builder", "setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile)", """
        public Builder setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile) { return this; }
""")

    # --- SubtitleFontFile (common.text): (File, int) constructor ---
    insert_member(FONTFILE, "SubtitleFontFile(java.io.File file, int faceIndex)", """
    public SubtitleFontFile(java.io.File file, int faceIndex) { }
""")

    # --- AndroidFontConfig (exoplayer.util): writeForNative ---
    insert_member(FONTCFG, "writeForNative(java.io.File fontsConf, java.io.File cacheDir, java.util.List<java.io.File> directories)", """
    public static java.io.File writeForNative(java.io.File fontsConf, java.io.File cacheDir, java.util.List<java.io.File> directories) throws java.io.IOException { return null; }
""")

    # --- TimedPcmBuffer: (Object) ctor + offer ---
    insert_member(PCMBUF, "TimedPcmBuffer(Object probe)", """
    public TimedPcmBuffer(Object probe) { }
""")
    insert_member(PCMBUF, "offer(java.nio.ByteBuffer buffer, int size, android.media.AudioFormat format, int flags)", """
    public void offer(java.nio.ByteBuffer buffer, int size, android.media.AudioFormat format, int flags) { }
""")

    # --- BufferedPlaybackPcmCapture: (PlaybackPcmCapture) ctor ---
    insert_member(BUFPCM, "BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture)", """
    public BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture) { }
""")

    # --- ExoPlayer (interface): 2 default methods ---
    insert_member(EXOPLAYER, "default void setDolbyVisionOutputPolicy(int policy)", """
    default void setDolbyVisionOutputPolicy(int policy) { }
""")
    insert_member(EXOPLAYER, "default void setAudioPassthroughEnabled(boolean enabled)", """
    default void setAudioPassthroughEnabled(boolean enabled) { }
""")

    # --- DefaultPreloadManager: 2 void methods ---
    insert_member(PRELOAD, "setDolbyVisionOutputPolicy(int policy)", """
    public void setDolbyVisionOutputPolicy(int policy) { }
""")
    insert_member(PRELOAD, "setAudioPassthroughEnabled(boolean enabled)", """
    public void setAudioPassthroughEnabled(boolean enabled) { }
""")

    # --- PreloadAudioTrackSelection: createTrackSelector / set / update / clear / onTrackParametersRestored ---
    insert_member(PRESEL, "createTrackSelector(android.content.Context context)", """
    public static androidx.media3.exoplayer.trackselection.DecodeTrackSelector createTrackSelector(android.content.Context context) { return null; }
""")
    insert_member(PRESEL, "set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference)", """
    public void set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference) { }
""")
    insert_member(PRESEL, "update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference)", """
    public void update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference) { }
""")
    insert_member(PRESEL, "void clear()", """
    public void clear() { }
""")
    insert_member(PRESEL, "onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player)", """
    public void onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player) { }
""")

    # --- DecoderManager.registerTrackSelector ---
    insert_member(DECODER, "registerTrackSelector(androidx.media3.exoplayer.trackselection.DecodeTrackSelector selector)", """
    public void registerTrackSelector(androidx.media3.exoplayer.trackselection.DecodeTrackSelector selector) { }
""")

    # --- SubtitleTranscriptSession.getExternalSubtitle ---
    insert_member(TRANSCRIPT, "getExternalSubtitle(androidx.media3.common.Format format)", """
    public androidx.media3.common.MediaItem.SubtitleConfiguration getExternalSubtitle(androidx.media3.common.Format format) { return null; }
""")

    # --- LibassSubtitleController: 5-arg constructor, delegating to the
    # existing 4-arg one so its final fields (e.g. player) stay assigned.
    # The factory is a SecondaryTextTrackSelector.Factory (the app call
    # passes secondaryTextTrackSelectorFactory), not TrackSelector.Factory.
    insert_member(LIBASS_CTL, "LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> autoSelectPredicate)", """
    public LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> autoSelectPredicate) { this(player, session, factory, output); }
""")

    # --- LibassPlaybackSession: 1-arg constructor ---
    insert_member(LIBASS_SES, "LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration)", """
    public LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration) { }
""")

    # --- ExoAudioEffectController: (Context) ctor + getProcessor ---
    insert_member(EFFECT_CTL, "ExoAudioEffectController(android.content.Context context)", """
    public ExoAudioEffectController(android.content.Context context) { }
""")
    insert_member(EFFECT_CTL, "getProcessor()", """
    public androidx.media3.common.audio.AudioProcessor getProcessor() { return null; }
""")

    # --- VideoAdjustmentController (androidx.media3.effect):
    # (Consumer<List<Effect>>) ctor. Effect is androidx.media3.common.Effect.
    insert_member(VIDEO_ADJ, "VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects)", """
    public VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects) { }
""")

    # --- SubtitleView: setTextSizeScale(float, float) ---
    insert_member(SUBVIEW, "setTextSizeScale(float scale, float fraction)", """
    public void setTextSizeScale(float scale, float fraction) { }
""")

    checks = [
        (MPV, "getPlaybackPcmCapture()"),
        (MPV, "setDolbyVisionOutputPolicy(int policy)"),
        (MPV, "setAudioPassthroughEnabled(boolean enabled)"),
        (MPV, "getPendingVideoOutput(VideoOutputOption option)"),
        (MPV, "setVideoOutput(VideoOutputOption option, boolean apply)"),
        (MPV, "getPendingDolbyVisionOutputPolicy()"),
        (MPV, "canSetVideoOutput()"),
        (MPV, "canSetVideoOutputOption()"),
        (MPV, "canSetMotionInterpolationFps()"),
        (MPV, "setSubtitleOutputVisibility(boolean show, boolean external)"),
        (MPV, "getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<java.lang.String> textConsumer)"),
        (MPV, "observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> cueGroupConsumer)"),
        (MPV, "getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride override)"),
        (MPV, "canAddSubtitle()"),
        (MPV, "addSubtitleUnselected(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted)"),
        (MPV, "setEndTrimDurationMs(long durationMs)"),
        (MPV, "isEndTrimManaged()"),
        (MPV, "getUntrimmedDurationMs()"),
        (MPV, "addSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, androidx.media3.common.util.Consumer<androidx.media3.common.TrackSelectionOverride> onCompleted)"),
        (MPV, "setAudioEffectParameters(androidx.media3.common.audio.AudioEffectParameters parameters)"),
        (MPV, "GPU_NEXT"),
        (MPV, "VULKAN"),
        (MPV, "public boolean enabled;"),
        (MPV, "public com.google.common.util.concurrent.ListenableFuture<java.lang.Void> result;"),
        (EDL, "addSegment(android.net.Uri uri, long durationMs)"),
        (EDL, "public android.net.Uri build()"),
        (EQ, "fromSdrAdjustments(float brightness, float contrast, float saturation, float hue, float sharpness, float gamma)"),
        (CFG, "setSecondarySubtitleAutoSelectionExclusion(java.util.function.Predicate<androidx.media3.common.MediaItem.SubtitleConfiguration> predicate)"),
        (CFG, "setSubtitleLayoutDefaults(java.util.List<java.lang.String> options, double scale, int margin)"),
        (CFG, "setProxyUrl(java.lang.String proxyUrl)"),
        (CFG, "setAllowMotionInterpolationOutputChange(boolean allow)"),
        (SUBOPT, "setFontFile(androidx.media3.common.text.SubtitleFontFile fontFile)"),
        (FONTFILE, "SubtitleFontFile(java.io.File file, int faceIndex)"),
        (FONTCFG, "writeForNative(java.io.File fontsConf, java.io.File cacheDir, java.util.List<java.io.File> directories)"),
        (PCMBUF, "TimedPcmBuffer(Object probe)"),
        (PCMBUF, "offer(java.nio.ByteBuffer buffer, int size, android.media.AudioFormat format, int flags)"),
        (BUFPCM, "BufferedPlaybackPcmCapture(androidx.media3.common.audio.PlaybackPcmCapture capture)"),
        (EXOPLAYER, "default void setDolbyVisionOutputPolicy(int policy)"),
        (EXOPLAYER, "default void setAudioPassthroughEnabled(boolean enabled)"),
        (PRELOAD, "setDolbyVisionOutputPolicy(int policy)"),
        (PRELOAD, "setAudioPassthroughEnabled(boolean enabled)"),
        (PRESEL, "createTrackSelector(android.content.Context context)"),
        (PRESEL, "set(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference)"),
        (PRESEL, "update(androidx.media3.common.MediaItem item, com.google.common.base.Function<androidx.media3.common.Tracks, androidx.media3.common.TrackSelectionOverride> preference)"),
        (PRESEL, "void clear()"),
        (PRESEL, "onTrackParametersRestored(androidx.media3.exoplayer.ExoPlayer player)"),
        (DECODER, "registerTrackSelector(androidx.media3.exoplayer.trackselection.DecodeTrackSelector selector)"),
        (TRANSCRIPT, "getExternalSubtitle(androidx.media3.common.Format format)"),
        (LIBASS_CTL, "LibassSubtitleController(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.exoplayer.libass.LibassPlaybackSession session, androidx.media3.exoplayer.trackselection.SecondaryTextTrackSelector.Factory factory, androidx.media3.exoplayer.text.SecondaryTextOutput output, java.util.function.Predicate<androidx.media3.common.Format> autoSelectPredicate)"),
        (LIBASS_SES, "LibassPlaybackSession(androidx.media3.exoplayer.libass.LibassConfiguration configuration)"),
        (EFFECT_CTL, "ExoAudioEffectController(android.content.Context context)"),
        (EFFECT_CTL, "getProcessor()"),
        (VIDEO_ADJ, "VideoAdjustmentController(java.util.function.Consumer<java.util.List<androidx.media3.common.Effect>> setVideoEffects)"),
        (SUBVIEW, "setTextSizeScale(float scale, float fraction)"),
    ]
    missing = []
    for path, marker in checks:
        if marker not in read(path):
            missing.append(f"{marker} in {path}")
    if missing:
        raise SystemExit("FAIL: missing after patch: " + "; ".join(missing))
    print(f"OK round-7 5.9.3 media stubs added ({len(checks)} checks)")


if __name__ == "__main__":
    main()
