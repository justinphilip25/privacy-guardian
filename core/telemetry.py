"""Windows telemetry & data collection controls."""
import subprocess
from db.database import log_action


TELEMETRY_SETTINGS = [
    ("Disable Telemetry (DiagTrack)", 'sc stop "DiagTrack" 2>$null; sc config "DiagTrack" start= disabled'),
    ("Disable Connected User Experiences", 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" /v AllowTelemetry /t REG_DWORD /d 0 /f'),
    ("Disable Advertising ID", 'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo" /v Enabled /t REG_DWORD /d 0 /f'),
    ("Disable Activity History", 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\System" /v EnableActivityFeed /t REG_DWORD /d 0 /f'),
    ("Disable Clipboard Sync", 'reg add "HKCU\\Software\\Microsoft\\Clipboard" /v EnableClipboardHistory /t REG_DWORD /d 0 /f'),
    ("Disable Location Tracking", 'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\location" /v Value /t REG_SZ /d Deny /f'),
    ("Disable Cortana", 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Windows Search" /v AllowCortana /t REG_DWORD /d 0 /f'),
    ("Disable Feedback Notifications", 'reg add "HKCU\\Software\\Microsoft\\Siuf\\Rules" /v NumberOfSIUFInPeriod /t REG_DWORD /d 0 /f'),
]


def apply_hardening(setting_index):
    name, cmd = TELEMETRY_SETTINGS[setting_index]
    try:
        subprocess.run(["powershell", "-Command", cmd], check=True, capture_output=True, timeout=30)
        log_action("telemetry_hardened", name)
        return True
    except Exception as e:
        log_action("telemetry_failed", f"{name}: {e}")
        return False


def apply_all():
    results = []
    for i, (name, _) in enumerate(TELEMETRY_SETTINGS):
        ok = apply_hardening(i)
        results.append((name, ok))
    return results


def get_status():
    """Check current telemetry-related registry values."""
    import winreg
    status = {}
    checks = {
        "Telemetry Level": (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection", "AllowTelemetry"),
        "Advertising ID": (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo", "Enabled"),
    }
    for name, (hive, path, val) in checks.items():
        try:
            with winreg.OpenKey(hive, path) as k:
                v, _ = winreg.QueryValueEx(k, val)
                status[name] = v
        except Exception:
            status[name] = "Not set"
    return status
