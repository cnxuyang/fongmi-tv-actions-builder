#!/usr/bin/env python3
"""Round 13 of the media stubs (FongMi/TV 5.9.5 app gaps).

The 5.9.5 app compile failed with ~186 "cannot find symbol" errors
(leanback+mobile) for ~35 FongMi-private Media3 types that neither
yangxw8820/fongmi_media (release-1.11.0-fongmi) nor stubs-media.zip nor
rounds 4-12 provide. Signatures below were derived from every app call
site in the 5.9.5 source tree. Methods are no-ops returning safe
defaults; a few return values carry semantics the app branches on and
are marked SEMANTIC below.

New top-level classes are written only when the file is absent (javac
proved they are missing). Nested types whose parent class already
exists in the media tree (BdjRuntime, CmgConfiguration,
PlayerTransferState, SubtitleContent, AudioClipReader,
LibassPlaybackSession) are inserted before the parent's final closing
brace, skipping when the nested type is already declared -- the
round11/round12 lesson: never rewrite the whole parent class and never
skip on a bare substring.
"""

import os

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")

NOTE = (
    "// Stub for a FongMi-private Media3 API used by the FongMi/TV 5.9.5 app.\n"
    "// The real implementation is not public; this compile-time stub only\n"
    "// provides the types the app references. Methods are no-ops.\n"
)


def java(package, imports, body):
    text = "package %s;\n\n%s\n" % (package, NOTE)
    if imports:
        text += "".join("import %s;\n" % i for i in imports) + "\n"
    return text + body


