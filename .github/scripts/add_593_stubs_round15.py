#!/usr/bin/env python3
"""Round 15 of the media stubs (FongMi/TV 5.9.5 app, method-level gaps).

Build run 50461459872: round14 cleared its batch; 102 javac errors
remain (leanback/mobile, ~46 distinct), again missing methods on
existing media classes plus three type mismatches. Signatures derived
from app call sites in the 5.9.5 source tree. Methods are no-ops
returning safe defaults; return values the app branches on are marked
SEMANTIC, guesses GUESS.

Type-mismatch fixes:
  - ActivePlaybackResources (round13 stub) must implement
    AnalyticsListener: the app passes it to addAnalyticsListener.
  - NextMediaItemPreload.preload (round13 stub) took
    java.util.function.Supplier; the app passes guava Supplier.
  - MpvPlayer.setSubtitleContentLoader takes MpvSubtitleContentLoader
    in the media tree, but the app passes SubtitleFileContent, which
    implements SubtitleContent.Loader (round13 nested stub). Retype
    every MpvSubtitleContentLoader token in MpvPlayer.java to
    SubtitleContent.Loader (lib-common cannot depend on lib-mpvplayer,
    so making Loader extend the mpv interface is not an option).
  - SeekKeyDispatcher.Listener (round13 stub) lacks canSeek(), which
    LiveActivity overrides via SeekInput.Listener.
  - Fetcher.Session.fetchSegment: round14's insert did not land in
    the Session span (MGTVFetcher still errors), so this round checks
    for the marker inside the Session span only and inserts there.

Insertions go before the outer class's final closing brace (last
column-0 "}"), skip when the signature marker is already present,
and fail loudly when a target file cannot be found.
"""

import os
import re

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
MEDIA = os.path.join(ROOT, "media")


def lib(module, package_path, name):
    return os.path.join(
        MEDIA, "libraries", module, "src", "main", "java",
        *package_path.split("/"), name)


COMMON = ("common", "androidx/media3/common")
EXO = ("exoplayer", "androidx/media3/exoplayer")
UI = ("ui", "androidx/media3/ui")
MPV = ("mpvplayer", "androidx/media3/mpvplayer")
DATASOURCE = ("datasource", "androidx/media3/datasource")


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
    """Insert code before the outer class's closing brace."""
    path = resolve_path(primary)
    text = read(path)
    if marker in text:
        print("SKIP (already present): %s :: %s"
              % (os.path.basename(path), marker))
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
    """Return (body_start, body_end) brace span of `class/interface <nested>`."""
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


def insert_into_nested(primary, nested, marker, code):
    """Insert into a nested class; marker check is scoped to its span."""
    path = resolve_path(primary)
    text = read(path)
    body_start, idx = _nested_span(text, nested, path)
    if marker in text[body_start:idx]:
        print("SKIP (already present in %s): %s :: %s"
              % (nested, os.path.basename(path), marker))
        return
    text = text[:idx] + "\n" + code + text[idx:]
    write(path, text)
    print("inserted into nested %s: %s :: %s"
          % (nested, os.path.basename(path), marker))


def replace_signature(primary, old, new, label):
    path = resolve_path(primary)
    text = read(path)
    if new in text:
        print("SKIP (already fixed): %s :: %s"
              % (os.path.basename(path), label))
        return
    if old not in text:
        raise SystemExit(
            "expected earlier stub signature not found in %s: %s" % (path, old))
    write(path, text.replace(old, new, 1))
    print("fixed signature: %s :: %s" % (os.path.basename(path), label))


def regex_replace(primary, pattern, replacement, label, already=None):
    path = resolve_path(primary)
    text = read(path)
    if already is not None and already in text:
        print("SKIP (already fixed): %s :: %s"
              % (os.path.basename(path), label))
        return
    new_text, count = re.subn(pattern, replacement, text, count=1)
    if count == 0:
        raise SystemExit("pattern not found in %s: %s" % (path, pattern))
    write(path, new_text)
    print("regex fixed: %s :: %s" % (os.path.basename(path), label))


