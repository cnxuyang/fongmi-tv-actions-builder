#!/usr/bin/env python3
"""Round 14 of the media stubs (FongMi/TV 5.9.5 app, method-level gaps).

Build run 50460983573: round13 cleared the missing-class errors; the app
compile now reports ~200 javac errors (leanback/mobile, 100 cap each),
~70 distinct missing methods/constructors/type mismatches on media
classes that already exist. Signatures below were derived from every
app call site in the 5.9.5 source tree. Methods are no-ops returning
safe defaults; return values the app branches on are marked SEMANTIC,
and guesses are marked GUESS.

Three groups are fixes to our own earlier stub signatures, not new
members:
  - MpvPlayer.setAudioPassthroughEnabled (round7) returned
    ListenableFuture<Boolean>; the app expects ListenableFuture<Void>.
  - TimedPcmBuffer.set/clearInputListener (round6) took LongConsumer;
    the app passes androidx.media3.common.util.TimestampConsumer.
  - SideloadedSubtitlePlayer / SideloadedSubtitleRequests.Adder
    (round13) used java.util.function.Consumer; the app passes
    androidx.media3.common.util.Consumer.

Insertions go before the outer class's final closing brace (the last
column-0 "}"), skip when the specific signature marker is already
present (overload-safe), and fail loudly when a target file cannot be
found by primary path or basename search under media/libraries.
"""

import os

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")


def lib(module, package_path, name):
    return os.path.join(
        MEDIA, "libraries", module, "src", "main", "java",
        *package_path.split("/"), name)


COMMON = ("common", "androidx/media3/common")
COMMON_UTIL = ("common", "androidx/media3/common/util")
EXO = ("exoplayer", "androidx/media3/exoplayer")
UI = ("ui", "androidx/media3/ui")
MPV = ("mpvplayer", "androidx/media3/mpvplayer")


def find_file(name):
    for base, _dirs, files in os.walk(os.path.join(MEDIA, "libraries")):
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


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    open(path, "w", encoding="utf-8").write(text)


def insert_member(primary, marker, code):
    """Insert code before the outer class's closing brace.

    marker is a signature-specific substring (name + parameter types)
    so overloads of an existing method still insert.
    """
    path = resolve_path(primary)
    text = read(path)
    if marker in text:
        print("SKIP (already present): %s :: %s" % (os.path.basename(path), marker))
        return
    idx = text.rfind("\n}")
    if idx < 0:
        idx = text.rfind("}")
    if idx < 0:
        raise SystemExit("no closing brace in %s" % path)
    text = text[:idx] + "\n" + code + text[idx:]
    write(path, text)
    print("inserted: %s :: %s" % (os.path.basename(path), marker))


def _nested_span(text, nested, path, start=0):
    """Return (body_start, body_end) brace span of `class <nested>`."""
    pos = -1
    for needle in ("class " + nested, "interface " + nested):
        found = text.find(needle, start)
        if found >= 0 and (pos < 0 or found < pos):
            pos = found
    if pos < 0:
        raise SystemExit("nested class %s not found in %s" % (nested, path))
    body_start = text.find("{", pos)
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
                return body_start, idx
        idx += 1
    raise SystemExit("unbalanced braces in %s in %s" % (nested, path))


def insert_into_nested(primary, nested, marker, code, outer=None):
    path = resolve_path(primary)
    text = read(path)
    if marker in text:
        print("SKIP (already present): %s :: %s" % (os.path.basename(path), marker))
        return
    start = 0
    if outer is not None:
        outer_start, outer_end = _nested_span(text, outer, path)
        start = outer_start
        _inner_start, inner_end = _nested_span(text, nested, path, start)
        if inner_end > outer_end:
            raise SystemExit(
                "nested %s not inside %s in %s" % (nested, outer, path))
        idx = inner_end
    else:
        _body_start, idx = _nested_span(text, nested, path)
    text = text[:idx] + "\n" + code + text[idx:]
    write(path, text)
    print("inserted into nested %s: %s :: %s"
          % (nested, os.path.basename(path), marker))


def replace_signature(primary, old, new, label):
    """Fix one of our own earlier stub signatures in place."""
    path = resolve_path(primary)
    text = read(path)
    if new in text:
        print("SKIP (already fixed): %s :: %s" % (os.path.basename(path), label))
        return
    if old not in text:
        raise SystemExit(
            "expected earlier stub signature not found in %s: %s" % (path, old))
    write(path, text.replace(old, new, 1))
    print("fixed signature: %s :: %s" % (os.path.basename(path), label))