STUBS = {
    # ---- libraries/common: androidx.media3.common ----
    "libraries/common/src/main/java/androidx/media3/common/ChapterNavigation.java": java(
        "androidx.media3.common", [],
        "public final class ChapterNavigation {\n"
        "  private ChapterNavigation() {}\n\n"
        "  public static boolean step(Player player, boolean forward, long restartThresholdMs) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public static boolean selectIndex(Player player, int index) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public static int getSelectedIndex(Player player) {\n"
        "    return C.INDEX_UNSET;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/PlaybackCompletion.java": java(
        "androidx.media3.common", [],
        "public class PlaybackCompletion {\n"
        "  public PlaybackCompletion() {}\n\n"
        "  public void reset() {}\n\n"
        "  // SEMANTIC: app navigates to the next item when this returns true;\n"
        "  // false keeps it from auto-advancing on stubbed playback.\n"
        "  public boolean update(Player player, Player.Events events) {\n"
        "    return false;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/PlaybackPreparationTimeout.java": java(
        "androidx.media3.common",
        ["androidx.media3.common.util.Clock"],
        "public class PlaybackPreparationTimeout {\n"
        "  public PlaybackPreparationTimeout(Clock clock) {}\n\n"
        "  public void start(Player player, long timeoutMs, Runnable onTimeout) {}\n\n"
        "  public void cancel() {}\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/PlaybackRegionObserver.java": java(
        "androidx.media3.common",
        ["androidx.media3.common.util.Clock",
         "java.util.List",
         "java.util.function.Predicate"],
        "public class PlaybackRegionObserver<T> {\n"
        "  public PlaybackRegionObserver(Player player, Clock clock,\n"
        "      List<Region<T>> regions, Predicate<T> onEnterRegion) {}\n\n"
        "  public boolean isObserving(Player player) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void close() {}\n\n"
        "  public static class Region<T> {\n"
        "    public long startMs;\n"
        "    public long endMs;\n"
        "    public T value;\n\n"
        "    public Region() {}\n\n"
        "    public Region(long startMs, long endMs, T value) {\n"
        "      this.startMs = startMs;\n"
        "      this.endMs = endMs;\n"
        "      this.value = value;\n"
        "    }\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/PlaybackSpeedOverride.java": java(
        "androidx.media3.common", [],
        "public class PlaybackSpeedOverride {\n"
        "  public PlaybackSpeedOverride() {}\n\n"
        "  // SEMANTIC: app treats false as \"speed press not started\".\n"
        "  public boolean start(Player player, float speed) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void restore(Player player) {}\n\n"
        "  public void clear() {}\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/SeekPosition.java": java(
        "androidx.media3.common", [],
        "public final class SeekPosition {\n"
        "  private SeekPosition() {}\n\n"
        "  public enum Mode {\n"
        "    ABSOLUTE,\n"
        "    ABSOLUTE_PERCENT,\n"
        "    RELATIVE,\n"
        "    RELATIVE_PERCENT\n"
        "  }\n\n"
        "  // SEMANTIC: pure arithmetic the app uses for seek targets/previews;\n"
        "  // implemented for real so relative seeks keep working.\n"
        "  public static long offsetMs(long positionMs, long durationMs, long deltaMs) {\n"
        "    long target = positionMs + deltaMs;\n"
        "    if (target < 0) target = 0;\n"
        "    if (durationMs > 0 && target > durationMs) target = durationMs;\n"
        "    return target;\n"
        "  }\n\n"
        "  public static long resolveMs(long currentPositionMs, long durationMs,\n"
        "      Mode mode, double value) {\n"
        "    long target;\n"
        "    switch (mode) {\n"
        "      case ABSOLUTE:\n"
        "        target = Math.round(value);\n"
        "        break;\n"
        "      case ABSOLUTE_PERCENT:\n"
        "        target = durationMs > 0 ? Math.round(durationMs * value / 100.0) : 0;\n"
        "        break;\n"
        "      case RELATIVE_PERCENT:\n"
        "        target = durationMs > 0\n"
        "            ? currentPositionMs + Math.round(durationMs * value / 100.0)\n"
        "            : currentPositionMs;\n"
        "        break;\n"
        "      case RELATIVE:\n"
        "      default:\n"
        "        target = currentPositionMs + Math.round(value);\n"
        "        break;\n"
        "    }\n"
        "    if (target < 0) target = 0;\n"
        "    if (durationMs > 0 && target > durationMs) target = durationMs;\n"
        "    return target;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/TimeshiftSession.java": java(
        "androidx.media3.common",
        ["android.os.Looper",
         "androidx.media3.common.util.Clock",
         "com.google.common.base.Supplier",
         "com.google.common.util.concurrent.Futures",
         "com.google.common.util.concurrent.ListenableFuture",
         "java.util.function.Consumer",
         "java.util.function.Function",
         "java.util.function.LongUnaryOperator"],
        "public class TimeshiftSession<T> {\n"
        "  public TimeshiftSession(Looper looper, Clock clock, Runnable onChanged,\n"
        "      Consumer<T> applySource, Runnable onError) {}\n\n"
        "  public void start(MediaItem mediaItem, LongUnaryOperator startTime,\n"
        "      Function<Long, ListenableFuture<T>> resolveSource) {}\n\n"
        "  public void clear() {}\n\n"
        "  public boolean isActive() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public boolean isReplaying() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public long onSourceRestart(long sourcePositionMs) {\n"
        "    return sourcePositionMs;\n"
        "  }\n\n"
        "  public long getDurationMs() {\n"
        "    return C.TIME_UNSET;\n"
        "  }\n\n"
        "  public long getPositionMs(Player player) {\n"
        "    return player == null ? C.TIME_UNSET : player.getCurrentPosition();\n"
        "  }\n\n"
        "  public SimpleBasePlayer.State projectState(Player player,\n"
        "      SimpleBasePlayer.State state) {\n"
        "    return state;\n"
        "  }\n\n"
        "  // SEMANTIC: app seeks through the returned future; forward the seek\n"
        "  // so ordinary seeking still happens without timeshift replay.\n"
        "  public ListenableFuture<?> seekTo(long positionMs,\n"
        "      Supplier<ListenableFuture<?>> forwardSeek) {\n"
        "    return forwardSeek == null ? Futures.immediateVoidFuture() : forwardSeek.get();\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/MediaSegment.java": java(
        "androidx.media3.common",
        ["android.net.Uri", "java.util.List"],
        "// Top-level class (app imports androidx.media3.common.MediaSegment).\n"
        "public class MediaSegment {\n"
        "  public Uri uri;\n"
        "  public long lengthMs;\n\n"
        "  public MediaSegment() {}\n\n"
        "  public MediaSegment(Uri uri, long lengthMs) {\n"
        "    this.uri = uri;\n"
        "    this.lengthMs = lengthMs;\n"
        "  }\n\n"
        "  // SEMANTIC: app accumulates segment end positions with this.\n"
        "  public long endPositionMs(long startPositionMs) {\n"
        "    return startPositionMs + lengthMs;\n"
        "  }\n\n"
        "  public static boolean hasSegments(MediaItem mediaItem) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public static MediaItem.RequestMetadata withSegments(\n"
        "      MediaItem.RequestMetadata metadata, List<MediaSegment> segments) {\n"
        "    return metadata;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/util/PlaybackRequestHeaders.java": java(
        "androidx.media3.common.util",
        ["android.os.Bundle",
         "androidx.media3.common.MediaItem",
         "java.util.Collections",
         "java.util.Map"],
        "public final class PlaybackRequestHeaders {\n"
        "  private PlaybackRequestHeaders() {}\n\n"
        "  // SEMANTIC: app compares header maps with equals() and iterates\n"
        "  // them; return an empty map, never null.\n"
        "  public static Map<String, String> from(MediaItem mediaItem) {\n"
        "    return Collections.emptyMap();\n"
        "  }\n\n"
        "  public static Bundle toBundle(Map<String, String> headers) {\n"
        "    Bundle bundle = new Bundle();\n"
        "    if (headers != null) {\n"
        "      for (Map.Entry<String, String> entry : headers.entrySet()) {\n"
        "        bundle.putString(entry.getKey(), entry.getValue());\n"
        "      }\n"
        "    }\n"
        "    return bundle;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/AudioPcmCaptureSession.java": java(
        "androidx.media3.common.audio",
        ["androidx.media3.common.Player"],
        "public class AudioPcmCaptureSession {\n"
        "  public AudioPcmCaptureSession(Player player, AudioPcmSource source,\n"
        "      AudioPcmStreamTracker streams) {}\n\n"
        "  // SEMANTIC: app reports a capture failure when start() is false.\n"
        "  public boolean start() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void stop() {}\n\n"
        "  public void drain(Runnable onDrained) {\n"
        "    if (onDrained != null) onDrained.run();\n"
        "  }\n\n"
        "  public boolean isDraining() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public Object getCurrentPeriodUid() {\n"
        "    return null;\n"
        "  }\n\n"
        "  public AudioPcmSource.Stream getStream() {\n"
        "    return null;\n"
        "  }\n\n"
        "  public boolean isCurrent(AudioPcmSource.Stream stream) {\n"
        "    return false;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/AudioPcmStreamTracker.java": java(
        "androidx.media3.common.audio",
        ["androidx.media3.common.Player"],
        "public class AudioPcmStreamTracker {\n"
        "  public AudioPcmStreamTracker() {}\n\n"
        "  public void clear() {}\n\n"
        "  public void requireNewStream() {}\n\n"
        "  public boolean onPositionDiscontinuity(Player.PositionInfo oldPosition,\n"
        "      Player.PositionInfo newPosition, int reason) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public boolean isWaitingForSeek() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public boolean canCapture(int playbackState) {\n"
        "    return false;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/audio/Pcm16AudioBuffers.java": java(
        "androidx.media3.common.audio",
        ["java.nio.ByteBuffer", "java.nio.ByteOrder"],
        "public final class Pcm16AudioBuffers {\n"
        "  private Pcm16AudioBuffers() {}\n\n"
        "  // SEMANTIC: app writes the returned buffer to a WAV file and\n"
        "  // checks hasRemaining(); implement the plain PCM16 math.\n"
        "  public static ByteBuffer downmixStereo(ByteBuffer stereo, int sampleRate) {\n"
        "    ByteBuffer in = stereo.duplicate().order(ByteOrder.LITTLE_ENDIAN);\n"
        "    int frames = in.remaining() / 4;\n"
        "    ByteBuffer out = ByteBuffer.allocate(frames * 2).order(ByteOrder.LITTLE_ENDIAN);\n"
        "    for (int i = 0; i < frames; i++) {\n"
        "      int left = in.getShort();\n"
        "      int right = in.getShort();\n"
        "      out.putShort((short) ((left + right) / 2));\n"
        "    }\n"
        "    out.flip();\n"
        "    return out;\n"
        "  }\n\n"
        "  public static ByteBuffer slice(ByteBuffer data, int sampleRate, int channels,\n"
        "      long startMs, long endMs) {\n"
        "    ByteBuffer in = data.duplicate();\n"
        "    int bytesPerFrame = 2 * Math.max(1, channels);\n"
        "    long startByte = startMs * sampleRate / 1000 * bytesPerFrame;\n"
        "    long endByte = endMs == Long.MAX_VALUE ? in.limit()\n"
        "        : endMs * sampleRate / 1000 * bytesPerFrame;\n"
        "    int from = (int) Math.max(0, Math.min(startByte, in.limit()));\n"
        "    int to = (int) Math.max(from, Math.min(endByte, in.limit()));\n"
        "    in.position(from);\n"
        "    in.limit(to);\n"
        "    return in.slice().order(data.order());\n"
        "  }\n"
        "}\n",
    ),
    "libraries/common/src/main/java/androidx/media3/common/text/SubtitleSelection.java": java(
        "androidx.media3.common.text",
        ["androidx.media3.common.TrackSelectionOverride"],
        "public final class SubtitleSelection {\n"
        "  private SubtitleSelection() {}\n\n"
        "  public static class PrimaryResult {\n"
        "    public boolean applied;\n"
        "    public TrackSelectionOverride promotedSelection;\n\n"
        "    public PrimaryResult() {}\n\n"
        "    public PrimaryResult(boolean applied,\n"
        "        TrackSelectionOverride promotedSelection) {\n"
        "      this.applied = applied;\n"
        "      this.promotedSelection = promotedSelection;\n"
        "    }\n"
        "  }\n"
        "}\n",
    ),
    # ---- libraries/extractor ----
    "libraries/extractor/src/main/java/androidx/media3/extractor/text/CharsetDetector.java": java(
        "androidx.media3.extractor.text",
        ["java.nio.charset.StandardCharsets"],
        "public final class CharsetDetector {\n"
        "  private CharsetDetector() {}\n\n"
        "  // SEMANTIC: app translates the decoded script text.\n"
        "  public static String decode(byte[] bytes) {\n"
        "    return bytes == null ? \"\" : new String(bytes, StandardCharsets.UTF_8);\n"
        "  }\n"
        "}\n",
    ),
    # ---- libraries/exoplayer ----
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/LiveWindowRecovery.java": java(
        "androidx.media3.exoplayer",
        ["androidx.media3.common.PlaybackException", "androidx.media3.common.Player"],
        "public final class LiveWindowRecovery {\n"
        "  private LiveWindowRecovery() {}\n\n"
        "  // SEMANTIC: true would mark the error RECOVERED in the app.\n"
        "  public static boolean maybeRecover(Player player, PlaybackException error) {\n"
        "    return false;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/analytics/ActivePlaybackResources.java": java(
        "androidx.media3.exoplayer.analytics",
        ["androidx.media3.exoplayer.audio.AudioSink",
         "java.util.Collections",
         "java.util.Map"],
        "public class ActivePlaybackResources {\n"
        "  public ActivePlaybackResources(Runnable onAudioOutputChanged) {}\n\n"
        "  public void clear() {}\n\n"
        "  public Map<String, Integer> getAudioDecoders() {\n"
        "    return Collections.emptyMap();\n"
        "  }\n\n"
        "  public Map<String, Integer> getVideoDecoders() {\n"
        "    return Collections.emptyMap();\n"
        "  }\n\n"
        "  public Map<AudioSink.AudioTrackConfig, Integer> getAudioOutputs() {\n"
        "    return Collections.emptyMap();\n"
        "  }\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/chunk/ChunkIndexReader.java": java(
        "androidx.media3.exoplayer.source.chunk",
        ["androidx.media3.extractor.ChunkIndex", "java.io.IOException"],
        "public final class ChunkIndexReader {\n"
        "  private ChunkIndexReader() {}\n\n"
        "  public static ChunkIndex readAfterInitialization(byte[] header,\n"
        "      int indexStart, int indexEnd, String mimeType) throws IOException {\n"
        "    throw new IOException(\"ChunkIndexReader stub\");\n"
        "  }\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/preload/NextMediaItemPreload.java": java(
        "androidx.media3.exoplayer.source.preload",
        ["androidx.media3.common.MediaItem",
         "androidx.media3.common.Player",
         "androidx.media3.exoplayer.ExoPlayer",
         "androidx.media3.exoplayer.source.MediaSource",
         "java.util.function.Consumer",
         "java.util.function.Supplier"],
        "public class NextMediaItemPreload {\n"
        "  public NextMediaItemPreload(ExoPlayer player,\n"
        "      DefaultPreloadManager preloadManager,\n"
        "      Consumer<MediaItem> onPreloadStarted, Runnable onPreloadRemoved) {}\n\n"
        "  public void setPlaybackSource(MediaSource source, long startPositionMs,\n"
        "      long endingMs, boolean endTrimEnabled) {}\n\n"
        "  public void setEndTrimDurationMs(long endingMs) {}\n\n"
        "  public void setCurrentEndTrimDurationMs(long endingMs) {}\n\n"
        "  public boolean isCurrentEndTrimActive() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public long getCurrentOriginalDurationMs() {\n"
        "    return androidx.media3.common.C.TIME_UNSET;\n"
        "  }\n\n"
        "  public void preload(MediaItem mediaItem, long startPositionMs, long endingMs,\n"
        "      Supplier<Boolean> canStart, Consumer<PreloadException> onError) {}\n\n"
        "  public boolean seekToNext() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public boolean setDefaultPositionMs(long positionMs) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public PreloadedMediaItemQueue.Transition consume(\n"
        "      Player.PositionInfo previousPosition, Player.PositionInfo position) {\n"
        "    return null;\n"
        "  }\n\n"
        "  public MediaItem getRegisteredMediaItem() {\n"
        "    return null;\n"
        "  }\n\n"
        "  public MediaSource getMediaSourceForPlayback(MediaItem mediaItem) {\n"
        "    return null;\n"
        "  }\n\n"
        "  public long getStartPositionMs() {\n"
        "    return 0;\n"
        "  }\n\n"
        "  public void clear() {}\n\n"
        "  public void release() {}\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/SideloadedSubtitlePlayer.java": java(
        "androidx.media3.exoplayer.text",
        ["androidx.media3.common.MediaItem",
         "androidx.media3.common.TrackSelectionOverride",
         "androidx.media3.exoplayer.source.MediaSource",
         "java.util.function.Consumer"],
        "public interface SideloadedSubtitlePlayer {\n"
        "  MediaSource.SideloadedSubtitleSupport getSubtitleAdditionSupport(boolean select);\n\n"
        "  boolean addSubtitleTrack(MediaItem.SubtitleConfiguration subtitle,\n"
        "      boolean select, Consumer<TrackSelectionOverride> onCompleted);\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/text/SideloadedSubtitleRequests.java": java(
        "androidx.media3.exoplayer.text",
        ["androidx.media3.common.MediaItem",
         "androidx.media3.common.TrackSelectionOverride",
         "java.util.Collections",
         "java.util.List",
         "java.util.function.Consumer",
         "java.util.function.Predicate"],
        "public class SideloadedSubtitleRequests<T> {\n"
        "  public interface Adder {\n"
        "    boolean add(MediaItem.SubtitleConfiguration subtitle, boolean select,\n"
        "        Consumer<TrackSelectionOverride> onCompleted);\n"
        "  }\n\n"
        "  public interface Completion<T> {\n"
        "    void onComplete(MediaItem.SubtitleConfiguration subtitle, T request,\n"
        "        TrackSelectionOverride selection, boolean current);\n"
        "  }\n\n"
        "  public SideloadedSubtitleRequests(Predicate<T> isCurrent) {}\n\n"
        "  // SEMANTIC: app reports PENDING only when add() returns true.\n"
        "  public boolean add(MediaItem.SubtitleConfiguration subtitle, boolean select,\n"
        "      T request, Adder adder, Completion<T> completion) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public boolean replacePending(String id, T request) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public List<MediaItem.SubtitleConfiguration> getPendingSubtitles() {\n"
        "    return Collections.emptyList();\n"
        "  }\n\n"
        "  public void clear() {}\n"
        "}\n",
    ),
    "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/mediacodec/VideoDecoderSupport.java": java(
        "androidx.media3.exoplayer.mediacodec",
        ["android.view.Display",
         "androidx.media3.common.Format",
         "androidx.media3.exoplayer.DecoderMode"],
        "public class VideoDecoderSupport {\n"
        "  public VideoDecoderSupport(Display display) {}\n\n"
        "  // SEMANTIC: app filters YouTube formats by this; true keeps them.\n"
        "  public boolean supports(Format format, boolean hdr)\n"
        "      throws MediaCodecUtil.DecoderQueryException {\n"
        "    return true;\n"
        "  }\n\n"
        "  public boolean supports(Format format, boolean hdr, DecoderMode mode)\n"
        "      throws MediaCodecUtil.DecoderQueryException {\n"
        "    return true;\n"
        "  }\n"
        "}\n",
    ),
    # ---- libraries/exoplayer_dash ----
    "libraries/exoplayer_dash/src/main/java/androidx/media3/exoplayer/dash/manifest/SingleSegmentDashManifest.java": java(
        "androidx.media3.exoplayer.dash.manifest",
        ["android.net.Uri", "androidx.media3.common.Format", "java.util.List"],
        "public final class SingleSegmentDashManifest {\n"
        "  private SingleSegmentDashManifest() {}\n\n"
        "  public static Uri writeDataUri(long durationSeconds,\n"
        "      List<Representation> videos, List<Representation> audios) {\n"
        "    return Uri.EMPTY;\n"
        "  }\n\n"
        "  public static class Representation {\n"
        "    public Format format;\n"
        "    public String url;\n"
        "    public int initStart;\n"
        "    public int initEnd;\n"
        "    public int indexStart;\n"
        "    public int indexEnd;\n"
        "    public boolean alternate;\n\n"
        "    public Representation() {}\n\n"
        "    public Representation(Format format, String url, int initStart, int initEnd,\n"
        "        int indexStart, int indexEnd, boolean alternate) {\n"
        "      this.format = format;\n"
        "      this.url = url;\n"
        "      this.initStart = initStart;\n"
        "      this.initEnd = initEnd;\n"
        "      this.indexStart = indexStart;\n"
        "      this.indexEnd = indexEnd;\n"
        "      this.alternate = alternate;\n"
        "    }\n"
        "  }\n"
        "}\n",
    ),
    # ---- libraries/datasource ----
    "libraries/datasource/src/main/java/androidx/media3/datasource/IndexedDataSource.java": java(
        "androidx.media3.datasource",
        ["android.net.Uri", "java.io.IOException"],
        "public class IndexedDataSource implements DataSource {\n"
        "  public interface ReaderFactory {\n"
        "    Reader open(Uri uri) throws IOException;\n"
        "  }\n\n"
        "  public interface Reader {\n"
        "    long getLength();\n\n"
        "    Chunk getChunk(long position) throws IOException;\n\n"
        "    void checkReadable() throws IOException;\n"
        "  }\n\n"
        "  public static class Chunk {\n"
        "    public long offset;\n"
        "    public byte[] data;\n\n"
        "    public Chunk() {}\n\n"
        "    public Chunk(long offset, byte[] data) {\n"
        "      this.offset = offset;\n"
        "      this.data = data;\n"
        "    }\n"
        "  }\n\n"
        "  private final ReaderFactory readerFactory;\n"
        "  private Uri uri;\n\n"
        "  public IndexedDataSource(ReaderFactory readerFactory, boolean allowRetry) {\n"
        "    this.readerFactory = readerFactory;\n"
        "  }\n\n"
        "  @Override\n"
        "  public void addTransferListener(TransferListener transferListener) {}\n\n"
        "  @Override\n"
        "  public long open(DataSpec dataSpec) throws IOException {\n"
        "    uri = dataSpec.uri;\n"
        "    Reader reader = readerFactory.open(uri);\n"
        "    reader.checkReadable();\n"
        "    return reader.getLength();\n"
        "  }\n\n"
        "  @Override\n"
        "  public int read(byte[] buffer, int offset, int length) {\n"
        "    return androidx.media3.common.C.RESULT_END_OF_INPUT;\n"
        "  }\n\n"
        "  @Override\n"
        "  public Uri getUri() {\n"
        "    return uri;\n"
        "  }\n\n"
        "  @Override\n"
        "  public void close() {}\n"
        "}\n",
    ),
    "libraries/datasource/src/main/java/androidx/media3/datasource/SchemeDataSource.java": java(
        "androidx.media3.datasource",
        ["java.util.function.Supplier"],
        "public final class SchemeDataSource {\n"
        "  private SchemeDataSource() {}\n\n"
        "  // SEMANTIC: stub routes every scheme to the upstream factory;\n"
        "  // the custom-scheme supplier is never invoked.\n"
        "  public static DataSource.Factory factory(String scheme,\n"
        "      Supplier<DataSource> customFactory, DataSource.Factory upstreamFactory) {\n"
        "    return upstreamFactory;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/datasource/src/main/java/androidx/media3/datasource/cache/RequestCacheKeyFactory.java": java(
        "androidx.media3.datasource.cache",
        ["androidx.media3.datasource.DataSpec", "java.util.Map"],
        "public class RequestCacheKeyFactory implements CacheKeyFactory {\n"
        "  private final String prefix;\n"
        "  private final String scope;\n\n"
        "  public RequestCacheKeyFactory(String prefix, String scope,\n"
        "      Map<String, String> headers) {\n"
        "    this.prefix = prefix;\n"
        "    this.scope = scope;\n"
        "  }\n\n"
        "  @Override\n"
        "  public String buildCacheKey(DataSpec dataSpec) {\n"
        "    String key = dataSpec.key != null ? dataSpec.key : dataSpec.uri.toString();\n"
        "    return prefix + \":\" + scope + \":\" + key;\n"
        "  }\n"
        "}\n",
    ),
    "libraries/datasource_okhttp/src/main/java/androidx/media3/datasource/okhttp/OkHttpBitmapLoader.java": java(
        "androidx.media3.datasource.okhttp",
        ["android.graphics.Bitmap",
         "android.net.Uri",
         "androidx.media3.datasource.DataSourceBitmapLoader",
         "com.google.common.util.concurrent.ListenableFuture",
         "okhttp3.Call"],
        "public class OkHttpBitmapLoader {\n"
        "  private final DataSourceBitmapLoader decoder;\n\n"
        "  public OkHttpBitmapLoader(DataSourceBitmapLoader decoder, int maxBytes) {\n"
        "    this.decoder = decoder;\n"
        "  }\n\n"
        "  public ListenableFuture<Bitmap> loadBitmap(Call call) {\n"
        "    return decoder.loadBitmap(Uri.parse(call.request().url().toString()));\n"
        "  }\n"
        "}\n",
    ),
    # ---- libraries/ui ----
    "libraries/ui/src/main/java/androidx/media3/ui/DiscMenuKeyDispatcher.java": java(
        "androidx.media3.ui",
        ["android.view.KeyEvent",
         "androidx.media3.common.DiscMenuController",
         "java.util.function.Consumer"],
        "public class DiscMenuKeyDispatcher {\n"
        "  public DiscMenuKeyDispatcher() {}\n\n"
        "  public boolean dispatch(KeyEvent event, DiscMenuController menu,\n"
        "      Consumer<String> onOpenMenu) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void reset() {}\n"
        "}\n",
    ),
    "libraries/ui/src/main/java/androidx/media3/ui/SeekKeyDispatcher.java": java(
        "androidx.media3.ui",
        ["android.view.KeyEvent", "java.util.function.Consumer"],
        "public class SeekKeyDispatcher {\n"
        "  // Default methods: app activities override all three, but a\n"
        "  // default keeps any other implementor compiling.\n"
        "  public interface Listener {\n"
        "    default void onSeeking(long timeMs) {}\n\n"
        "    default void onSeekEnd(long timeMs) {}\n\n"
        "    default void onSeekCancel() {}\n"
        "  }\n\n"
        "  public SeekKeyDispatcher(long seekIntervalMs, long commitDelayMs,\n"
        "      Listener listener, Consumer<KeyEvent> onSeekUnavailable) {}\n\n"
        "  public boolean dispatch(KeyEvent event) {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void cancel() {}\n"
        "}\n",
    ),
    "libraries/ui/src/main/java/androidx/media3/ui/SubtitleViewOverlay.java": java(
        "androidx.media3.ui",
        ["androidx.media3.common.text.Cue",
         "java.util.List",
         "java.util.function.Consumer"],
        "public class SubtitleViewOverlay {\n"
        "  public SubtitleViewOverlay(Consumer<SubtitleView> initializer) {}\n\n"
        "  public void bind(PlayerView playerView) {}\n\n"
        "  public void unbind(PlayerView playerView) {}\n\n"
        "  public SubtitleView getSubtitleView() {\n"
        "    return null;\n"
        "  }\n\n"
        "  public void setCues(List<Cue> cues) {}\n"
        "}\n",
    ),
    # ---- libraries/mpvplayer ----
    "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvScriptClient.java": java(
        "androidx.media3.mpvplayer", [],
        "public class MpvScriptClient {\n"
        "  public MpvScriptClient() {}\n\n"
        "  public boolean isLoaded() {\n"
        "    return false;\n"
        "  }\n\n"
        "  public void close() {}\n"
        "}\n",
    ),
    "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvTrackSource.java": java(
        "androidx.media3.mpvplayer",
        ["android.net.Uri",
         "androidx.media3.common.Format",
         "java.util.List",
         "java.util.function.Supplier"],
        "// The data-source supplier is Supplier<?> on purpose: the app passes\n"
        "// a method reference returning androidx.media3.datasource.DataSource,\n"
        "// and lib-mpvplayer may not depend on lib-datasource.\n"
        "public class MpvTrackSource {\n"
        "  public List<Track> tracks;\n"
        "  public long durationMs;\n\n"
        "  public MpvTrackSource(List<Track> tracks, long durationMs,\n"
        "      Supplier<?> dataSourceFactory, Runnable onRelease) {\n"
        "    this.tracks = tracks;\n"
        "    this.durationMs = durationMs;\n"
        "  }\n\n"
        "  public static class Track {\n"
        "    public Uri uri;\n"
        "    public Format format;\n\n"
        "    public Track() {}\n\n"
        "    public Track(Uri uri, Format format) {\n"
        "      this.uri = uri;\n"
        "      this.format = format;\n"
        "    }\n"
        "  }\n"
        "}\n",
    ),
}

# Nested types inserted into parent classes that already exist in the
# media tree. (parent rel path, declaration marker, code)
NESTED = [
    (
        "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/iso/BdjRuntime.java",
        "interface Provider",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public interface Provider {\n"
        "    default String getBdjRuntimePackageName() {\n"
        "      return null;\n"
        "    }\n"
        "  }\n",
    ),
    (
        "libraries/exoplayer_hls/src/main/java/androidx/media3/exoplayer/hls/CmgConfiguration.java",
        "interface Provider",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public interface Provider {\n"
        "    default CmgConfiguration getCmgConfiguration() {\n"
        "      return null;\n"
        "    }\n"
        "  }\n",
    ),
    (
        "libraries/common/src/main/java/androidx/media3/common/PlayerTransferState.java",
        "class PlaybackSnapshot",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public static class PlaybackSnapshot {\n"
        "    public int selectedEditionIndex;\n"
        "    public long sourcePositionMs;\n"
        "    public long positionMs;\n\n"
        "    public PlaybackSnapshot() {}\n\n"
        "    public static PlaybackSnapshot fromPlayer(Player player, long positionMs,\n"
        "        androidx.media3.common.text.SubtitleOffsets subtitleOffsets) {\n"
        "      PlaybackSnapshot snapshot = new PlaybackSnapshot();\n"
        "      snapshot.positionMs = positionMs;\n"
        "      snapshot.sourcePositionMs = positionMs;\n"
        "      snapshot.selectedEditionIndex = C.INDEX_UNSET;\n"
        "      return snapshot;\n"
        "    }\n\n"
        "    public long getResumePositionMs(boolean useLiveDefaultPosition) {\n"
        "      return positionMs;\n"
        "    }\n\n"
        "    public void applySettingsTo(Player player,\n"
        "        java.util.function.Consumer<androidx.media3.common.text.SubtitleOffsets> subtitleOffsets) {}\n"
        "  }\n",
    ),
    (
        "libraries/common/src/main/java/androidx/media3/common/text/SubtitleContent.java",
        "interface Loader",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public interface Loader {\n"
        "    SubtitleContent load(androidx.media3.common.MediaItem mediaItem, android.net.Uri uri,\n"
        "        androidx.media3.common.Format format)\n"
        "        throws java.io.IOException;\n"
        "  }\n",
    ),
    (
        "libraries/transformer/src/main/java/androidx/media3/transformer/AudioClipReader.java",
        "class Source",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public static class Source {\n"
        "    public Source() {}\n\n"
        "    public androidx.media3.exoplayer.source.MediaSource.Factory createFactory(\n"
        "        androidx.media3.datasource.DataSource.Factory dataSourceFactory,\n"
        "        androidx.media3.common.MediaItem mediaItem) {\n"
        "      return null;\n"
        "    }\n"
        "  }\n",
    ),
    (
        "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/preload/PreloadedMediaItemQueue.java",
        "class Transition",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public static class Transition {\n"
        "    public androidx.media3.exoplayer.source.MediaSource source;\n"
        "    public long previousPositionMs;\n"
        "    public long previousDurationMs;\n\n"
        "    public Transition() {}\n\n"
        "    public void removePreviousMediaItem() {}\n"
        "  }\n",
    ),
    (
        "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/libass/LibassPlaybackSession.java",
        "interface SourceFactory",
        "  // Stub nested type used by the FongMi/TV 5.9.5 app.\n"
        "  public interface SourceFactory {\n"
        "    androidx.media3.exoplayer.source.DefaultMediaSourceFactory create(\n"
        "        androidx.media3.datasource.DataSource.Factory dataSourceFactory);\n"
        "  }\n",
    ),
]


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


def write_stub(rel, content):
    path = os.path.join(MEDIA, rel)
    if os.path.exists(path):
        print("SKIP (already exists): %s" % rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote %s" % rel)


def append_nested(rel, marker, code):
    path = resolve_path(os.path.join(MEDIA, rel))
    text = open(path, encoding="utf-8").read()
    if marker in text:
        print("SKIP nested %s already in %s" % (marker, rel))
        return
    stripped = text.rstrip()
    if not stripped.endswith("}"):
        raise SystemExit("file does not end with }: %s" % path)
    text = stripped[:-1].rstrip() + "\n" + code + "}\n"
    open(path, "w", encoding="utf-8").write(text)
    print("patched %s (+ nested %s)" % (rel, marker))


def main():
    for rel, content in STUBS.items():
        write_stub(rel, content)
    for rel, marker, code in NESTED:
        append_nested(rel, marker, code)

    checks = [(rel, os.path.basename(rel)[:-5]) for rel in STUBS]
    checks += [(rel, marker) for rel, marker, _code in NESTED]
    for rel, marker in checks:
        path = resolve_path(os.path.join(MEDIA, rel))
        text = open(path, encoding="utf-8").read()
        if marker not in text:
            raise SystemExit("check failed: %s not in %s" % (marker, path))
    print("OK round-13 5.9.5 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