def main():
    # ---- fixes to our own earlier stubs / type mismatches ----
    replace_signature(
        lib(*EXO, "analytics/ActivePlaybackResources.java"),
        "public class ActivePlaybackResources {",
        "public class ActivePlaybackResources implements AnalyticsListener {",
        "ActivePlaybackResources implements AnalyticsListener")
    replace_signature(
        lib(*EXO, "source/preload/NextMediaItemPreload.java"),
        "import java.util.function.Supplier;",
        "import com.google.common.base.Supplier;",
        "preload canStart is guava Supplier")
    insert_into_nested(
        lib(*UI, "SeekKeyDispatcher.java"), "Listener",
        "default boolean canSeek()",
        "    default boolean canSeek() {\n"
        "      return true;\n"
        "    }\n")
    insert_into_nested(
        lib(*UI, "danmaku/fetcher/Fetcher.java"), "Session",
        "fetchSegment(int segmentNumber)",
        "    default java.util.List<androidx.media3.ui.danmaku.Danmaku>"
        " fetchSegment(int segmentNumber) throws java.io.IOException {"
        " return java.util.Collections.emptyList(); }\n")

    # MpvPlayer.setSubtitleContentLoader: retype MpvSubtitleContentLoader
    # tokens to SubtitleContent.Loader (see module docstring).
    mpv_player = resolve_path(lib(*MPV, "MpvPlayer.java"))
    text = read(mpv_player)
    if "MpvSubtitleContentLoader" in text:
        text = re.sub(
            r"import\s+androidx\.media3\.mpvplayer\.MpvSubtitleContentLoader;\s*\n",
            "", text)
        text = text.replace(
            "MpvSubtitleContentLoader",
            "androidx.media3.common.text.SubtitleContent.Loader")
        write(mpv_player, text)
        print("retyped MpvSubtitleContentLoader -> SubtitleContent.Loader"
              " in MpvPlayer.java")
    else:
        print("SKIP (no MpvSubtitleContentLoader token): MpvPlayer.java")

    # ---- ExoPlayer: sideloaded subtitle defaults + Builder timeout ----
    exo_player = lib(*EXO, "ExoPlayer.java")
    # PlayerEngine does `getPlayer() instanceof SideloadedSubtitlePlayer`,
    # so the interface must extend it; default methods below keep
    # ExoPlayerImpl compiling.
    regex_replace(
        exo_player,
        r"(interface ExoPlayer extends [^{]+?)\s*\{",
        r"\1, androidx.media3.exoplayer.text.SideloadedSubtitlePlayer {",
        "ExoPlayer extends SideloadedSubtitlePlayer",
        already="SideloadedSubtitlePlayer")
    insert_member(exo_player,
        "getSubtitleAdditionSupport(boolean select)",
        "  // SEMANTIC: UNAVAILABLE disables dynamic subtitle addition.\n"
        "  default androidx.media3.exoplayer.source.MediaSource"
        ".SideloadedSubtitleSupport getSubtitleAdditionSupport(boolean select) {"
        " return androidx.media3.exoplayer.source.MediaSource"
        ".SideloadedSubtitleSupport.UNAVAILABLE; }\n")
    insert_member(exo_player,
        "addSubtitleTrack(androidx.media3.common.MediaItem.SubtitleConfiguration subtitle,",
        "  default boolean addSubtitleTrack("
        "androidx.media3.common.MediaItem.SubtitleConfiguration subtitle,"
        " boolean select, androidx.media3.common.util.Consumer<"
        "androidx.media3.common.TrackSelectionOverride> onCompleted) {"
        " return false; }\n")
    insert_into_nested(exo_player, "Builder",
        "setStuckRebufferingDetectionTimeoutMs(int timeoutMs)",
        "    public Builder setStuckRebufferingDetectionTimeoutMs(int timeoutMs) {"
        " return this; }\n")

    # ---- DecoderManager / DecoderMode ----
    decoder_manager = lib(*EXO, "DecoderManager.java")
    insert_member(decoder_manager, "setTunnelingEnabled(boolean enabled)",
        "  public void setTunnelingEnabled(boolean enabled) {}\n")
    insert_member(decoder_manager,
        "canRetryAfterTunnelingChange(androidx.media3.common.PlaybackException error,",
        "  // SEMANTIC: false means no retry after a tunneling change.\n"
        "  public boolean canRetryAfterTunnelingChange("
        "androidx.media3.common.PlaybackException error, boolean enabled) {"
        " return false; }\n")
    insert_member(decoder_manager, "getDecoderMode(int trackType)",
        "  public androidx.media3.common.DecoderMode getDecoderMode(int trackType) {"
        " return null; }\n")
    insert_member(decoder_manager,
        "setDecoderMode(int trackType, androidx.media3.common.DecoderMode mode)",
        "  public void setDecoderMode(int trackType,"
        " androidx.media3.common.DecoderMode mode) {}\n")
    insert_member(decoder_manager,
        "canRetryWithDecoderMode(androidx.media3.common.PlaybackException error,",
        "  public boolean canRetryWithDecoderMode("
        "androidx.media3.common.PlaybackException error, int trackType,"
        " androidx.media3.common.DecoderMode mode) { return false; }\n")
    insert_member(lib(*EXO, "DecoderMode.java"), "getSupportedModes(int trackType)",
        "  // GUESS: empty list; PlayerSetting.contains() then reports every"
        " mode unsupported.\n"
        "  public static java.util.List<androidx.media3.common.DecoderMode>"
        " getSupportedModes(int trackType) {"
        " return java.util.Collections.emptyList(); }\n")

    # ---- Libass ----
    libass_controller = lib(*EXO, "libass/LibassSubtitleController.java")
    insert_member(libass_controller,
        "applyPrimaryTextTrackSelectionOverride(androidx.media3.common.TrackSelectionOverride selection)",
        "  public androidx.media3.common.text.SubtitleSelection.PrimaryResult"
        " applyPrimaryTextTrackSelectionOverride("
        "androidx.media3.common.TrackSelectionOverride selection) {"
        " return new androidx.media3.common.text.SubtitleSelection"
        ".PrimaryResult(false, selection); }\n")
    insert_member(libass_controller,
        "setSecondaryTextTrackSelection(boolean auto,",
        "  public void setSecondaryTextTrackSelection(boolean auto,"
        " androidx.media3.common.TrackSelectionOverride selection) {}\n")
    insert_member(libass_controller,
        "getCurrentSubtitleEndTimeUs(androidx.media3.common.TrackSelectionOverride selection,",
        "  public long getCurrentSubtitleEndTimeUs("
        "androidx.media3.common.TrackSelectionOverride selection,"
        " androidx.media3.exoplayer.text.SubtitleTranscriptSession session,"
        " java.lang.String text) { return androidx.media3.common.C.TIME_UNSET; }\n")
    libass_session = lib(*EXO, "libass/LibassPlaybackSession.java")
    insert_member(libass_session,
        "configureRendererFactory(androidx.media3.exoplayer.DefaultRenderersFactory factory)",
        "  public void configureRendererFactory("
        "androidx.media3.exoplayer.DefaultRenderersFactory factory) {}\n")
    insert_member(libass_session,
        "setPreloadMediaItem(androidx.media3.common.MediaItem mediaItem,"
        " androidx.media3.exoplayer.text.SubtitleTranscriptSession session)",
        "  public void setPreloadMediaItem(androidx.media3.common.MediaItem mediaItem,"
        " androidx.media3.exoplayer.text.SubtitleTranscriptSession session) {}\n")
    insert_member(libass_session,
        "createMediaSource(androidx.media3.common.MediaItem mediaItem,"
        " androidx.media3.extractor.DefaultExtractorsFactory extractorsFactory,",
        "  // SEMANTIC/GUESS: no libass wrapping; the creator gets a plain"
        " SourceFactory. Context and setDataSourceFactory are reached by"
        " reflection so this compiles regardless of media-tree API shape;"
        " if either fails the factory falls back to its default data"
        " source (no app headers/cache).\n"
        "  public androidx.media3.exoplayer.source.MediaSource createMediaSource("
        "androidx.media3.common.MediaItem mediaItem,"
        " androidx.media3.extractor.DefaultExtractorsFactory extractorsFactory,"
        " androidx.media3.exoplayer.text.SubtitleTranscriptSession session,"
        " java.util.function.Function<SourceFactory,"
        " androidx.media3.exoplayer.source.MediaSource> creator) {\n"
        "    return creator.apply(dataSourceFactory -> {\n"
        "      android.content.Context context = null;\n"
        "      try {\n"
        "        context = (android.content.Context) Class.forName("
        "\"android.app.ActivityThread\").getMethod(\"currentApplication\")"
        ".invoke(null);\n"
        "      } catch (Exception ignored) {}\n"
        "      androidx.media3.exoplayer.source.DefaultMediaSourceFactory factory ="
        " new androidx.media3.exoplayer.source.DefaultMediaSourceFactory("
        "context, extractorsFactory);\n"
        "      try {\n"
        "        factory.getClass().getMethod(\"setDataSourceFactory\","
        " androidx.media3.datasource.DataSource.Factory.class)"
        ".invoke(factory, dataSourceFactory);\n"
        "      } catch (Exception ignored) {}\n"
        "      return factory;\n"
        "    });\n"
        "  }\n")
    insert_member(lib(*EXO, "text/SubtitleTranscriptSession.java"),
        "getExternalSubtitleUri(androidx.media3.common.TrackSelectionOverride selection)",
        "  public android.net.Uri getExternalSubtitleUri("
        "androidx.media3.common.TrackSelectionOverride selection) { return null; }\n")

    # ---- preload managers ----
    disk_preload = lib(*EXO, "source/preload/DiskPreloadManager.java")
    insert_member(disk_preload,
        "canStart(androidx.media3.common.MediaItem mediaItem, boolean proxy)",
        "  // SEMANTIC/GUESS: false disables disk preload entirely.\n"
        "  public static boolean canStart(androidx.media3.common.MediaItem mediaItem,"
        " boolean proxy) { return false; }\n")
    insert_member(disk_preload,
        "startFromPlaybackManifest(androidx.media3.exoplayer.ExoPlayer player,",
        "  public void startFromPlaybackManifest("
        "androidx.media3.exoplayer.ExoPlayer player,"
        " androidx.media3.common.MediaItem mediaItem, Options options) {}\n")
    insert_into_nested(disk_preload, "Builder",
        "setCacheKeyFactory(androidx.media3.datasource.cache.CacheKeyFactory cacheKeyFactory)",
        "    public Builder setCacheKeyFactory("
        "androidx.media3.datasource.cache.CacheKeyFactory cacheKeyFactory) {"
        " return this; }\n")
    preload_manager = lib(*EXO, "source/preload/DefaultPreloadManager.java")
    insert_member(preload_manager,
        "setDolbyVisionOutputPolicy(androidx.media3.exoplayer.ExoPlayer player, int policy)",
        "  public void setDolbyVisionOutputPolicy("
        "androidx.media3.exoplayer.ExoPlayer player, int policy) {}\n")
    insert_member(preload_manager,
        "setAudioPassthroughEnabled(androidx.media3.exoplayer.ExoPlayer player, boolean enabled)",
        "  public void setAudioPassthroughEnabled("
        "androidx.media3.exoplayer.ExoPlayer player, boolean enabled) {}\n")

    # ---- renderers factories ----
    renderers_factory = lib(*EXO, "DefaultRenderersFactory.java")
    insert_member(renderers_factory,
        "setSecondaryTextOutput(androidx.media3.exoplayer.text.TextOutput secondaryTextOutput)",
        "  public DefaultRenderersFactory setSecondaryTextOutput("
        "androidx.media3.exoplayer.text.TextOutput secondaryTextOutput) {"
        " return this; }\n")
    insert_member(renderers_factory,
        "setAudioProcessors(androidx.media3.common.audio.AudioProcessor... audioProcessors)",
        "  public DefaultRenderersFactory setAudioProcessors("
        "androidx.media3.common.audio.AudioProcessor... audioProcessors) {"
        " return this; }\n")
    ffmpeg_factory = lib("decoder_ffmpeg", "androidx/media3/decoder/ffmpeg",
                         "FfmpegMotionRenderersFactory.java")
    insert_member(ffmpeg_factory, "setEnableAudioDecoderFallback(boolean enabled)",
        "  public void setEnableAudioDecoderFallback(boolean enabled) {}\n")
    insert_member(ffmpeg_factory,
        "experimentalSetEnableDolbyVisionP7Fel(boolean enabled)",
        "  public void experimentalSetEnableDolbyVisionP7Fel(boolean enabled) {}\n")

    # ---- media source factories / cache ----
    insert_member(lib(*EXO, "source/DefaultMediaSourceFactory.java"),
        "setProgressiveLiveFromMediaItem(androidx.media3.common.MediaItem mediaItem)",
        "  public DefaultMediaSourceFactory setProgressiveLiveFromMediaItem("
        "androidx.media3.common.MediaItem mediaItem) { return this; }\n")
    content_type = lib(*EXO, "source/ContentTypeResolvingMediaSource.java")
    insert_member(content_type,
        "withManifestReuse(androidx.media3.datasource.DataSource.Factory upstream)",
        "  // SEMANTIC: no manifest reuse; upstream factory used as-is.\n"
        "  public static androidx.media3.datasource.DataSource.Factory"
        " withManifestReuse(androidx.media3.datasource.DataSource.Factory upstream) {"
        " return upstream; }\n")
    insert_into_nested(content_type, "Factory",
        "setMediaUriResolver(java.util.function.Function<android.net.Uri, android.net.Uri> resolver)",
        "    public Factory setMediaUriResolver(java.util.function.Function"
        "<android.net.Uri, android.net.Uri> resolver) { return this; }\n")
    insert_member(lib(*EXO, "source/ConcatenatingMediaSource2.java"),
        "createFromMediaItem(androidx.media3.common.MediaItem mediaItem,",
        "  public static androidx.media3.exoplayer.source.MediaSource"
        " createFromMediaItem(androidx.media3.common.MediaItem mediaItem,"
        " java.util.function.Function<androidx.media3.common.MediaItem,"
        " androidx.media3.exoplayer.source.MediaSource> creator) {"
        " return creator.apply(mediaItem); }\n")
    insert_member(lib(*DATASOURCE, "ProgressiveIsoCache.java"),
        "withReadOnlyCache(androidx.media3.datasource.DataSource.Factory upstream,",
        "  // SEMANTIC: no read-only cache layer; upstream used as-is.\n"
        "  public static androidx.media3.datasource.DataSource.Factory"
        " withReadOnlyCache(androidx.media3.datasource.DataSource.Factory upstream,"
        " androidx.media3.datasource.cache.Cache cache,"
        " androidx.media3.datasource.cache.CacheKeyFactory cacheKeyFactory) {"
        " return upstream; }\n")
    insert_member(lib(*DATASOURCE, "cache/LeastRecentlyUsedCacheEvictor.java"),
        "setMaxBytes(long maxBytes)",
        "  public void setMaxBytes(long maxBytes) {}\n")

    # ---- misc exo ----
    insert_member(lib(*EXO, "iso/IsoNavigationPlayerController.java"),
        "canPreload(androidx.media3.common.MediaItem mediaItem)",
        "  // SEMANTIC/GUESS: true lets the preload attempt proceed.\n"
        "  public boolean canPreload(androidx.media3.common.MediaItem mediaItem) {"
        " return true; }\n")
    insert_member(lib(*EXO, "audio/ExoAudioEffectController.java"),
        "hasApplyError()",
        "  public boolean hasApplyError() { return false; }\n")
    insert_member(lib(*COMMON, "MimeTypes.java"),
        "isBitmapSubtitle(java.lang.String mimeType)",
        "  // GUESS: bitmap subtitle mime types by literal value.\n"
        "  public static boolean isBitmapSubtitle(java.lang.String mimeType) {"
        " return \"application/pgs\".equals(mimeType)"
        " || \"application/dvbsubs\".equals(mimeType)"
        " || \"application/vobsub\".equals(mimeType); }\n")

    # ---- mpv ----
    insert_member(lib(*MPV, "MpvAndroidOptions.java"),
        "supportsVulkan(android.content.Context context)",
        "  // SEMANTIC/GUESS: false disables Vulkan/motion options in the UI.\n"
        "  public static boolean supportsVulkan(android.content.Context context) {"
        " return false; }\n")
    mpv_config = lib(*MPV, "MpvPlayerConfig.java")
    insert_into_nested(mpv_config, "Builder",
        "setAndroidSubtitleLayoutDefaults(double referenceHeight, int bottomMargin)",
        "    public Builder setAndroidSubtitleLayoutDefaults(double referenceHeight,"
        " int bottomMargin) { return this; }\n")
    insert_into_nested(mpv_config, "Builder",
        "addAndroidPlaybackDefaults(androidx.media3.mpvplayer.MpvAndroidOptions.Builder android,",
        "    public Builder addAndroidPlaybackDefaults("
        "androidx.media3.mpvplayer.MpvAndroidOptions.Builder android,"
        " boolean gpuNext, boolean vulkan, int motionFps,"
        " boolean vulkanSupported) { return this; }\n")

    checks = [
        (lib(*EXO, "analytics/ActivePlaybackResources.java"),
         "implements AnalyticsListener"),
        (lib(*EXO, "ExoPlayer.java"), "SideloadedSubtitlePlayer"),
        (lib(*EXO, "DecoderManager.java"), "setTunnelingEnabled(boolean enabled)"),
        (lib(*EXO, "libass/LibassSubtitleController.java"),
         "applyPrimaryTextTrackSelectionOverride"),
        (lib(*EXO, "source/preload/DiskPreloadManager.java"), "canStart("),
        (lib(*DATASOURCE, "ProgressiveIsoCache.java"), "withReadOnlyCache("),
        (lib(*MPV, "MpvAndroidOptions.java"), "supportsVulkan("),
        (lib(*UI, "danmaku/fetcher/Fetcher.java"), "fetchSegment(int segmentNumber)"),
    ]
    for path, marker in checks:
        if marker not in read(resolve_path(path)):
            raise SystemExit("check failed: %s not in %s" % (marker, path))
    print("OK round-15 5.9.5 media stubs added (%d checks)" % len(checks))


if __name__ == "__main__":
    main()
