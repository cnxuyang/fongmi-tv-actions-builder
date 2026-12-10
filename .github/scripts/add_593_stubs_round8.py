#!/usr/bin/env python3
"""Round 8 of the 5.9.3 media stubs (companion to add_593_stubs.py and
add_593_stubs_round4.py / round5.py / round6.py / round7.py).

Main build #21 (run 48447337649, commit ebb5afb) finally passed
:lib-effect:compileReleaseJavaWithJavac but failed at
:app:compileLeanbackReleaseJavaWithJavac with 56 errors (job log lines
1447-1899). The run-16 error list turned out to be incomplete (javac
caps at 100 errors and the log was only partly read), so this round
covers the next layer of private Media3 API the app calls. All
signatures were verified against the fongmi branch app sources
(cnxuyang/TV) and the run-21 log. See the per-group notes below.

New helpers in this round:
- add_implements: add an interface to a class declaration (appends to
  an existing implements clause, or adds one). Used for
  BufferedPlaybackPcmCapture implements AudioPcmSource and
  CapturingAudioProcessor implements AudioProcessor.
- add_throws: add a throws clause to an existing method declaration
  (appends to an existing throws clause, or adds one). Used for
  LibassFontFile.listFaces, which the app's ExternalFont catches as
  IOException although the media tree version does not declare it.

Uncertain signatures (the app only uses them through method references,
so any self-consistent signature compiles; the next build will correct
them if wrong):
- AudioPcmSource.capture takes a TimedPcmBuffer and returns Object;
  drain takes a Runnable.
- SubtitleTranscript.registerExternalSubtitle(SubtitleConfiguration).
- DefaultMediaSourceFactory.SideloadedSubtitleReplacementListener has a
  single method replaceExternalSubtitle(SubtitleConfiguration).
- MatroskaSubtitleFileReader.PresentationListener has a single method
  onPresentation(List<Cue>, long, long) throws IOException.
- VideoAdjustment is androidx.media3.effect.VideoAdjustment. LibassPlayerViewController is app-side (stubs-app.zip, androidx.media3.ui.libass), not a media library class.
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
EFFECT_DIR = os.path.join(
    MEDIA, "libraries", "effect", "src", "main", "java",
    "androidx", "media3", "effect")
LIBASS_DIR = os.path.join(EXO_DIR, "libass")

MPV = os.path.join(MPV_DIR, "MpvPlayer.java")
PCMCAP = os.path.join(COMMON_DIR, "audio", "PlaybackPcmCapture.java")
BUFPCM = os.path.join(
    COMMON_DIR, "audio", "BufferedPlaybackPcmCapture.java")
CAPTAP = os.path.join(EXO_DIR, "audio", "CapturingAudioProcessor.java")
EFFECT_CTL = os.path.join(
    EXO_DIR, "audio", "ExoAudioEffectController.java")
VIDEO_ADJ = os.path.join(EFFECT_DIR, "VideoAdjustmentController.java")
TRANSCRIPT = os.path.join(EXO_DIR, "text", "SubtitleTranscript.java")
TRANSCRIPT_SES = os.path.join(
    EXO_DIR, "text", "SubtitleTranscriptSession.java")
MEDIASOURCE = os.path.join(EXO_DIR, "source", "MediaSource.java")
EXOPLAYER = os.path.join(EXO_DIR, "ExoPlayer.java")
DEFMEDIASRC = os.path.join(
    EXO_DIR, "source", "DefaultMediaSourceFactory.java")
LIBASS_SES = os.path.join(LIBASS_DIR, "LibassPlaybackSession.java")
LIBASS_CTL = os.path.join(LIBASS_DIR, "LibassSubtitleController.java")
PRELOADQ = os.path.join(
    EXO_DIR, "source", "preload", "PreloadedMediaItemQueue.java")
MOTION = os.path.join(EXO_DIR, "FfmpegMotionRenderersFactory.java")
LIBASS_VIEW = os.path.join(ROOT, "src", "app", "src", "main", "java", "androidx", "media3", "ui", "libass", "LibassPlayerViewController.java")
MATROSKA = os.path.join(
    EXO_DIR, "text", "MatroskaSubtitleFileReader.java")
SUBCONTENT = os.path.join(COMMON_DIR, "text", "SubtitleContent.java")
WEBVTT = os.path.join(COMMON_DIR, "text", "WebvttWriter.java")
TRACKMATCH = os.path.join(
    COMMON_DIR, "util", "TrackSelectionMatcher.java")
LIBASS_FONT = os.path.join(LIBASS_DIR, "LibassFontFile.java")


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
    idx = text.find("}", start)
    if idx < 0:
        raise SystemExit("no closing brace for %s in %s" % (nested, path))
    text = text[:idx] + "\n        " + code + "\n    " + text[idx:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted: %s :: %s" % (path, marker))


def add_implements(path, interface_fqn):
    text = open(path, encoding="utf-8").read()
    name = os.path.splitext(os.path.basename(path))[0]
    needle = "class %s" % name
    start = text.find(needle)
    if start < 0:
        raise SystemExit("class %s not found in %s" % (name, path))
    brace = text.find("{", start)
    if brace < 0:
        raise SystemExit("no opening brace for %s in %s" % (name, path))
    decl = text[start:brace]
    simple = interface_fqn.rsplit(".", 1)[-1]
    if "implements" in decl and simple in decl:
        print("skip (already present): %s :: implements %s" % (path, interface_fqn))
        return
    if "implements" in decl:
        new_decl = decl.rstrip() + ", " + interface_fqn
    else:
        new_decl = decl.rstrip() + " implements " + interface_fqn
    text = text[:start] + new_decl + text[brace:]
    open(path, "w", encoding="utf-8").write(text)
    after = text[start:text.find("{", start)]
    if simple not in after:
        raise SystemExit("failed to add implements %s to %s" % (interface_fqn, path))
    print("inserted: %s :: implements %s" % (path, interface_fqn))


def add_extends(path, superclass_fqn):
    text = open(path, encoding="utf-8").read()
    name = os.path.splitext(os.path.basename(path))[0]
    needle = "class %s" % name
    start = text.find(needle)
    if start < 0:
        raise SystemExit("class %s not found in %s" % (name, path))
    brace = text.find("{", start)
    if brace < 0:
        raise SystemExit("no opening brace for %s in %s" % (name, path))
    decl = text[start:brace]
    simple = superclass_fqn.rsplit(".", 1)[-1]
    if "extends" in decl and simple in decl:
        print("skip (already present): %s :: extends %s" % (path, superclass_fqn))
        return
    if "extends" in decl:
        raise SystemExit("class %s already extends something else in %s" % (name, path))
    after_name = start + len(needle)
    text = text[:after_name] + " extends " + superclass_fqn + text[after_name:]
    open(path, "w", encoding="utf-8").write(text)
    print("inserted: %s :: extends %s" % (path, superclass_fqn))

def add_throws(path, method_name, exception_fqn):
    text = open(path, encoding="utf-8").read()
    needle = method_name + "("
    pos = 0
    while True:
        start = text.find(needle, pos)
        if start < 0:
            raise SystemExit("method %s not found in %s" % (method_name, path))
        brace = text.find("{", start)
        semi = text.find(";", start)
        # A call site ends with ";" before any "{"; a declaration reaches "{" first.
        if brace < 0 or (semi >= 0 and semi < brace):
            pos = start + len(needle)
            continue
        decl = text[start:brace]
        if exception_fqn in decl:
            print("skip (already present): %s :: %s throws %s" % (path, method_name, exception_fqn))
            return
        if "throws" in decl:
            new_decl = decl.rstrip() + ", " + exception_fqn
        else:
            new_decl = decl.rstrip() + " throws " + exception_fqn
        text = text[:start] + new_decl + text[brace:]
        open(path, "w", encoding="utf-8").write(text)
        print("inserted: %s :: %s throws %s" % (path, method_name, exception_fqn))
        return


def main():
    global MPV, PCMCAP, BUFPCM, CAPTAP, EFFECT_CTL, VIDEO_ADJ
    global TRANSCRIPT, TRANSCRIPT_SES, MEDIASOURCE, EXOPLAYER
    global DEFMEDIASRC, LIBASS_SES, LIBASS_CTL, PRELOADQ, MOTION
    global LIBASS_VIEW, MATROSKA, SUBCONTENT, WEBVTT, TRACKMATCH
    global LIBASS_FONT
    expected = [
        MPV, PCMCAP, BUFPCM, CAPTAP, EFFECT_CTL, VIDEO_ADJ,
        TRANSCRIPT, TRANSCRIPT_SES, MEDIASOURCE, EXOPLAYER,
        DEFMEDIASRC, LIBASS_SES, LIBASS_CTL, PRELOADQ, MOTION,
        LIBASS_VIEW, MATROSKA, SUBCONTENT, WEBVTT, TRACKMATCH,
        LIBASS_FONT,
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
    PCMCAP = resolved[PCMCAP]
    BUFPCM = resolved[BUFPCM]
    CAPTAP = resolved[CAPTAP]
    EFFECT_CTL = resolved[EFFECT_CTL]
    VIDEO_ADJ = resolved[VIDEO_ADJ]
    TRANSCRIPT = resolved[TRANSCRIPT]
    TRANSCRIPT_SES = resolved[TRANSCRIPT_SES]
    MEDIASOURCE = resolved[MEDIASOURCE]
    EXOPLAYER = resolved[EXOPLAYER]
    DEFMEDIASRC = resolved[DEFMEDIASRC]
    LIBASS_SES = resolved[LIBASS_SES]
    LIBASS_CTL = resolved[LIBASS_CTL]
    PRELOADQ = resolved[PRELOADQ]
    MOTION = resolved[MOTION]
    LIBASS_VIEW = resolved[LIBASS_VIEW]
    MATROSKA = resolved[MATROSKA]
    SUBCONTENT = resolved[SUBCONTENT]
    WEBVTT = resolved[WEBVTT]
    TRACKMATCH = resolved[TRACKMATCH]
    LIBASS_FONT = resolved[LIBASS_FONT]

    # --- MpvPlayer.supportsDrm (static: the call site is MpvPlayer.supportsDrm) ---
    insert_member(MPV, "boolean supportsDrm(androidx.media3.common.MediaItem item)",
                   "public static boolean supportsDrm(androidx.media3.common.MediaItem item) { return false; }")

    # --- PlaybackPcmCapture.getStatus ---
    insert_member(PCMCAP, "Status getStatus()",
                   "public Status getStatus() { return null; }")

    # --- CapturingAudioProcessor: implements AudioProcessor, (AudioProcessor)
    # ctor, bindToPlayer, getStatus ---
    add_implements(CAPTAP, "androidx.media3.common.audio.AudioProcessor")
    insert_member(CAPTAP, "public CapturingAudioProcessor(androidx.media3.common.audio.AudioProcessor processor)",
                   "public CapturingAudioProcessor(androidx.media3.common.audio.AudioProcessor processor) { }")
    insert_member(CAPTAP, "void bindToPlayer(androidx.media3.exoplayer.ExoPlayer player)",
                   "public void bindToPlayer(androidx.media3.exoplayer.ExoPlayer player) { }")
    insert_member(CAPTAP, "PlaybackPcmCapture.Status getStatus()",
                   "public androidx.media3.common.audio.PlaybackPcmCapture.Status getStatus() { return null; }")

    # --- BufferedPlaybackPcmCapture: extends AudioPcmSource, capture/drain,
    # (Object) ctor (in addition to round-7's (PlaybackPcmCapture) ctor; lib-common must not reference exoplayer.audio) ---
    add_extends(BUFPCM, "androidx.media3.common.audio.AudioPcmSource")
    insert_member(BUFPCM, "Object capture(androidx.media3.common.audio.TimedPcmBuffer buffer)",
                   "public java.lang.Object capture(androidx.media3.common.audio.TimedPcmBuffer buffer) { return null; }")
    insert_member(BUFPCM, "void drain(java.lang.Runnable onDrained)",
                   "public void drain(java.lang.Runnable onDrained) { }")
    insert_member(BUFPCM, "public BufferedPlaybackPcmCapture(java.lang.Object source)",
                   "public BufferedPlaybackPcmCapture(java.lang.Object source) { }")

    # --- ExoAudioEffectController: release + apply ---
    insert_member(EFFECT_CTL, "void release()",
                   "public void release() { }")
    insert_member(EFFECT_CTL, "boolean apply(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.common.audio.AudioEffectParameters config)",
                   "public boolean apply(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.common.audio.AudioEffectParameters config) { return false; }")

    # --- VideoAdjustmentController: setAdjustment + clear ---
    insert_member(VIDEO_ADJ, "void setAdjustment(androidx.media3.effect.VideoAdjustment adjustment, boolean apply)",
                   "public void setAdjustment(androidx.media3.effect.VideoAdjustment adjustment, boolean apply) { }")
    insert_member(VIDEO_ADJ, "void clear()",
                   "public void clear() { }")

    # --- SubtitleTranscript: (MediaItem) ctor + registerExternalSubtitle ---
    insert_member(TRANSCRIPT, "public SubtitleTranscript(androidx.media3.common.MediaItem mediaItem)",
                   "public SubtitleTranscript(androidx.media3.common.MediaItem mediaItem) { }")
    insert_member(TRANSCRIPT, "void registerExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)",
                   "public void registerExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle) { }")

    # --- SubtitleTranscriptSession.bindToSource(MediaSource, SubtitleTranscript) ---
    insert_member(TRANSCRIPT_SES, "MediaSource bindToSource(androidx.media3.exoplayer.source.MediaSource source, androidx.media3.exoplayer.text.SubtitleTranscript transcript)",
                   "public androidx.media3.exoplayer.source.MediaSource bindToSource(androidx.media3.exoplayer.source.MediaSource source, androidx.media3.exoplayer.text.SubtitleTranscript transcript) { return null; }")

    # --- MediaSource: SideloadedSubtitleSupport enum + default getSideloadedSubtitleSupport ---
    insert_member(MEDIASOURCE, "SideloadedSubtitleSupport",
                   "public enum SideloadedSubtitleSupport { DYNAMIC_ADDITION, MEDIA_ITEM_CONFIGURATION, UNAVAILABLE }")
    insert_member(MEDIASOURCE, "SideloadedSubtitleSupport getSideloadedSubtitleSupport()",
                   "default SideloadedSubtitleSupport getSideloadedSubtitleSupport() { return SideloadedSubtitleSupport.UNAVAILABLE; }")

    # --- ExoPlayer interface: sideloaded subtitle default methods ---
    insert_member(EXOPLAYER, "MediaSource.SideloadedSubtitleSupport getSideloadedSubtitleSupport()",
                   "default androidx.media3.exoplayer.source.MediaSource.SideloadedSubtitleSupport getSideloadedSubtitleSupport() { return androidx.media3.exoplayer.source.MediaSource.SideloadedSubtitleSupport.UNAVAILABLE; }")
    insert_member(EXOPLAYER, "boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, boolean autoSelect, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted)",
                   "default boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, boolean autoSelect, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted) { return false; }")
    insert_member(EXOPLAYER, "boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted)",
                   "default boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted) { return false; }")
    insert_member(EXOPLAYER, "void cancelPendingSideloadedSubtitleSelection()",
                   "default void cancelPendingSideloadedSubtitleSelection() { }")
    insert_member(EXOPLAYER, "boolean canAddSideloadedSubtitle()",
                   "default boolean canAddSideloadedSubtitle() { return false; }")

    # --- DefaultMediaSourceFactory: nested listener + chainable setters ---
    insert_member(DEFMEDIASRC, "SideloadedSubtitleReplacementListener",
                   "public interface SideloadedSubtitleReplacementListener { void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle); }")
    insert_member(DEFMEDIASRC, "DefaultMediaSourceFactory setProgressiveLiveEnabled(boolean enabled)",
                   "public DefaultMediaSourceFactory setProgressiveLiveEnabled(boolean enabled) { return this; }")
    insert_member(DEFMEDIASRC, "DefaultMediaSourceFactory enableSideloadedSubtitleAddition(java.util.function.Consumer<androidx.media3.common.MediaItem.SubtitleConfiguration> registerExternalSubtitle, SideloadedSubtitleReplacementListener replacementListener)",
                   "public DefaultMediaSourceFactory enableSideloadedSubtitleAddition(java.util.function.Consumer<androidx.media3.common.MediaItem.SubtitleConfiguration> registerExternalSubtitle, SideloadedSubtitleReplacementListener replacementListener) { return this; }")

    # --- LibassPlaybackSession: nested MediaComponents + createMediaComponentsForSource ---
    insert_member(LIBASS_SES, "MediaComponents",
                   "public static class MediaComponents { public void replaceExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle) { } }")
    insert_member(LIBASS_SES, "MediaComponents createMediaComponentsForSource(androidx.media3.extractor.ExtractorsFactory extractorsFactory, androidx.media3.exoplayer.text.SubtitleTranscript transcript)",
                   "public MediaComponents createMediaComponentsForSource(androidx.media3.extractor.ExtractorsFactory extractorsFactory, androidx.media3.exoplayer.text.SubtitleTranscript transcript) { return null; }")

    # --- LibassSubtitleController: 2/3-arg overloads used by ExoPlayerEngine ---
    insert_member(LIBASS_CTL, "SubtitleTrackInfo getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)",
                   "public androidx.media3.exoplayer.text.SubtitleTrackInfo getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session) { return null; }")
    insert_member(LIBASS_CTL, "LiveOutput getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)",
                   "public androidx.media3.exoplayer.text.SubtitleTrackInfo.LiveOutput getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session) { return null; }")
    insert_member(LIBASS_CTL, "Runnable observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session, androidx.media3.common.util.Consumer<java.lang.String> listener)",
                   "public java.lang.Runnable observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session, androidx.media3.common.util.Consumer<java.lang.String> listener) { return null; }")
    insert_member(LIBASS_CTL, "Runnable observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener)",
                   "public java.lang.Runnable observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener) { return null; }")
    insert_member(LIBASS_CTL, "SubtitleContent getSubtitleContent(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)",
                   "public androidx.media3.common.text.SubtitleContent getSubtitleContent(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session) { return null; }")

    # --- PreloadedMediaItemQueue: (ExoPlayer) ctor + preload queue API ---
    insert_member(PRELOADQ, "public PreloadedMediaItemQueue(androidx.media3.exoplayer.ExoPlayer player)",
                   "public PreloadedMediaItemQueue(androidx.media3.exoplayer.ExoPlayer player) { }")
    insert_member(PRELOADQ, "void setEndTrimDurationMs(long durationMs)",
                   "public void setEndTrimDurationMs(long durationMs) { }")
    insert_member(PRELOADQ, "void expect(androidx.media3.common.MediaItem item)",
                   "public void expect(androidx.media3.common.MediaItem item) { }")
    insert_member(PRELOADQ, "boolean isExpected(androidx.media3.common.MediaItem item)",
                   "public boolean isExpected(androidx.media3.common.MediaItem item) { return false; }")
    insert_member(PRELOADQ, "void enqueue(androidx.media3.common.MediaItem item, androidx.media3.exoplayer.source.MediaSource source, long startPositionMs, long endingMs)",
                   "public void enqueue(androidx.media3.common.MediaItem item, androidx.media3.exoplayer.source.MediaSource source, long startPositionMs, long endingMs) { }")
    insert_member(PRELOADQ, "boolean seekToNext()",
                   "public boolean seekToNext() { return false; }")
    insert_member(PRELOADQ, "boolean setDefaultPositionMs(long positionMs)",
                   "public boolean setDefaultPositionMs(long positionMs) { return false; }")
    insert_member(PRELOADQ, "EndTrimMediaSource consume(androidx.media3.common.MediaItem item)",
                   "public androidx.media3.exoplayer.source.EndTrimMediaSource consume(androidx.media3.common.MediaItem item) { return null; }")
    insert_member(PRELOADQ, "void clear()",
                   "public void clear() { }")

    # --- FfmpegMotionRenderersFactory: runtime updates + audio passthrough ---
    insert_member(MOTION, "FfmpegMotionRenderersFactory setEnableRuntimeUpdates(boolean enable)",
                   "public FfmpegMotionRenderersFactory setEnableRuntimeUpdates(boolean enable) { return this; }")
    insert_member(MOTION, "FfmpegMotionRenderersFactory setAudioPassthroughEnabled(boolean enabled)",
                   "public FfmpegMotionRenderersFactory setAudioPassthroughEnabled(boolean enabled) { return this; }")

    # --- LibassPlayerViewController (app-side, androidx.media3.ui.libass): 3-arg setStyleOverride + subtitle visibility ---
    insert_member(LIBASS_VIEW, "void setStyleOverride(androidx.media3.common.text.CaptionStyleCompat style, java.lang.String familyName, androidx.media3.common.text.SubtitleFontFile fontFile)",
                   "public void setStyleOverride(androidx.media3.common.text.CaptionStyleCompat style, java.lang.String familyName, androidx.media3.common.text.SubtitleFontFile fontFile) { }")
    insert_member(LIBASS_VIEW, "void setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible)",
                   "public void setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible) { }")

    # --- MatroskaSubtitleFileReader: PresentationListener + readDvb/readPgs ---
    insert_member(MATROSKA, "PresentationListener",
                   "public interface PresentationListener { void onPresentation(java.util.List<androidx.media3.common.text.Cue> cues, long startUs, long endUs) throws java.io.IOException; }")
    insert_member(MATROSKA, "void readDvb(android.net.Uri uri, int trackNumber, PresentationListener listener)",
                   "public static void readDvb(android.net.Uri uri, int trackNumber, PresentationListener listener) throws java.io.IOException { }")
    insert_member(MATROSKA, "void readPgs(android.net.Uri uri, int trackNumber, PresentationListener listener)",
                   "public static void readPgs(android.net.Uri uri, int trackNumber, PresentationListener listener) throws java.io.IOException { }")

    # --- SubtitleContent: (List<Entry>, State) ctor + Entry (long, long, String, boolean) ctor ---
    # The ctor bodies assign the fields, so they also work if the fields are final.
    insert_member(SUBCONTENT, "public SubtitleContent(java.util.List<Entry> entries, State state)",
                   "public SubtitleContent(java.util.List<Entry> entries, State state) { this.entries = entries; this.state = state; }")
    insert_into_nested(SUBCONTENT, "Entry", "public Entry(long startUs, long endUs, java.lang.String text, boolean image)",
                       "public Entry(long startUs, long endUs, java.lang.String text, boolean image) { this.startTimeUs = startUs; this.endTimeUs = endUs; this.text = text; this.image = image; }")

    # --- WebvttWriter: (Writer) ctor + writeCue ---
    insert_member(WEBVTT, "public WebvttWriter(java.io.Writer output)",
                   "public WebvttWriter(java.io.Writer output) { }")
    insert_member(WEBVTT, "void writeCue(long startTimeUs, long endTimeUs, java.lang.String text)",
                   "public void writeCue(long startTimeUs, long endTimeUs, java.lang.String text) throws java.io.IOException { }")

    # --- TrackSelectionMatcher.find ---
    insert_member(TRACKMATCH, "TrackSelectionOverride find(androidx.media3.common.Tracks tracks, int type, int ordinal, java.lang.String label, java.lang.String language, java.lang.String mimeType, java.util.function.Predicate<androidx.media3.common.Format> formatPredicate)",
                   "public static androidx.media3.common.TrackSelectionOverride find(androidx.media3.common.Tracks tracks, int type, int ordinal, java.lang.String label, java.lang.String language, java.lang.String mimeType, java.util.function.Predicate<androidx.media3.common.Format> formatPredicate) { return null; }")

    # --- LibassFontFile.listFaces must throw IOException (ExternalFont catches it) ---
    add_throws(LIBASS_FONT, "listFaces", "java.io.IOException")

    checks = [
        (MPV, "boolean supportsDrm(androidx.media3.common.MediaItem item)"),
        (PCMCAP, "Status getStatus()"),
        (CAPTAP, "public CapturingAudioProcessor(androidx.media3.common.audio.AudioProcessor processor)"),
        (CAPTAP, "void bindToPlayer(androidx.media3.exoplayer.ExoPlayer player)"),
        (CAPTAP, "PlaybackPcmCapture.Status getStatus()"),
        (CAPTAP, "androidx.media3.common.audio.AudioProcessor"),
        (BUFPCM, "androidx.media3.common.audio.AudioPcmSource"),
        (BUFPCM, "Object capture(androidx.media3.common.audio.TimedPcmBuffer buffer)"),
        (BUFPCM, "void drain(java.lang.Runnable onDrained)"),
        (BUFPCM, "public BufferedPlaybackPcmCapture(java.lang.Object source)"),
        (EFFECT_CTL, "void release()"),
        (EFFECT_CTL, "boolean apply(androidx.media3.exoplayer.ExoPlayer player, androidx.media3.common.audio.AudioEffectParameters config)"),
        (VIDEO_ADJ, "void setAdjustment(androidx.media3.effect.VideoAdjustment adjustment, boolean apply)"),
        (VIDEO_ADJ, "void clear()"),
        (TRANSCRIPT, "public SubtitleTranscript(androidx.media3.common.MediaItem mediaItem)"),
        (TRANSCRIPT, "void registerExternalSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle)"),
        (TRANSCRIPT_SES, "MediaSource bindToSource(androidx.media3.exoplayer.source.MediaSource source, androidx.media3.exoplayer.text.SubtitleTranscript transcript)"),
        (MEDIASOURCE, "SideloadedSubtitleSupport"),
        (MEDIASOURCE, "SideloadedSubtitleSupport getSideloadedSubtitleSupport()"),
        (EXOPLAYER, "MediaSource.SideloadedSubtitleSupport getSideloadedSubtitleSupport()"),
        (EXOPLAYER, "boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, boolean autoSelect, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted)"),
        (EXOPLAYER, "boolean addSideloadedSubtitle(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle, boolean playWhenReady, androidx.media3.common.util.Consumer<androidx.media3.common.TrackGroup> onCompleted)"),
        (EXOPLAYER, "void cancelPendingSideloadedSubtitleSelection()"),
        (EXOPLAYER, "boolean canAddSideloadedSubtitle()"),
        (DEFMEDIASRC, "SideloadedSubtitleReplacementListener"),
        (DEFMEDIASRC, "DefaultMediaSourceFactory setProgressiveLiveEnabled(boolean enabled)"),
        (DEFMEDIASRC, "DefaultMediaSourceFactory enableSideloadedSubtitleAddition(java.util.function.Consumer<androidx.media3.common.MediaItem.SubtitleConfiguration> registerExternalSubtitle, SideloadedSubtitleReplacementListener replacementListener)"),
        (LIBASS_SES, "MediaComponents"),
        (LIBASS_SES, "MediaComponents createMediaComponentsForSource(androidx.media3.extractor.ExtractorsFactory extractorsFactory, androidx.media3.exoplayer.text.SubtitleTranscript transcript)"),
        (LIBASS_CTL, "SubtitleTrackInfo getSubtitleTrackInfo(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)"),
        (LIBASS_CTL, "LiveOutput getSubtitleLiveOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)"),
        (LIBASS_CTL, "Runnable observeSubtitleText(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session, androidx.media3.common.util.Consumer<java.lang.String> listener)"),
        (LIBASS_CTL, "Runnable observeBitmapSubtitleOutput(androidx.media3.common.TrackSelectionOverride override, androidx.media3.common.util.Consumer<androidx.media3.common.text.CueGroup> listener)"),
        (LIBASS_CTL, "SubtitleContent getSubtitleContent(androidx.media3.common.TrackSelectionOverride override, androidx.media3.exoplayer.text.SubtitleTranscriptSession session)"),
        (PRELOADQ, "public PreloadedMediaItemQueue(androidx.media3.exoplayer.ExoPlayer player)"),
        (PRELOADQ, "void setEndTrimDurationMs(long durationMs)"),
        (PRELOADQ, "void expect(androidx.media3.common.MediaItem item)"),
        (PRELOADQ, "boolean isExpected(androidx.media3.common.MediaItem item)"),
        (PRELOADQ, "void enqueue(androidx.media3.common.MediaItem item, androidx.media3.exoplayer.source.MediaSource source, long startPositionMs, long endingMs)"),
        (PRELOADQ, "boolean seekToNext()"),
        (PRELOADQ, "boolean setDefaultPositionMs(long positionMs)"),
        (PRELOADQ, "EndTrimMediaSource consume(androidx.media3.common.MediaItem item)"),
        (PRELOADQ, "void clear()"),
        (MOTION, "FfmpegMotionRenderersFactory setEnableRuntimeUpdates(boolean enable)"),
        (MOTION, "FfmpegMotionRenderersFactory setAudioPassthroughEnabled(boolean enabled)"),
        (LIBASS_VIEW, "void setStyleOverride(androidx.media3.common.text.CaptionStyleCompat style, java.lang.String familyName, androidx.media3.common.text.SubtitleFontFile fontFile)"),
        (LIBASS_VIEW, "void setSubtitleOutputVisibility(boolean primaryVisible, boolean secondaryVisible)"),
        (MATROSKA, "PresentationListener"),
        (MATROSKA, "void readDvb(android.net.Uri uri, int trackNumber, PresentationListener listener)"),
        (MATROSKA, "void readPgs(android.net.Uri uri, int trackNumber, PresentationListener listener)"),
        (SUBCONTENT, "public SubtitleContent(java.util.List<Entry> entries, State state)"),
        (SUBCONTENT, "public Entry(long startUs, long endUs, java.lang.String text, boolean image)"),
        (WEBVTT, "public WebvttWriter(java.io.Writer output)"),
        (WEBVTT, "void writeCue(long startTimeUs, long endTimeUs, java.lang.String text)"),
        (TRACKMATCH, "TrackSelectionOverride find(androidx.media3.common.Tracks tracks, int type, int ordinal, java.lang.String label, java.lang.String language, java.lang.String mimeType, java.util.function.Predicate<androidx.media3.common.Format> formatPredicate)"),
        (LIBASS_FONT, "throws java.io.IOException"),
    ]
    for path, marker in checks:
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            print("FAIL: %s missing %s" % (path, marker))
            sys.exit(1)
    print("OK round-8 5.9.3 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
