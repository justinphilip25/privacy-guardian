"""Browser privacy - clear cache, cookies, history."""
import os
import shutil
import glob
from db.database import log_action

BROWSERS = {
    "Chrome": os.path.join(os.environ["LOCALAPPDATA"], "Google", "Chrome", "User Data"),
    "Edge": os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "Edge", "User Data"),
    "Firefox": os.path.join(os.environ["APPDATA"], "Mozilla", "Firefox", "Profiles"),
    "Brave": os.path.join(os.environ["LOCALAPPDATA"], "BraveSoftware", "Brave-Browser", "User Data"),
}

CLEAR_TARGETS = ["Cache", "Code Cache", "GPUCache", "Cookies", "History", "Web Data", "Top Sites"]


def detect_browsers():
    return [name for name, path in BROWSERS.items() if os.path.exists(path)]


def _profile_dirs(base):
    if "Firefox" in base:
        if os.path.exists(base):
            return [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
        return []
    # Chromium-based
    default = os.path.join(base, "Default")
    if os.path.exists(default):
        return [default]
    return []


def clear_browser_data(browser, targets=None):
    targets = targets or CLEAR_TARGETS
    base = BROWSERS.get(browser)
    if not base or not os.path.exists(base):
        return False, "Browser not found"
    cleared = 0
    for prof in _profile_dirs(base):
        for t in targets:
            # files
            for p in [os.path.join(prof, t), os.path.join(prof, t + "-journal")]:
                if os.path.exists(p):
                    try:
                        if os.path.isdir(p):
                            shutil.rmtree(p, ignore_errors=True)
                        else:
                            os.remove(p)
                        cleared += 1
                    except Exception:
                        pass
            # glob for cache subdirs
            for g in glob.glob(os.path.join(prof, t, "*")):
                try:
                    if os.path.isdir(g):
                        shutil.rmtree(g, ignore_errors=True)
                    else:
                        os.remove(g)
                except Exception:
                    pass
    log_action("browser_cleared", f"{browser}: {', '.join(targets)}")
    return True, f"Cleared {cleared} items"


def clear_all_browsers():
    results = {}
    for b in detect_browsers():
        ok, msg = clear_browser_data(b)
        results[b] = (ok, msg)
    return results
