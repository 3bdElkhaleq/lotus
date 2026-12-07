"""Drive Mizan on the emulator and capture a screenshot of every screen.

Run inside the android-emulator-runner script: python3 tools/ci/shots.py
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui

PKG = "com.mizan.music"
ACT = "com.dn0ne.player.MainActivity"


def adb(*args):
    return ui.sh(["adb"] + list(args))


def start_app():
    adb("shell", "am", "force-stop", PKG)
    time.sleep(1)
    adb("shell", "am", "start", "-n", "%s/%s" % (PKG, ACT))
    time.sleep(4)


def media_count():
    out = adb("shell", "content", "query", "--uri",
              "content://media/external/audio/media", "--projection", "_id:_display_name")
    return out.count("Row:")


def ensure_media():
    ui.log("media rows: %d" % media_count())
    if media_count() > 0:
        return True
    for method in (
        ["shell", "content", "call", "--uri", "content://media", "--method", "scan_volume", "--arg", "external_primary"],
        ["shell", "content", "call", "--uri", "content://media", "--method", "scan_volume", "--arg", "external"],
    ):
        adb(*method)
        time.sleep(3)
        if media_count() > 0:
            return True
    files = adb("shell", "ls", "/sdcard/Music").split()
    for f in files:
        if f.lower().endswith(".mp3"):
            adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                "-d", "file:///sdcard/Music/%s" % f)
    time.sleep(4)
    if media_count() > 0:
        return True
    for f in files:
        if f.lower().endswith(".mp3"):
            adb("shell", "content", "call", "--uri", "content://media/external/file",
                "--method", "scan_file", "--arg", "/sdcard/Music/%s" % f)
    time.sleep(4)
    ui.log("media rows after scan attempts: %d" % media_count())
    return media_count() > 0


def grant_permissions():
    for perm in (
        "android.permission.READ_MEDIA_AUDIO",
        "android.permission.POST_NOTIFICATIONS",
        "android.permission.READ_EXTERNAL_STORAGE",
        "android.permission.WRITE_EXTERNAL_STORAGE",
    ):
        adb("shell", "pm", "grant", PKG, perm)


def setup_flow(sub):
    """Welcome -> permission -> music scan -> library."""
    start_app()
    ui.wait_text("Get started", 20)
    ui.shot("01-setup-welcome", sub)
    ui.tap_text("Get started")
    time.sleep(2.5)
    ui.shot("02-setup-permission", sub)
    if not ui.tap_text("Next", wait=4):
        ui.tap_text("Grant permission", wait=2)
        time.sleep(2)
        ui.tap_text("Next", wait=4)
    time.sleep(3)
    ui.shot("03-setup-scan", sub)
    if not ui.tap_text("Next", wait=4):
        ui.tap_text("Finish", wait=2)
    time.sleep(4)


def tabs(sub):
    for name, label in (("04-library-tracks", "Tracks"), ("05-library-albums", "Albums"),
                        ("06-library-artists", "Artists"), ("07-library-playlists", "Playlists"),
                        ("08-library-genres", "Genres")):
        if ui.tap_text(label, wait=5):
            time.sleep(2.2)
            ui.shot(name, sub)
    ui.tap_text("Tracks", wait=5)
    time.sleep(2)


def search_sheet(sub):
    ui.tap_desc("Search library", wait=6)
    time.sleep(2.5)
    ui.tap_text("505", wait=4)
    time.sleep(2.5)
    ui.shot("09-search", sub)
    ui.back()
    time.sleep(1.5)


def settings(sub):
    ui.tap_desc("Settings", wait=6)
    time.sleep(2.5)
    ui.shot("10-settings", sub)
    ui.tap_text("Theme", wait=6)
    time.sleep(2.5)
    ui.scroll_to("Glass look", tries=4)
    time.sleep(1)
    ui.shot("11-settings-theme-glass", sub)
    ui.back()
    time.sleep(1.5)
    ui.tap_text("Playback", wait=6)
    time.sleep(2.5)
    ui.scroll_to("Skip silence", tries=4)
    time.sleep(1)
    ui.shot("12-settings-playback", sub)
    ui.back()
    time.sleep(1.5)
    ui.tap_text("Tabs", wait=5)
    time.sleep(2.2)
    ui.shot("13-settings-tabs", sub)
    ui.back()
    time.sleep(1.5)
    ui.back()
    time.sleep(1.5)


def player(sub):
    # open the first track, then expand the player sheet
    if not ui.tap_text("505", wait=6):
        ui.tap_text("Cicada", wait=4)
    time.sleep(4)
    h = ui.dump()
    ui.shot("14-player-mini", sub)
    # collapsed sheet sits at the bottom; tap the title row to expand
    adb("shell", "input", "tap", "300", "2180")
    time.sleep(3)
    ui.shot("15-player", sub)
    ui.tap_desc("Show lyrics", wait=6)
    time.sleep(3)
    ui.shot("16-lyrics", sub)
    ui.tap_desc("Close", wait=3)
    time.sleep(1.5)
    ui.tap_desc("Show queue", wait=6)
    time.sleep(2.5)
    ui.shot("17-queue", sub)
    ui.tap_desc("Close", wait=3)
    time.sleep(1.5)
    ui.tap_desc("Set sleep timer", wait=6)
    time.sleep(2.5)
    ui.shot("18-sleep-timer", sub)
    ui.back()
    time.sleep(1.5)


def track_info(sub):
    ui.back()
    time.sleep(1.5)
    ui.tap_text("Tracks", wait=5)
    time.sleep(2)
    ui.tap_desc("Track menu", wait=6)
    time.sleep(2.5)
    ui.shot("19-track-menu", sub)
    ui.tap_text("Track info", wait=5)
    time.sleep(3)
    ui.shot("20-track-info", sub)
    if ui.tap_text("Edit manually", wait=4):
        time.sleep(2.5)
        ui.shot("21-track-edit", sub)


def widget(sub):
    ui.home()
    time.sleep(2)
    adb("shell", "input", "swipe", "540", "1800", "540", "900", "500")
    time.sleep(2.5)
    if ui.tap_text("Widgets", wait=4):
        time.sleep(3)
        for _ in range(6):
            if ui.find(text="Mizan") is not None:
                break
            adb("shell", "input", "swipe", "540", "1700", "540", "800", "300")
            time.sleep(1.2)
        if ui.tap_text("Mizan", wait=4):
            time.sleep(3)
            ui.shot("22-widget", sub)


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs("shots", exist_ok=True)
    ensure_media()
    grant_permissions()
    if sub == "light":
        start_app()
        time.sleep(2)
        tabs(sub)
        settings(sub)
        player(sub)
    else:
        setup_flow(sub)
        tabs(sub)
        search_sheet(sub)
        settings(sub)
        player(sub)
        track_info(sub)
        widget(sub)
    ui.log("done")


if __name__ == "__main__":
    main()
