"""Drive Mizan on the emulator and capture a screenshot of every screen."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui

PKG = "com.mizan.music"
ACT = "com.dn0ne.player.MainActivity"
SCREEN_W = 1080


def adb(*args):
    return ui.sh(["adb"] + list(args))


def start_app(wait=8):
    adb("shell", "am", "force-stop", PKG)
    time.sleep(1)
    adb("shell", "am", "start", "-n", "%s/%s" % (PKG, ACT))
    time.sleep(wait)
    ui.clear_dialogs()


TITLES = ("505", "Cicada", "Sober", "I'm Yours", "Wall of Lies", "Need You Now",
          "R U Mine", "River")


def wait_library(timeout=45):
    end = time.time() + timeout
    while time.time() < end:
        root = ui.dump()
        for t in TITLES:
            if ui.find(text=t, root=root) is not None:
                return True
        ui.clear_dialogs(rounds=1)
        time.sleep(2)
    print("MISS library")
    return False


def media_count():
    out = adb("shell", "content", "query", "--uri",
              "content://media/external/media", "--projection", "_id:_display_name")
    out2 = adb("shell", "content", "query", "--uri",
               "content://media/external/audio/media", "--projection", "_id:_display_name")
    return max(out.count("Row:"), out2.count("Row:"))


def ensure_media():
    ui.log("media rows: %d" % media_count())
    expected = len([f for f in adb("shell", "ls", "/sdcard/Music").split() if f.lower().endswith(".mp3")])
    ui.log("files on device: %d" % expected)
    if media_count() >= expected > 0:
        return True
    for method in (
        ["shell", "content", "call", "--uri", "content://media", "--method", "scan_volume", "--arg", "external_primary"],
        ["shell", "content", "call", "--uri", "content://media", "--method", "scan_volume", "--arg", "external"],
    ):
        adb(*method)
        time.sleep(3)
        if media_count() > 0:
            return True
    files = [f for f in adb("shell", "ls", "/sdcard/Music").split() if f.lower().endswith(".mp3")]
    for f in files:
        adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Music/%s" % f)
    time.sleep(5)
    if media_count() > 0:
        return True
    for f in files:
        adb("shell", "content", "call", "--uri", "content://media/external/file",
            "--method", "scan_file", "--arg", "/sdcard/Music/%s" % f)
    time.sleep(5)
    ui.log("media rows after scan attempts: %d" % media_count())
    return media_count() > 0


def grant_permissions():
    for perm in ("android.permission.READ_MEDIA_AUDIO",
                 "android.permission.POST_NOTIFICATIONS",
                 "android.permission.READ_EXTERNAL_STORAGE",
                 "android.permission.WRITE_EXTERNAL_STORAGE"):
        adb("shell", "pm", "grant", PKG, perm)


def tab_visible(label, root=None):
    node = ui.find(text=label, exact=True, root=root)
    if node is None:
        return None
    b = ui.bounds(node)
    if b and b[0] >= 0 and b[2] <= SCREEN_W and b[3] <= 900:
        return node
    return None


def tap_tab(label, attempts=4):
    """Tap a library tab; the collapsible top bar hides the row after a switch."""
    for attempt in range(attempts):
        node = tab_visible(label)
        if node is not None:
            ui.tap(node)
            time.sleep(1.8)
            return True
        if attempt == 0:
            adb("shell", "input", "swipe", "540", "1600", "540", "1100", "200")
        elif attempt == 1:
            adb("shell", "input", "swipe", "540", "700", "540", "1900", "200")
        else:
            adb("shell", "input", "swipe", "540", "1600", "540", "700", "200")
        time.sleep(1.0)
    print("MISS tab %r" % label)
    return False


def tap_bottom(label, wait=6):
    """Tap an item of the glass bottom bar (bottom ~300px of the screen)."""
    end = time.time() + wait
    while time.time() < end:
        node = ui.find(text=label, exact=True, min_y=2050)
        if node is not None:
            ui.tap(node)
            time.sleep(1.6)
            return True
        time.sleep(0.7)
    print("MISS bottom %r" % label)
    return False


def setup_flow(sub):
    start_app(wait=10)
    ui.clear_dialogs()
    ui.wait_text("Get started", 25)
    ui.shot("01-setup-welcome", sub)
    ui.tap_text("Get started", wait=8)
    time.sleep(3)
    ui.shot("02-setup-permission", sub)
    ui.clear_dialogs()
    if not ui.tap_text("Next", wait=5):
        ui.tap_text("Grant permission", wait=3)
        time.sleep(2)
        ui.tap_text("Next", wait=5)
    time.sleep(3.5)
    ui.shot("03-setup-scan", sub)
    if not ui.tap_text("Next", wait=5):
        ui.tap_text("Finish", wait=3)
    time.sleep(6)
    ui.clear_dialogs()
    wait_library(60)


def set_default_tab(label):
    start_app()
    if not ui.tap_desc("Settings", wait=8):
        return False
    time.sleep(2.2)
    if not ui.tap_text("Tabs", wait=6):
        return False
    time.sleep(2.2)
    ui.scroll_to(label, tries=3)
    if not ui.tap_text(label, exact=True, wait=4):
        return False
    time.sleep(1.2)
    ui.tap_desc("Back", wait=5)
    time.sleep(1.5)
    ui.back()
    time.sleep(2)
    return True


def default_tab_shot(sub, name, label):
    if not set_default_tab(label):
        print("MISS default tab %r" % label)
        return False
    start_app()
    time.sleep(2)
    ui.shot(name, sub)
    if ui.find(text=label, exact=True) is None:
        print("WARN %s may not show %s" % (name, label))
    return True


def tab_shot(sub, name, label):
    start_app()
    wait_library()
    if tap_tab(label):
        time.sleep(2.4)
        ui.shot(name, sub)
        return True
    return False


def settings(sub, restart=True):
    if restart:
        start_app()
        wait_library()
    if not ui.tap_desc("Settings", wait=8):
        return
    time.sleep(2.5)
    ui.shot("11-settings", sub)
    ui.tap_text("Theme", wait=6)
    time.sleep(2.5)
    ui.scroll_to("Glass look", tries=4)
    time.sleep(1)
    ui.shot("12-settings-glass-look", sub)
    ui.tap_desc("Back", wait=5)
    time.sleep(1.8)
    ui.tap_text("Playback", wait=6)
    time.sleep(2.5)
    ui.scroll_to("Skip silence", tries=4)
    time.sleep(1)
    ui.shot("13-settings-playback", sub)
    ui.tap_desc("Back", wait=5)
    time.sleep(1.8)
    ui.tap_text("Tabs", wait=5)
    time.sleep(2.4)
    ui.shot("14-settings-tabs", sub)


def close_search():
    for _ in range(4):
        if ui.find(desc="Close track search") is None:
            return True
        ui.back()
        time.sleep(1.2)
    return ui.find(desc="Close track search") is None


def search_sheet(sub, restart=True):
    if restart:
        start_app()
        wait_library()
    if not ui.tap_desc("Search library", wait=6) and not tap_bottom("Search", wait=4):
        return
    time.sleep(2.5)
    ui.tap_text("Search tracks", wait=4)
    adb("shell", "input", "text", "ar")
    time.sleep(3)
    ui.shot("10-search", sub)
    close_search()
    time.sleep(1)


def on_player_screen():
    return (ui.find(desc="Show lyrics") is not None
            or ui.find(desc="Set sleep timer") is not None)


def player(sub, restart=True):
    if restart:
        start_app()
        wait_library()
    if not ui.tap_text("505", wait=8, min_y=700, max_y=2050):
        ui.tap_text("Cicada", wait=5, min_y=700, max_y=2050)
    time.sleep(5)
    if on_player_screen():
        # Tapping the row opened the full player; go back so the mini player shows.
        ui.back()
        time.sleep(2.5)
    ui.shot("15-player-mini", sub)
    if not ui.tap_text("505", wait=5, min_y=1750):
        ui.tap_text("Cicada", wait=4, min_y=1750)
    time.sleep(4)
    ui.shot("16-player", sub)
    if ui.tap_desc("Show lyrics", wait=6):
        time.sleep(4)
        ui.shot("17-lyrics", sub)
        if not ui.tap_desc("Close lyrics sheet", wait=4):
            ui.back()
        time.sleep(2)
    if ui.tap_desc("Show queue", wait=6):
        time.sleep(2.5)
        ui.shot("18-queue", sub)
        if not ui.tap_desc("Back", wait=4):
            ui.back()
        time.sleep(2)
    if ui.tap_desc("Set sleep timer", wait=6):
        time.sleep(2.5)
        ui.shot("19-sleep-timer", sub)
        ui.back()
        time.sleep(1.5)
    ui.back()
    time.sleep(2)


def track_info(sub, restart=True):
    if restart:
        start_app()
        wait_library()
    if not ui.tap_desc("Track menu button", wait=8, pick="first"):
        return
    time.sleep(2.5)
    ui.shot("20-track-menu", sub)
    if ui.tap_desc("Track info", wait=5):
        time.sleep(3.5)
        ui.shot("21-track-info", sub)
        if ui.tap_text("Edit manually", wait=5):
            time.sleep(3)
            ui.shot("22-track-edit", sub)
            ui.back()
            time.sleep(1.5)
        if not ui.tap_desc("Close track info", wait=5):
            ui.back()
        time.sleep(1.5)


WIDGET_TEXTS = ("Nothing playing", "505", "Cicada", "Sober", "I'm Yours")


def widget(sub):
    ui.home()
    time.sleep(2.5)
    ui.shot("23-home", sub)
    # The launcher needs a long-press drag of the widget preview onto the home
    # grid; the preview sits just under the app's row in the picker, so try a
    # few start points.
    for attempt, start_y in enumerate((1900, 1800, 2000), start=1):
        adb("shell", "input", "swipe", "540", "1250", "540", "1250", "900")
        time.sleep(3)
        if not ui.tap_text("Widgets", wait=4):
            return
        time.sleep(3.5)
        for _ in range(8):
            if ui.find(text="Mizan") is not None:
                break
            ui.swipe(1700, 800)
        if not ui.tap_text("Mizan", wait=4):
            return
        time.sleep(4)
        ui.shot("24-widget-preview", sub)
        # The preview thumbnail sits at the bottom edge; scroll the picker so it
        # is fully on screen before grabbing it.
        adb("shell", "input", "swipe", "540", "1600", "540", "1150", "300")
        time.sleep(2)
        adb("shell", "input", "draganddrop", "540", str(start_y), "540", "700", "1500")
        time.sleep(4)
        adb("shell", "input", "tap", "540", "300")
        time.sleep(2.5)
        ui.clear_dialogs()
        ui.home()
        time.sleep(4)
        ui.shot("24-widget-try%d" % attempt, sub)
        if any(ui.find(text=t) is not None for t in WIDGET_TEXTS):
            ui.shot("24-widget", sub)
            ui.log("widget placed on attempt %d" % attempt)
            return
    ui.log("widget not placed")


DARK_TABS = [("06-library-albums", "Albums"), ("07-library-artists", "Artists"),
             ("05-library-playlists", "Playlists"), ("08-library-genres", "Genres"),
             ("09-library-folders", "Folders")]
LIGHT_TABS = [("06-library-albums", "Albums"), ("07-library-artists", "Artists"),
              ("05-library-playlists", "Playlists")]


def capture_all(sub):
    setup_flow(sub)
    wait_library(60)
    ui.shot("04-library-tracks", sub)
    if tap_bottom("Albums"):
        time.sleep(2.5)
        ui.shot("06-library-albums", sub)
        tap_bottom("Tracks")
        time.sleep(2)
    settings(sub, restart=True)
    search_sheet(sub, restart=True)
    player(sub, restart=True)
    track_info(sub, restart=True)
    widget(sub)
    for name, label in (("07-library-artists", "Artists"),
                        ("05-library-playlists", "Playlists"),
                        ("08-library-genres", "Genres"),
                        ("09-library-folders", "Folders")):
        default_tab_shot(sub, name, label)
    set_default_tab("Tracks")


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs("shots", exist_ok=True)
    ensure_media()
    grant_permissions()
    capture_all(sub)
    ui.log("pass %s done" % (sub or "main"))


if __name__ == "__main__":
    main()