def main():
    mpv = lib(*MPV, "MpvPlayer.java")
    timed_buffer = lib("common", "androidx/media3/common/audio",
                       "TimedPcmBuffer.java")

    # ---- fixes to our own earlier stub signatures ----
    replace_signature(
        mpv,
        "public com.google.common.util.concurrent.ListenableFuture<Boolean>"
        " setAudioPassthroughEnabled(boolean enabled) { return null; }",
        "public com.google.common.util.concurrent.ListenableFuture<Void>"
        " setAudioPassthroughEnabled(boolean enabled) {"
        " return com.google.common.util.concurrent.Futures"
        ".immediateVoidFuture(); }",
        "setAudioPassthroughEnabled returns ListenableFuture<Void>")
    for verb in ("setInputListener", "clearInputListener"):
        replace_signature(
            timed_buffer,
            "public void %s(java.util.function.LongConsumer listener) {}" % verb,
            "public void %s(androidx.media3.common.util.TimestampConsumer"
            " listener) {}" % verb,
            "%s takes TimestampConsumer" % verb)
    for name in ("SideloadedSubtitlePlayer.java",
                 "SideloadedSubtitleRequests.java"):
        replace_signature(
            lib(*EXO, "text/" + name),
            "import java.util.function.Consumer;",
            "import androidx.media3.common.util.Consumer;",
            "media3 Consumer, not java.util.function.Consumer")

    # ---- MpvPlayer ----
    insert_member(mpv, "canSetMotionInterpolationFps(int fps)",
        "  // SEMANTIC/GUESS: false disables the fps option in the UI.\n"
        "  public boolean canSetMotionInterpolationFps(int fps) { return false; }\n")
    insert_member(mpv, "setSecondaryTextTrackSelection(boolean auto,",
        "  public void setSecondaryTextTrackSelection(boolean auto,"
        " androidx.media3.common.TrackSelectionOverride selection) {}\n")
    insert_member(mpv, "hasAudioEffectError()",
        "  public boolean hasAudioEffectError() { return false; }\n")
    insert_member(mpv, "addScriptDataListener(java.lang.Runnable listener)",
        "  public void addScriptDataListener(java.lang.Runnable listener) {}\n")
    insert_member(mpv, "removeScriptDataListener(java.lang.Runnable listener)",
        "  public void removeScriptDataListener(java.lang.Runnable listener) {}\n")
    insert_member(mpv, "openScript(java.lang.String path, java.lang.Runnable runner,",
        "  // GUESS: a client whose isLoaded() stays false; the app also\n"
        "  // handles a null return as a load failure.\n"
        "  public MpvScriptClient openScript(java.lang.String path,"
        " java.lang.Runnable runner, java.lang.Runnable onLoadFailed) {"
        " return new MpvScriptClient(); }\n")
    insert_member(mpv, "getScriptBindings()",
        "  public java.util.List<java.lang.String> getScriptBindings() {"
        " return java.util.Collections.emptyList(); }\n")
    insert_member(mpv, "setMediaUriResolver(java.util.function.Function<android.net.Uri, android.net.Uri> resolver)",
        "  public void setMediaUriResolver(java.util.function.Function"
        "<android.net.Uri, android.net.Uri> resolver) {}\n")
    # Generic <T>: lib-mpvplayer must not reference DataSource.Factory or
    # the app's SabrSource type; inference binds T at the call site.
    insert_member(mpv, "setDiscDataSourceFactoryProvider(java.util.function.Function<androidx.media3.common.MediaItem, T> provider)",
        "  public <T> void setDiscDataSourceFactoryProvider(java.util.function"
        ".Function<androidx.media3.common.MediaItem, T> provider) {}\n")
    insert_member(mpv, "setTrackSourceProvider(java.util.function.Function<androidx.media3.common.MediaItem, T> sourceProvider,",
        "  public <T> void setTrackSourceProvider(java.util.function.Function"
        "<androidx.media3.common.MediaItem, T> sourceProvider,"
        " java.util.function.Function<T, MpvTrackSource> trackSourceFactory) {}\n")
    insert_member(mpv, "matchesAndroidOutputPreferences(boolean gpuNext, boolean vulkan, int motionFps, boolean audioPassthrough, int dolbyVisionOutputPolicy)",
        "  // SEMANTIC: true keeps the app from rebuilding the player in a loop.\n"
        "  public boolean matchesAndroidOutputPreferences(boolean gpuNext,"
        " boolean vulkan, int motionFps, boolean audioPassthrough,"
        " int dolbyVisionOutputPolicy) { return true; }\n")
    insert_member(mpv, "applyPrimaryTextTrackSelectionOverride(androidx.media3.common.TrackSelectionOverride selection)",
        "  public androidx.media3.common.text.SubtitleSelection.PrimaryResult"
        " applyPrimaryTextTrackSelectionOverride(androidx.media3.common"
        ".TrackSelectionOverride selection) {"
        " return new androidx.media3.common.text.SubtitleSelection"
        ".PrimaryResult(); }\n")
    insert_member(mpv, "getCurrentSubtitleEndTimeUs(androidx.media3.common.TrackSelectionOverride selection, java.lang.String text)",
        "  public long getCurrentSubtitleEndTimeUs(androidx.media3.common"
        ".TrackSelectionOverride selection, java.lang.String text) {"
        " return androidx.media3.common.C.TIME_UNSET; }\n")
    insert_member(mpv, "getDecoderMode(int trackType)",
        "  public androidx.media3.common.DecoderMode getDecoderMode"
        "(int trackType) { return null; }\n")
    insert_member(mpv, "setDecoderMode(int trackType, androidx.media3.common.DecoderMode mode)",
        "  public void setDecoderMode(int trackType,"
        " androidx.media3.common.DecoderMode mode) {}\n")
    insert_member(mpv, "canRetryWithDecoderMode(androidx.media3.common.PlaybackException error, int trackType, androidx.media3.common.DecoderMode mode)",
        "  public boolean canRetryWithDecoderMode(androidx.media3.common"
        ".PlaybackException error, int trackType,"
        " androidx.media3.common.DecoderMode mode) { return false; }\n")
    insert_member(mpv, "prefetchFile(androidx.media3.common.MediaItem mediaItem, long startPositionMs, long endingMs, java.lang.Runnable onError)",
        "  // SEMANTIC/GUESS: false reports the prefetch as not started.\n"
        "  public boolean prefetchFile(androidx.media3.common.MediaItem"
        " mediaItem, long startPositionMs, long endingMs,"
        " java.lang.Runnable onError) { return false; }\n")
    insert_member(mpv, "updatePrefetchedStartPosition(long positionMs)",
        "  public boolean updatePrefetchedStartPosition(long positionMs) {"
        " return false; }\n")
    insert_member(mpv, "updatePrefetchedEndTrim(long endingMs)",
        "  public void updatePrefetchedEndTrim(long endingMs) {}\n")
    insert_member(mpv, "clearFilePrefetch()",
        "  public void clearFilePrefetch() {}\n")
    insert_member(mpv, "stopForMediaItemTransition()",
        "  public void stopForMediaItemTransition() {}\n")
    insert_member(mpv, "isVideoOutputChangePending()",
        "  public boolean isVideoOutputChangePending() { return false; }\n")
    insert_member(mpv, "isVideoOutputPreparing()",
        "  public boolean isVideoOutputPreparing() { return false; }\n")

    insert_member(lib(*MPV, "MpvDecoderMode.java"),
        "getSupportedModes(int trackType)",
        "  public static java.util.List<androidx.media3.common.DecoderMode>"
        " getSupportedModes(int trackType) {"
        " return java.util.Collections.emptyList(); }\n")

    # ---- common/util: track selection helpers ----
    matcher = lib(*COMMON_UTIL, "TrackSelectionMatcher.java")
    insert_member(matcher, "getFormat(androidx.media3.common.TrackSelectionOverride selection)",
        "  public static androidx.media3.common.Format getFormat("
        "androidx.media3.common.TrackSelectionOverride selection) {\n"
        "    if (selection == null || selection.trackIndices.isEmpty())"
        " return null;\n"
        "    return selection.mediaTrackGroup.getFormat("
        "selection.trackIndices.get(0));\n"
        "  }\n")
    insert_member(matcher, "getFormatKey(androidx.media3.common.Format format)",
        "  // SEMANTIC: deterministic key; the app only compares keys for"
        " equality.\n"
        "  public static java.lang.String getFormatKey("
        "androidx.media3.common.Format format) {\n"
        "    if (format == null) return \"\";\n"
        "    return format.id + \"|\" + format.label + \"|\" + format.language"
        " + \"|\" + format.sampleMimeType + \"|\" + format.containerMimeType"
        " + \"|\" + format.codecs + \"|\" + format.width + \"x\" + format.height"
        " + \"|\" + format.bitrate + \"|\" + format.sampleRate + \"|\""
        " + format.channelCount;\n"
        "  }\n")
    insert_member(matcher, "findExternalSubtitle(androidx.media3.common.Tracks tracks, android.net.Uri uri,",
        "  public static androidx.media3.common.TrackSelectionOverride"
        " findExternalSubtitle(androidx.media3.common.Tracks tracks,"
        " android.net.Uri uri, java.util.function.Function<androidx.media3"
        ".common.TrackSelectionOverride, android.net.Uri> externalUri) {\n"
        "    if (tracks == null || uri == null || externalUri == null)"
        " return null;\n"
        "    for (androidx.media3.common.Tracks.Group group :"
        " tracks.getGroups()) {\n"
        "      for (int i = 0; i < group.length; i++) {\n"
        "        androidx.media3.common.TrackSelectionOverride candidate ="
        " new androidx.media3.common.TrackSelectionOverride("
        "group.getMediaTrackGroup(), i);\n"
        "        if (uri.equals(externalUri.apply(candidate)))"
        " return candidate;\n"
        "      }\n"
        "    }\n"
        "    return null;\n"
        "  }\n")
    insert_member(matcher, "getTrackOrdinal(androidx.media3.common.Tracks tracks, androidx.media3.common.TrackSelectionOverride selection)",
        "  public static int getTrackOrdinal(androidx.media3.common.Tracks"
        " tracks, androidx.media3.common.TrackSelectionOverride selection) {\n"
        "    if (tracks == null || selection == null ||"
        " selection.trackIndices.isEmpty())"
        " return androidx.media3.common.C.INDEX_UNSET;\n"
        "    int ordinal = 0;\n"
        "    for (androidx.media3.common.Tracks.Group group :"
        " tracks.getGroups()) {\n"
        "      if (group.getType() != selection.getType()) continue;\n"
        "      if (group.getMediaTrackGroup().equals(selection.mediaTrackGroup))"
        " return ordinal + selection.trackIndices.get(0);\n"
        "      ordinal += group.length;\n"
        "    }\n"
        "    return androidx.media3.common.C.INDEX_UNSET;\n"
        "  }\n")

    util_track = lib(*COMMON_UTIL, "TrackSelectionUtil.java")
    insert_member(util_track, "getFirstSelectedTrack(androidx.media3.common.Tracks tracks, int type)",
        "  public static androidx.media3.common.TrackSelectionOverride"
        " getFirstSelectedTrack(androidx.media3.common.Tracks tracks,"
        " int type) {\n"
        "    if (tracks == null) return null;\n"
        "    for (androidx.media3.common.Tracks.Group group :"
        " tracks.getGroups()) {\n"
        "      if (group.getType() != type) continue;\n"
        "      for (int i = 0; i < group.length; i++) {\n"
        "        if (group.isTrackSelected(i)) return new androidx.media3"
        ".common.TrackSelectionOverride(group.getMediaTrackGroup(), i);\n"
        "      }\n"
        "    }\n"
        "    return null;\n"
        "  }\n")
    insert_member(util_track, "setTrackSelectionOverride(androidx.media3.common.Player player, androidx.media3.common.TrackSelectionOverride selection)",
        "  public static boolean setTrackSelectionOverride(androidx.media3"
        ".common.Player player, androidx.media3.common.TrackSelectionOverride"
        " selection) {\n"
        "    if (player == null || selection == null) return false;\n"
        "    player.setTrackSelectionParameters(player"
        ".getTrackSelectionParameters().buildUpon()"
        ".setOverrideForType(selection).build());\n"
        "    return true;\n"
        "  }\n")
    insert_member(util_track, "resetTrackSelections(androidx.media3.common.Player player)",
        "  public static void resetTrackSelections(androidx.media3.common"
        ".Player player) {\n"
        "    if (player == null) return;\n"
        "    player.setTrackSelectionParameters(player"
        ".getTrackSelectionParameters().buildUpon().clearOverrides()"
        ".build());\n"
        "  }\n")

    restorer = lib(*COMMON_UTIL, "TrackSelectionRestorer.java")
    insert_member(restorer, "restore(androidx.media3.common.Player player, java.util.List<Selection> selections, java.util.function.Consumer<androidx.media3.common.TrackSelectionOverride> restoreSecondarySubtitle, java.util.function.Predicate<androidx.media3.common.TrackSelectionOverride> isSecondaryRequested)",
        "  public void restore(androidx.media3.common.Player player,"
        " java.util.List<Selection> selections, java.util.function.Consumer"
        "<androidx.media3.common.TrackSelectionOverride>"
        " restoreSecondarySubtitle, java.util.function.Predicate<androidx"
        ".media3.common.TrackSelectionOverride> isSecondaryRequested) {}\n")
    insert_member(restorer, "onTracksChanged(androidx.media3.common.Player player, androidx.media3.common.Tracks tracks, java.util.function.Consumer<androidx.media3.common.TrackSelectionOverride> restoreSecondarySubtitle, java.util.function.Predicate<androidx.media3.common.TrackSelectionOverride> isSecondaryRequested)",
        "  public void onTracksChanged(androidx.media3.common.Player player,"
        " androidx.media3.common.Tracks tracks, java.util.function.Consumer"
        "<androidx.media3.common.TrackSelectionOverride>"
        " restoreSecondarySubtitle, java.util.function.Predicate<androidx"
        ".media3.common.TrackSelectionOverride> isSecondaryRequested) {}\n")
    insert_member(restorer, "resolvePrimaryOverride(androidx.media3.common.Tracks tracks, int type, boolean selected, androidx.media3.common.TrackSelectionOverride found)",
        "  // GUESS: keep the found selection only when the track is selected.\n"
        "  public static androidx.media3.common.TrackSelectionOverride"
        " resolvePrimaryOverride(androidx.media3.common.Tracks tracks,"
        " int type, boolean selected, androidx.media3.common"
        ".TrackSelectionOverride found) { return selected ? found : null; }\n")

    insert_member(lib(*COMMON_UTIL, "Util.java"),
        "isValidPlaybackOffsetMs(long offsetMs)",
        "  public static boolean isValidPlaybackOffsetMs(long offsetMs) {"
        " return offsetMs >= 0; }\n")

    # ---- common: MimeTypes, MediaItem.RequestMetadata.Builder ----
    mime = lib(*COMMON, "MimeTypes.java")
    insert_member(mime, "getSubtitleSourceMimeType(androidx.media3.common.Format format)",
        "  public static java.lang.String getSubtitleSourceMimeType("
        "androidx.media3.common.Format format) {\n"
        "    if (format == null) return null;\n"
        "    return format.sampleMimeType != null ? format.sampleMimeType"
        " : format.containerMimeType;\n"
        "  }\n")
    insert_member(mime, "getSubtitleMimeTypeFromExtension(java.lang.String extension)",
        "  // GUESS: extension may or may not carry the leading dot; unknown\n"
        "  // extensions return null.\n"
        "  public static java.lang.String getSubtitleMimeTypeFromExtension("
        "java.lang.String extension) {\n"
        "    if (extension == null) return null;\n"
        "    java.lang.String ext = extension.startsWith(\".\")"
        " ? extension.substring(1) : extension;\n"
        "    switch (ext.toLowerCase(java.util.Locale.US)) {\n"
        "      case \"srt\": return APPLICATION_SUBRIP;\n"
        "      case \"vtt\": return TEXT_VTT;\n"
        "      case \"ass\":\n"
        "      case \"ssa\": return TEXT_SSA;\n"
        "      case \"ttml\":\n"
        "      case \"xml\": return APPLICATION_TTML;\n"
        "      default: return null;\n"
        "    }\n"
        "  }\n")
    insert_into_nested(lib(*COMMON, "MediaItem.java"), "Builder",
        "setRtspRange(java.lang.String rtspRange)",
        "      public Builder setRtspRange(java.lang.String rtspRange) {"
        " return this; }\n",
        outer="RequestMetadata")

    # ---- common/text: SubtitleContent ----
    content = lib("common", "androidx/media3/common/text",
                  "SubtitleContent.java")
    insert_member(content, "getCurrentTextIndex(long positionUs, java.lang.String text)",
        "  public int getCurrentTextIndex(long positionUs,"
        " java.lang.String text) {\n"
        "    if (entries == null) return androidx.media3.common.C.INDEX_UNSET;\n"
        "    for (int i = 0; i < entries.size(); i++) {\n"
        "      Entry entry = entries.get(i);\n"
        "      if (positionUs >= entry.startTimeUs && (entry.endTimeUs =="
        " androidx.media3.common.C.TIME_UNSET || positionUs < entry.endTimeUs)"
        " && (text == null || text.equals(entry.text))) return i;\n"
        "    }\n"
        "    return androidx.media3.common.C.INDEX_UNSET;\n"
        "  }\n")
    insert_member(content, "visitUpcomingTextIndices(long positionUs, long deadlineUs, java.util.function.IntPredicate visitor)",
        "  public void visitUpcomingTextIndices(long positionUs,"
        " long deadlineUs, java.util.function.IntPredicate visitor) {\n"
        "    if (entries == null || visitor == null) return;\n"
        "    for (int i = 0; i < entries.size(); i++) {\n"
        "      Entry entry = entries.get(i);\n"
        "      if (entry.startTimeUs >= positionUs && entry.startTimeUs"
        " <= deadlineUs && !visitor.test(i)) return;\n"
        "    }\n"
        "  }\n")

    # ---- common/audio: Pcm16MonoConverter ----
    insert_member(lib("common", "androidx/media3/common/audio",
                      "Pcm16MonoConverter.java"),
        "mixToFloat(java.nio.ByteBuffer pcm, int channels, float[] out, int frames)",
        "  // SEMANTIC: plain PCM16 downmix the app scores speech windows on.\n"
        "  public static void mixToFloat(java.nio.ByteBuffer pcm, int channels,"
        " float[] out, int frames) {\n"
        "    java.nio.ByteBuffer in = pcm.duplicate()"
        ".order(java.nio.ByteOrder.LITTLE_ENDIAN);\n"
        "    int channelCount = Math.max(1, channels);\n"
        "    for (int frame = 0; frame < frames && frame < out.length;"
        " frame++) {\n"
        "      int sum = 0;\n"
        "      for (int channel = 0; channel < channelCount; channel++) {\n"
        "        if (in.remaining() >= 2) sum += in.getShort();\n"
        "      }\n"
        "      out[frame] = sum / (float) channelCount / 32768f;\n"
        "    }\n"
        "  }\n")

    # ---- datasource: DataSourceBitmapLoader ----
    insert_member(lib("datasource", "androidx/media3/datasource",
                      "DataSourceBitmapLoader.java"),
        "loadResourceBitmap(android.content.Context context, android.net.Uri uri)",
        "  public com.google.common.util.concurrent.ListenableFuture"
        "<android.graphics.Bitmap> loadResourceBitmap(android.content.Context"
        " context, android.net.Uri uri) { return loadBitmap(uri); }\n")

    # ---- extractor: ChunkIndex ----
    chunk_index = lib("extractor", "androidx/media3/extractor",
                      "ChunkIndex.java")
    insert_member(chunk_index, "getChunkIndexForPosition(long position)",
        "  public int getChunkIndexForPosition(long position) {\n"
        "    for (int i = 0; i < length; i++) {\n"
        "      if (position >= offsets[i] && position < offsets[i] + sizes[i])"
        " return i;\n"
        "    }\n"
        "    return androidx.media3.common.C.INDEX_UNSET;\n"
        "  }\n")
    insert_member(chunk_index, "getEndPosition()",
        "  public long getEndPosition() {\n"
        "    return length == 0 ? 0 : offsets[length - 1] + sizes[length - 1];\n"
        "  }\n")

    # ---- transformer: AudioClipReader ----
    clip = lib("transformer", "androidx/media3/transformer",
               "AudioClipReader.java")
    insert_member(clip, "getPlaybackAudioTrack(androidx.media3.common.Player player, androidx.media3.common.MediaItem mediaItem,",
        "  public static androidx.media3.common.TrackSelectionOverride"
        " getPlaybackAudioTrack(androidx.media3.common.Player player,"
        " androidx.media3.common.MediaItem mediaItem, java.util.function"
        ".Function<android.net.Uri, android.net.Uri> uriResolver) {"
        " return null; }\n")
    insert_member(clip, "resolveClipItem(androidx.media3.common.Player player, androidx.media3.common.MediaItem mediaItem, androidx.media3.common.Format format)",
        "  public static androidx.media3.common.MediaItem resolveClipItem("
        "androidx.media3.common.Player player, androidx.media3.common"
        ".MediaItem mediaItem, androidx.media3.common.Format format) {"
        " return mediaItem; }\n")

    # ---- exoplayer/text ----
    matroska = lib(*EXO, "text/MatroskaSubtitleFileReader.java")
    insert_member(matroska, "supportsBitmapMimeType(java.lang.String mimeType)",
        "  // GUESS: bitmap subtitle mime types this reader can OCR.\n"
        "  public static boolean supportsBitmapMimeType(java.lang.String"
        " mimeType) {\n"
        "    return \"application/pgs\".equals(mimeType)"
        " || \"application/dvbsubs\".equals(mimeType)"
        " || \"application/vobsub\".equals(mimeType);\n"
        "  }\n")
    insert_member(matroska, "readBitmap(android.net.Uri uri, int trackNumber, java.lang.String mimeType, PresentationListener listener)",
        "  public static void readBitmap(android.net.Uri uri, int trackNumber,"
        " java.lang.String mimeType, PresentationListener listener)"
        " throws java.io.IOException {}\n")
    insert_member(lib(*EXO, "text/DefaultSubtitleContentLoader.java"),
        "supportsMimeType(java.lang.String mimeType)",
        "  // GUESS: text/bitmap subtitle mime types the loader accepts.\n"
        "  public static boolean supportsMimeType(java.lang.String mimeType) {\n"
        "    if (mimeType == null) return false;\n"
        "    return mimeType.startsWith(\"text/\")"
        " || mimeType.contains(\"subrip\") || mimeType.contains(\"ttml\")"
        " || mimeType.contains(\"pgs\") || mimeType.contains(\"dvbsubs\")"
        " || mimeType.contains(\"vobsub\");\n"
        "  }\n")

    # ---- exoplayer/rtsp, hls, iso ----
    rtsp = lib(*EXO, "rtsp/RtspMediaSource.java")
    insert_member(rtsp, "resolveRange(java.lang.String scheme, java.lang.String range,",
        "  // GUESS: pass the configured range through unchanged.\n"
        "  public static java.lang.String resolveRange(java.lang.String scheme,"
        " java.lang.String range, java.util.function.Function<java.lang.String,"
        " java.lang.String> headerGetter) { return range; }\n")
    insert_member(rtsp, "formatClockRange(long startTimeMs, long endTimeMs)",
        "  // GUESS: RTSP clock range in UTC, e.g."
        " clock=20261219T103000Z-20261219T113000Z.\n"
        "  public static java.lang.String formatClockRange(long startTimeMs,"
        " long endTimeMs) {\n"
        "    java.text.SimpleDateFormat format = new java.text"
        ".SimpleDateFormat(\"yyyyMMdd'T'HHmmss'Z'\", java.util.Locale.US);\n"
        "    format.setTimeZone(java.util.TimeZone.getTimeZone(\"UTC\"));\n"
        "    return \"clock=\" + format.format(new java.util.Date(startTimeMs))"
        " + \"-\" + format.format(new java.util.Date(endTimeMs));\n"
        "  }\n")
    insert_member(lib(*EXO, "hls/CmgConfiguration.java"),
        "CmgConfiguration(java.lang.String pageUrl)",
        "  public CmgConfiguration(java.lang.String pageUrl) { this(); }\n")
    hls_timeline = lib(*EXO, "hls/HlsPlaybackTimeline.java")
    insert_member(hls_timeline,
        "HlsPlaybackTimeline(androidx.media3.common.Player player, androidx.media3.common.MediaItem item, boolean proxy)",
        "  public HlsPlaybackTimeline(androidx.media3.common.Player player,"
        " androidx.media3.common.MediaItem item, boolean proxy) {"
        " this(player, item); }\n")
    insert_member(hls_timeline, "hasRequiredManifest()",
        "  // GUESS: false lets prefetched translation proceed.\n"
        "  public boolean hasRequiredManifest() { return false; }\n")
    insert_member(lib(*EXO, "iso/IsoNavigationPlayerController.java"),
        "canPreloadNext(androidx.media3.common.Player player)",
        "  public static boolean canPreloadNext(androidx.media3.common.Player"
        " player) { return false; }\n")

    # ---- decoder_ffmpeg ----
    insert_member(lib("decoder_ffmpeg", "androidx/media3/decoder/ffmpeg",
                      "FfmpegMotionInterpolationController.java"),
        "canSetTargetFps(int fps)",
        "  // SEMANTIC/GUESS: false disables the fps option in the UI.\n"
        "  public boolean canSetTargetFps(int fps) { return false; }\n")

    # ---- ui: PlayerSeekView / DefaultTimeBar / PlayerView / danmaku ----
    seek_view = lib(*UI, "PlayerSeekView.java")
    insert_member(seek_view, "interface ScrubListener",
        "  public interface ScrubListener {\n"
        "    void onScrubbingChanged(boolean scrubbing);\n\n"
        "    void onExternalSeek(long positionMs);\n"
        "  }\n")
    insert_member(seek_view, "setScrubListener(ScrubListener listener)",
        "  public void setScrubListener(ScrubListener listener) {}\n")
    insert_member(seek_view, "setResumePlaybackOnScrub(boolean resumePlaybackOnScrub)",
        "  public void setResumePlaybackOnScrub(boolean resumePlaybackOnScrub)"
        " {}\n")
    insert_member(seek_view, "isScrubbing()",
        "  public boolean isScrubbing() { return false; }\n")
    insert_member(seek_view, "cancelScrubbing()",
        "  public void cancelScrubbing() {}\n")
    insert_member(seek_view, "setDisplayedDurationSupplier(java.util.function.LongSupplier supplier)",
        "  public void setDisplayedDurationSupplier(java.util.function"
        ".LongSupplier supplier) {}\n")
    insert_member(seek_view, "setExternalProgress(long positionMs, long bufferedPositionMs, long durationMs)",
        "  public void setExternalProgress(long positionMs,"
        " long bufferedPositionMs, long durationMs) {}\n")
    insert_member(lib(*UI, "DefaultTimeBar.java"),
        "setKeyScrubAccelerationIntervalMs(long intervalMs)",
        "  public void setKeyScrubAccelerationIntervalMs(long intervalMs) {}\n")
    player_view = lib(*UI, "PlayerView.java")
    insert_member(player_view, "dispatchDiscMenuTouchEvent(android.view.MotionEvent event, java.lang.Runnable onLongPress)",
        "  public boolean dispatchDiscMenuTouchEvent(android.view.MotionEvent"
        " event, java.lang.Runnable onLongPress) {"
        " return dispatchDiscMenuTouchEvent(event); }\n")
    insert_member(player_view, "setPlayer(androidx.media3.common.Player player, int renderMode)",
        "  public void setPlayer(androidx.media3.common.Player player,"
        " int renderMode) { setPlayer(player); }\n")
    insert_member(lib(*UI, "danmaku/DanmakuPlayerViewController.java"),
        "DanmakuPlayerViewController(java.util.List<androidx.media3.ui.danmaku.fetcher.Fetcher> fetchers)",
        "  public DanmakuPlayerViewController(java.util.List<androidx.media3"
        ".ui.danmaku.fetcher.Fetcher> fetchers) { this(); }\n")
    insert_into_nested(lib(*UI, "danmaku/fetcher/Fetcher.java"), "Session",
        "fetchSegment(int segmentNumber)",
        "    default java.util.List<androidx.media3.ui.danmaku.Danmaku>"
        " fetchSegment(int segmentNumber) throws java.io.IOException {"
        " return java.util.Collections.emptyList(); }\n")

    checks = [
        (mpv, "canSetMotionInterpolationFps(int fps)"),
        (mpv, "openScript(java.lang.String path, java.lang.Runnable runner,"),
        (mpv, "applyPrimaryTextTrackSelectionOverride(androidx.media3.common.TrackSelectionOverride selection)"),
        (matcher, "getFormat(androidx.media3.common.TrackSelectionOverride selection)"),
        (util_track, "getFirstSelectedTrack(androidx.media3.common.Tracks tracks, int type)"),
        (restorer, "resolvePrimaryOverride(androidx.media3.common.Tracks tracks, int type, boolean selected,"),
        (content, "visitUpcomingTextIndices(long positionUs, long deadlineUs,"),
        (seek_view, "interface ScrubListener"),
        (seek_view, "cancelScrubbing()"),
        (player_view, "setPlayer(androidx.media3.common.Player player, int renderMode)"),
        (hls_timeline, "hasRequiredManifest()"),
        (chunk_index, "getEndPosition()"),
    ]
    for path, marker in checks:
        if marker not in read(resolve_path(path)):
            raise SystemExit("check failed: %s not in %s" % (marker, path))
    print("OK round-14 5.9.5 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
