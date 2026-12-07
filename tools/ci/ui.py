"""Tiny adb + uiautomator helper for driving the app in CI."""
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ADB = ["adb"]
SHOT_DIR = "shots"


def sh(cmd, check=False, binary=False):
    r = subprocess.run(cmd, capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError("%s -> %s" % (cmd, r.stderr.decode("utf-8", "replace")[:400]))
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def dump():
    for _ in range(4):
        sh(ADB + ["shell", "uiautomator", "dump", "/sdcard/ui.xml"])
        out = sh(ADB + ["shell", "cat", "/sdcard/ui.xml"])
        if out.strip().startswith("<?xml"):
            try:
                return ET.fromstring(out)
            except ET.ParseError:
                pass
        time.sleep(1.0)
    return ET.fromstring("<hierarchy/>")


def bounds(node):
    m = re.findall(r"-?\d+", node.get("bounds") or "")
    if len(m) != 4:
        return None
    x1, y1, x2, y2 = (int(v) for v in m)
    return x1, y1, x2, y2


def center(node):
    b = bounds(node)
    if not b:
        return None
    return ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)


def matches(root, text=None, desc=None, exact=False):
    out = []
    for n in root.iter("node"):
        t = (n.get("text") or "").lower()
        d = (n.get("content-desc") or "").lower()
        hit = False
        if text is not None:
            want = text.lower()
            hit = (t == want) if exact else (want in t)
        if desc is not None and not hit:
            want = desc.lower()
            hit = (d == want) if exact else (want in d)
        if hit and bounds(n):
            out.append(n)
    return out


def find(text=None, desc=None, exact=False, root=None, pick="smallest", min_y=None, max_y=None):
    root = root if root is not None else dump()
    cands = matches(root, text=text, desc=desc, exact=exact)
    if min_y is not None:
        cands = [n for n in cands if bounds(n)[1] >= min_y]
    if max_y is not None:
        cands = [n for n in cands if bounds(n)[3] <= max_y]
    if not cands:
        return None
    if pick == "first":
        return sorted(cands, key=lambda n: bounds(n)[1])[0]
    if pick == "last":
        return sorted(cands, key=lambda n: bounds(n)[3])[-1]
    return sorted(cands, key=lambda n: (bounds(n)[2] - bounds(n)[0]) * (bounds(n)[3] - bounds(n)[1]))[0]


def tap(node_or_xy):
    if node_or_xy is None:
        return False
    xy = node_or_xy if isinstance(node_or_xy, tuple) else center(node_or_xy)
    if not xy:
        return False
    sh(ADB + ["shell", "input", "tap", str(xy[0]), str(xy[1])])
    time.sleep(1.3)
    return True


def _retry(fn, wait, label):
    end = time.time() + wait
    while time.time() < end:
        node = fn()
        if node is not None:
            return tap(node)
        time.sleep(0.8)
    print("MISS %s" % label)
    return False


def tap_text(text, exact=False, wait=6.0, pick="smallest", min_y=None, max_y=None):
    return _retry(lambda: find(text=text, exact=exact, pick=pick, min_y=min_y, max_y=max_y), wait, "text=%r" % text)


def tap_desc(desc, exact=False, wait=6.0, pick="smallest"):
    return _retry(lambda: find(desc=desc, exact=exact, pick=pick), wait, "desc=%r" % desc)


def dialog_present(root=None):
    root = root if root is not None else dump()
    texts = " ".join((n.get("text") or "") for n in root.iter("node")).lower()
    return any(k in texts for k in ("responding", "keeps stopping", "has stopped"))


def clear_dialogs(rounds=5):
    """Dismiss "app isn't responding" and similar system dialogs."""
    for _ in range(rounds):
        root = dump()
        if not dialog_present(root):
            return True
        print("dialog: trying back key")
        sh(ADB + ["shell", "input", "keyevent", "4"])
        time.sleep(1.2)
        root = dump()
        if not dialog_present(root):
            return True
        for label in ("Wait", "Close app", "OK"):
            node = find(text=label, exact=True, root=root)
            if node is not None:
                print("dialog: dismissing with %r" % label)
                tap(node)
                time.sleep(1.8)
                break
        root = dump()
        if not dialog_present(root):
            return True
        print("dialog: restarting the launcher")
        sh(ADB + ["shell", "am", "force-stop", "com.google.android.apps.nexuslauncher"])
        sh(ADB + ["shell", "am", "start", "-a", "android.intent.action.MAIN",
                  "-c", "android.intent.category.HOME"])
        time.sleep(3)
    return not dialog_present()


def wait_text(text, timeout=15.0):
    end = time.time() + timeout
    while time.time() < end:
        if find(text=text) is not None:
            return True
        time.sleep(0.8)
    return False


def back():
    sh(ADB + ["shell", "input", "keyevent", "4"])
    time.sleep(1.3)


def home():
    sh(ADB + ["shell", "input", "keyevent", "3"])
    time.sleep(1.5)


def swipe(y1, y2, ms=300):
    sh(ADB + ["shell", "input", "swipe", "540", str(y1), "540", str(y2), str(ms)])
    time.sleep(0.9)


def scroll_to(text, tries=6, y1=1700, y2=800):
    for _ in range(tries):
        if find(text=text) is not None:
            return True
        swipe(y1, y2)
    return find(text=text) is not None


def shot(name, sub=""):
    d = os.path.join(SHOT_DIR, sub) if sub else SHOT_DIR
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + ".png")
    data = sh(ADB + ["exec-out", "screencap", "-p"], binary=True)
    with open(path, "wb") as f:
        f.write(data)
    sh(ADB + ["shell", "uiautomator", "dump", "/sdcard/ui.xml"])
    xml = sh(ADB + ["shell", "cat", "/sdcard/ui.xml"])
    with open(os.path.join(d, name + ".xml"), "w") as f:
        f.write(xml)
    print("SHOT %s (%d bytes)" % (path, len(data)))
    sys.stdout.flush()
    return path


def log(msg):
    print("== %s" % msg)
    sys.stdout.flush()
