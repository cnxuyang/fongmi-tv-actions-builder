#!/usr/bin/env python3
"""Round 5 of the 5.9.3 media stubs (companion to add_593_stubs.py and
add_593_stubs_round4.py).

Main build #12 (run 48292459957) failed :app:compileLeanbackReleaseJavaWithJavac
with 37 "cannot find symbol" errors. The round-4 nested types (LiveOutput,
Stream, Status, Chunk) all compiled, so this round only adds the methods,
constructors and fields the app calls on those types and on the neighbouring
classes:
  - SubtitleTrackInfo: public fields externalUri (Uri), embeddedMimeType
    (String), matroskaTrackNumber (int), read by PlayerManager when it builds
    a SubtitleTranslationTrack (liveOutput itself came from round 4);
  - AudioPcmSource: capture(Object) -> boolean and drain(Runnable) -> void,
    called by AudioSubtitleTranslation (stream() already compiled in #12);
  - MpvPlayer: getPendingAudioPassthroughChange() -> AudioPassthroughChange,
    isExternalAudioTrack(TrackSelectionOverride) -> boolean and
    setStartupScripts(List<File>, BiConsumer<File, Boolean>) -> void, called
    by PlayerManager / MpvScriptSession (getPlaybackPcmCapture() and
    getSubtitleTrackInfo() already compiled in #12);
  - PlayerTransferState.PlaybackSettings (nested): static fromPlayer(Player,
    SubtitleOffsets) -> PlaybackSettings and applyTo(Player,
    Consumer<SubtitleOffsets>) -> void, called by PlayerManager
    (SubtitleOffsets lives in androidx.media3.common.text, so the inserted
    methods use that fully qualified name);
  - TimeshiftTimeline: the (Clock) constructor plus start(MediaItem),
    clear(), isReplaying(), onSourceRestart(), updateWindow(long, long),
    getDurationMs(), getPositionMs(Player), projectState(Player, State),
    getSeekTimeMs(long) and onSourceResolved(long), called by
    TimeshiftPlayback;
  - HlsPlaybackTimeline: the (Player, MediaItem) constructor, a nested
    Update enum (INVALIDATED, UNAVAILABLE, the only two cases of the switch
    in PrefetchedAudioSubtitleTranslation), static canRead(Player, MediaItem),
    update(Timeline, long) -> Update and createMediaSourceFactory(
    DataSource.Factory, Supplier<MediaSource.Factory>) -> MediaSource.Factory;
  - AudioClipReader: the (Context, MediaSource.Factory, int, int,
    TrackSelectionOverride) constructor, static supports(MediaItem),
    readPcm(MediaItem, long, long, TeeAudioProcessor.AudioBufferSink,
    Runnable, Consumer<Exception>), export(MediaItem, long, long,
    Consumer<File>, Consumer<Exception>) and close(), called by
    PrefetchedAudioSubtitleTranslation. The 4th readPcm parameter is declared
    as AudioBufferSink because the app passes a SpeechAudioWindows, an app
    class that implements TeeAudioProcessor.AudioBufferSink; lib-transformer
    depends on lib-exoplayer, so the type resolves there.
  - MatroskaSubtitleFileReader: static readAss(Uri, int) -> byte[] and
    readText(Uri, int, String) -> SubtitleContent, called by
    SubtitleTranslation;
  - PlayerView (lib-ui): addSubtitleView(SubtitleView) and
    removeSubtitleView(SubtitleView), called by LiveSubtitleOverlay.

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
HLS = os.path.join(
    "libraries", "exoplayer_hls", "src", "main", "java",
    "androidx", "media3", "exoplayer", "hls")
TRANSFORMER = os.path.join(
    "libraries", "transformer", "src", "main", "java",
    "androidx", "media3", "transformer")
MPVPLAYER = os.path.join(
    "libraries", "mpvplayer", "src", "main", "java",
    "androidx", "media3", "mpvplayer")
UI = os.path.join(
    "libraries", "ui", "src", "main", "java",
    "androidx", "media3", "ui")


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


def insert_into_nested(path, nested, marker, code):
    """Insert code before the closing brace of the named nested class,
    located by brace counting from its declaration. Used for
    PlayerTransferState.PlaybackSettings, which round 1 added as a nested
    class of the real PlayerTransferState."""
    text = _read(path)
    if marker in text:
        print(f"SKIP nested member already present in {path}: {marker}")
        return False
    idx = text.find("class " + nested)
    if idx < 0:
        raise SystemExit(f"FAIL: nested class {nested} not found in {path}")
    open_brace = text.find("{", idx)
    if open_brace < 0:
        raise SystemExit(
            f"FAIL: no brace after nested class {nested} in {path}")
    depth = 0
    i = open_brace
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    if depth != 0:
        raise SystemExit(
            f"FAIL: unbalanced braces in nested class {nested} in {path}")
    _write(path, text[:i] + code + text[i:])
    print(f"patched nested {nested} in {path}: + {marker}")
    return True


def main():
    subtitle = os.path.join(MEDIA, TEXT, "SubtitleTrackInfo.java")
    pcm_source = os.path.join(MEDIA, AUDIO, "AudioPcmSource.java")
    mpv = os.path.join(MEDIA, MPVPLAYER, "MpvPlayer.java")
    transfer = os.path.join(MEDIA, COMMON, "PlayerTransferState.java")
    timeshift = os.path.join(MEDIA, COMMON, "TimeshiftTimeline.java")
    hls = os.path.join(MEDIA, HLS, "HlsPlaybackTimeline.java")
    clip = os.path.join(MEDIA, TRANSFORMER, "AudioClipReader.java")
    matroska = os.path.join(MEDIA, TEXT, "MatroskaSubtitleFileReader.java")
    player_view = os.path.join(MEDIA, UI, "PlayerView.java")
    for path in (subtitle, pcm_source, mpv, transfer, timeshift, hls,
                 clip, matroska, player_view):
        if not os.path.exists(path):
            raise SystemExit(
                "FAIL: file missing, expected it in the media checkout: "
                + path)
    insert_member(
        subtitle, "externalUri",
        "\n    public android.net.Uri externalUri;\n")
    insert_member(
        subtitle, "embeddedMimeType",
        "\n    public String embeddedMimeType;\n")
    insert_member(
        subtitle, "matroskaTrackNumber",
        "\n    public int matroskaTrackNumber;\n")
    insert_member(
        pcm_source, "boolean capture(",
        "\n    public boolean capture(Object token) { return false; }\n")
    insert_member(
        pcm_source, "void drain(",
        "\n    public void drain(Runnable onDone) {}\n")
    insert_member(
        mpv, "getPendingAudioPassthroughChange()",
        "\n    public AudioPassthroughChange getPendingAudioPassthroughChange()"
        " { return null; }\n")
    insert_member(
        mpv, "isExternalAudioTrack(",
        "\n    public boolean isExternalAudioTrack(androidx.media3.common."
        "TrackSelectionOverride track) { return false; }\n")
    insert_member(
        mpv,
        "setStartupScripts(java.util.List<java.io.File> scripts, "
        "java.util.function.BiConsumer<java.io.File, Boolean>",
        "\n    public void setStartupScripts(java.util.List<java.io.File> "
        "scripts, java.util.function.BiConsumer<java.io.File, Boolean> "
        "onResult) {}\n")
    insert_into_nested(
        transfer, "PlaybackSettings",
        "fromPlayer(Player player, androidx.media3.common.text.SubtitleOffsets offsets)",
        "\n        public static PlaybackSettings fromPlayer(Player player,"
        " androidx.media3.common.text.SubtitleOffsets offsets) { return null; }\n")
    insert_into_nested(
        transfer, "PlaybackSettings",
        "applyTo(Player player, java.util.function.Consumer<androidx.media3.common.text.SubtitleOffsets>",
        "\n        public void applyTo(Player player, java.util.function."
        "Consumer<androidx.media3.common.text.SubtitleOffsets> subtitleOffsetsSetter) {}\n")
    insert_member(
        timeshift, "TimeshiftTimeline(androidx.media3.common.util.Clock",
        "\n    public TimeshiftTimeline(androidx.media3.common.util.Clock "
        "clock) {}\n")
    insert_member(
        timeshift, "void start(androidx.media3.common.MediaItem",
        "\n    public void start(androidx.media3.common.MediaItem item) {}\n")
    insert_member(
        timeshift, "void clear()",
        "\n    public void clear() {}\n")
    insert_member(
        timeshift, "boolean isReplaying()",
        "\n    public boolean isReplaying() { return false; }\n")
    insert_member(
        timeshift, "void onSourceRestart()",
        "\n    public void onSourceRestart() {}\n")
    insert_member(
        timeshift, "void updateWindow(long",
        "\n    public void updateWindow(long startMs, long endMs) {}\n")
    insert_member(
        timeshift, "long getDurationMs()",
        "\n    public long getDurationMs() { return 0; }\n")
    insert_member(
        timeshift, "long getPositionMs(androidx.media3.common.Player",
        "\n    public long getPositionMs(androidx.media3.common.Player "
        "player) { return 0; }\n")
    insert_member(
        timeshift, "projectState(androidx.media3.common.Player",
        "\n    public androidx.media3.common.SimpleBasePlayer.State "
        "projectState(androidx.media3.common.Player player, "
        "androidx.media3.common.SimpleBasePlayer.State state) "
        "{ return state; }\n")
    insert_member(
        timeshift, "long getSeekTimeMs(long",
        "\n    public long getSeekTimeMs(long positionMs) { return 0; }\n")
    insert_member(
        timeshift, "void onSourceResolved(long",
        "\n    public void onSourceResolved(long timeMs) {}\n")
    insert_member(
        hls, "enum Update",
        "\n    public enum Update {\n        INVALIDATED, UNAVAILABLE\n    }\n")
    insert_member(
        hls, "HlsPlaybackTimeline(androidx.media3.common.Player",
        "\n    public HlsPlaybackTimeline(androidx.media3.common.Player "
        "player, androidx.media3.common.MediaItem item) {}\n")
    insert_member(
        hls, "canRead(androidx.media3.common.Player",
        "\n    public static boolean canRead(androidx.media3.common.Player "
        "player, androidx.media3.common.MediaItem item) { return false; }\n")
    insert_member(
        hls, "Update update(androidx.media3.common.Timeline",
        "\n    public Update update(androidx.media3.common.Timeline "
        "timeline, long horizonUs) { return Update.INVALIDATED; }\n")
    insert_member(
        hls,
        "createMediaSourceFactory(androidx.media3.datasource.DataSource.Factory",
        "\n    public androidx.media3.exoplayer.source.MediaSource.Factory "
        "createMediaSourceFactory(androidx.media3.datasource.DataSource.Factory "
        "dataSourceFactory, java.util.function.Supplier<androidx.media3."
        "exoplayer.source.MediaSource.Factory> factorySupplier) { return null; }\n")
    insert_member(
        clip, "AudioClipReader(android.content.Context",
        "\n    public AudioClipReader(android.content.Context context, "
        "androidx.media3.exoplayer.source.MediaSource.Factory mediaSourceFactory, "
        "int sampleRate, int bitrate, androidx.media3.common."
        "TrackSelectionOverride audioTrack) {}\n")
    insert_member(
        clip, "supports(androidx.media3.common.MediaItem",
        "\n    public static boolean supports(androidx.media3.common.MediaItem "
        "item) { return false; }\n")
    insert_member(
        clip, "readPcm(androidx.media3.common.MediaItem",
        "\n    public void readPcm(androidx.media3.common.MediaItem item, "
        "long startMs, long endMs, androidx.media3.exoplayer.audio."
        "TeeAudioProcessor.AudioBufferSink sink, Runnable onDone, "
        "java.util.function.Consumer<Exception> onError) {}\n")
    insert_member(
        clip, "export(androidx.media3.common.MediaItem",
        "\n    public void export(androidx.media3.common.MediaItem item, "
        "long startMs, long endMs, java.util.function.Consumer<java.io.File> "
        "onAudio, java.util.function.Consumer<Exception> onError) {}\n")
    insert_member(
        clip, "void close()",
        "\n    public void close() {}\n")
    insert_member(
        matroska, "readAss(android.net.Uri",
        "\n    public static byte[] readAss(android.net.Uri uri, "
        "int trackNumber) { return null; }\n")
    insert_member(
        matroska, "readText(android.net.Uri",
        "\n    public static androidx.media3.common.text.SubtitleContent "
        "readText(android.net.Uri uri, int trackNumber, String mimeType) "
        "{ return null; }\n")
    insert_member(
        player_view, "addSubtitleView(SubtitleView",
        "\n    public void addSubtitleView(SubtitleView subtitleView) {}\n")
    insert_member(
        player_view, "removeSubtitleView(SubtitleView",
        "\n    public void removeSubtitleView(SubtitleView subtitleView) {}\n")
    checks = [
        (subtitle, "externalUri"),
        (subtitle, "embeddedMimeType"),
        (subtitle, "matroskaTrackNumber"),
        (pcm_source, "boolean capture("),
        (pcm_source, "void drain("),
        (mpv, "getPendingAudioPassthroughChange()"),
        (mpv, "isExternalAudioTrack("),
        (mpv, "setStartupScripts(java.util.List<java.io.File> scripts, "
              "java.util.function.BiConsumer<java.io.File, Boolean>"),
        (transfer, "fromPlayer(Player player, androidx.media3.common.text.SubtitleOffsets offsets)"),
        (transfer, "applyTo(Player player, "
                   "java.util.function.Consumer<androidx.media3.common.text.SubtitleOffsets>"),
        (timeshift, "TimeshiftTimeline(androidx.media3.common.util.Clock"),
        (timeshift, "void start(androidx.media3.common.MediaItem"),
        (timeshift, "void clear()"),
        (timeshift, "boolean isReplaying()"),
        (timeshift, "void onSourceRestart()"),
        (timeshift, "void updateWindow(long"),
        (timeshift, "long getDurationMs()"),
        (timeshift, "long getPositionMs(androidx.media3.common.Player"),
        (timeshift, "projectState(androidx.media3.common.Player"),
        (timeshift, "long getSeekTimeMs(long"),
        (timeshift, "void onSourceResolved(long"),
        (hls, "enum Update"),
        (hls, "HlsPlaybackTimeline(androidx.media3.common.Player"),
        (hls, "canRead(androidx.media3.common.Player"),
        (hls, "Update update(androidx.media3.common.Timeline"),
        (hls, "createMediaSourceFactory(androidx.media3.datasource."
              "DataSource.Factory"),
        (clip, "AudioClipReader(android.content.Context"),
        (clip, "supports(androidx.media3.common.MediaItem"),
        (clip, "readPcm(androidx.media3.common.MediaItem"),
        (clip, "export(androidx.media3.common.MediaItem"),
        (clip, "void close()"),
        (matroska, "readAss(android.net.Uri"),
        (matroska, "readText(android.net.Uri"),
        (player_view, "addSubtitleView(SubtitleView"),
        (player_view, "removeSubtitleView(SubtitleView"),
    ]
    for path, marker in checks:
        if marker not in _read(path):
            raise SystemExit(f"FAIL: {marker} missing from {path}")
    print("OK round-5 5.9.3 media stubs added")


if __name__ == "__main__":
    main()
