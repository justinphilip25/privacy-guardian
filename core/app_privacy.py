"""App privacy scanner - permissions, startup apps, data collection."""
import os
import subprocess
import winreg
from db.database import log_action

CAPABILITY_STORE = r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore"
CAPABILITIES = {
    "webcam": "Camera",
    "microphone": "Microphone",
    "location": "Location",
    "documentsLibrary": "Documents",
    "picturesLibrary": "Pictures",
    "videosLibrary": "Videos",
    "broadFileSystemAccess": "File System",
}


def _read_reg(path, name="Value"):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as k:
            val, _ = winreg.QueryValueEx(k, name)
            return val
    except Exception:
        return None


def scan_permissions():
    """Return list of apps with granted capabilities."""
    results = []
    for cap_key, cap_name in CAPABILITIES.items():
        base = f"{CAPABILITY_STORE}\\{cap_key}"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, base) as k:
                i = 0
                while True:
                    try:
                        sub = winreg.EnumKey(k, i)
                        i += 1
                        # check Value
                        val = _read_reg(f"{base}\\{sub}", "Value")
                        if val == "Allow":
                            results.append({"app": sub, "capability": cap_name, "status": "Allowed"})
                    except OSError:
                        break
        except FileNotFoundError:
            continue
    return results


def revoke_permission(cap_key, app_name):
    """Set capability to Deny."""
    path = f"{CAPABILITY_STORE}\\{cap_key}\\{app_name}"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "Value", 0, winreg.REG_SZ, "Deny")
        log_action("permission_revoked", f"{app_name} -> {cap_key}")
        return True
    except Exception as e:
        log_action("permission_revoke_failed", str(e))
        return False


def scan_startup_apps():
    """List apps that run at startup (registry Run keys + startup folder)."""
    results = []
    run_keys = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    ]
    for hive, path in run_keys:
        try:
            with winreg.OpenKey(hive, path) as k:
                i = 0
                while True:
                    try:
                        name, val, _ = winreg.EnumValue(k, i)
                        i += 1
                        results.append({"name": name, "path": val, "source": "Registry Run"})
                    except OSError:
                        break
        except FileNotFoundError:
            continue
    # Startup folder
    startup = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
    if os.path.exists(startup):
        for f in os.listdir(startup):
            results.append({"name": f, "path": os.path.join(startup, f), "source": "Startup Folder"})
    return results


def disable_startup(name, source):
    """Remove a startup entry."""
    if source == "Registry Run":
        for hive, path in [(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
                           (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run")]:
            try:
                with winreg.OpenKey(hive, path, 0, winreg.KEY_SET_VALUE) as k:
                    winreg.DeleteValue(k, name)
                log_action("startup_disabled", name)
                return True
            except FileNotFoundError:
                continue
    elif source == "Startup Folder":
        p = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup", name)
        try:
            os.remove(p)
            log_action("startup_disabled", name)
            return True
        except Exception:
            return False
    return False
