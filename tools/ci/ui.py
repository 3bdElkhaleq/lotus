"""Tiny adb + uiautomator helper for driving the app in CI."""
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


def find(text=None, desc=None, exact=False, root=None, smallest=True):
    root = root if root is not None else dump()
    best = None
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
        if not hit:
            continue
        b = bounds(n)
        if not b:
            continue
        area = (b[2] - b[0]) * (b[3] - b[1])
        if best is None or (smallest and area < best[0]) or (not smallest and area > best[0]):
            best = (area, n)
    return best[1] if best else None


def tap(node_or_xy):
    if node_or_xy is None:
        return False
    xy = node_or_xy if isinstance(node_or_xy, tuple) else center(node_or_xy)
    if not xy:
        return False
    sh(ADB + ["shell", "input", "tap", str(xy[0]), str(xy[1])])
    time.sleep(1.2)
    return True


def tap_text(text, exact=False, wait=6.0, smallest=True):
    end = time.time() + wait
    while time.time() < end:
        n = find(text=text, exact=exact, smallest=smallest)
        if n is not None:
            return tap(n)
        time.sleep(0.8)
    print("MISS text=%r" % text)
    return False


def tap_desc(desc, exact=False, wait=6.0, smallest=True):
    end = time.time() + wait
    while time.time() < end:
        n = find(desc=desc, exact=exact, smallest=smallest)
        if n is not None:
            return tap(n)
        time.sleep(0.8)
    print("MISS desc=%r" % desc)
    return False


def wait_text(text, timeout=12.0):
    end = time.time() + timeout
    while time.time() < end:
        if find(text=text) is not None:
            return True
        time.sleep(0.8)
    return False


def back():
    sh(ADB + ["shell", "input", "keyevent", "4"])
    time.sleep(1.2)


def home():
    sh(ADB + ["shell", "input", "keyevent", "3"])
    time.sleep(1.5)


def swipe_up(times=1, y1=1500, y2=700):
    for _ in range(times):
        sh(ADB + ["shell", "input", "swipe", "540", str(y1), "540", str(y2), "300"])
        time.sleep(0.8)


def scroll_to(text, tries=5, y1=1600, y2=700):
    for _ in range(tries):
        if find(text=text) is not None:
            return True
        sh(ADB + ["shell", "input", "swipe", "540", str(y1), "540", str(y2), "300"])
        time.sleep(0.9)
    return find(text=text) is not None


def shot(name, sub=""):
    import os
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
    return path


def log(msg):
    print("== %s" % msg)
    sys.stdout.flush()
