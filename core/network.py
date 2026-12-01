"""Network privacy helpers."""
import socket
import subprocess
import winreg
import json as _json
import urllib.request
from db.database import log_action


def get_public_ip():
    try:
        with urllib.request.urlopen("https://api.ipify.org?format=json", timeout=5) as r:
            data = _json.loads(r.read().decode())
            return data.get("ip", "Unknown")
    except Exception:
        return "Offline / Unknown"


def get_dns_servers():
    """Get current DNS servers via PowerShell."""
    try:
        out = subprocess.check_output(
            ["powershell", "-Command", "Get-DnsClientServerAddress -AddressFamily IPv4 | Select-Object -ExpandProperty ServerAddresses"],
            text=True, stderr=subprocess.DEVNULL
        )
        servers = [s.strip() for s in out.split() if s.strip()]
        return servers if servers else ["Unknown"]
    except Exception:
        return ["Unknown"]


def is_vpn_active():
    """Heuristic: check for common VPN adapters."""
    try:
        out = subprocess.check_output(
            ["powershell", "-Command", "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | Select-Object -ExpandProperty InterfaceDescription"],
            text=True, stderr=subprocess.DEVNULL
        )
        keywords = ["vpn", "tap", "tun", "wireguard", "openvpn", "nord", "express", "proton"]
        return any(k in out.lower() for k in keywords)
    except Exception:
        return False


def get_firewall_status():
    """Check Windows Firewall profiles."""
    try:
        out = subprocess.check_output(
            ["powershell", "-Command", "Get-NetFirewallProfile | Select-Object Name, Enabled | ConvertTo-Json"],
            text=True, stderr=subprocess.DEVNULL
        )
        import json
        data = json.loads(out)
        if isinstance(data, dict):
            data = [data]
        return {d["Name"]: bool(d["Enabled"]) for d in data}
    except Exception:
        return {}


def set_dns(servers):
    """Set DNS for all active adapters (requires admin)."""
    try:
        srv_str = ",".join(servers)
        subprocess.run(
            ["powershell", "-Command", f"Get-NetAdapter | Where-Object {{$_.Status -eq 'Up'}} | Set-DnsClientServerAddress -ServerAddresses {srv_str}"],
            check=True, capture_output=True
        )
        log_action("dns_changed", srv_str)
        return True
    except Exception as e:
        log_action("dns_change_failed", str(e))
        return False


def toggle_firewall(profile, enable):
    try:
        state = "True" if enable else "False"
        subprocess.run(
            ["powershell", "-Command", f"Set-NetFirewallProfile -Profile {profile} -Enabled {state}"],
            check=True, capture_output=True
        )
        log_action("firewall_toggled", f"{profile}={enable}")
        return True
    except Exception as e:
        log_action("firewall_toggle_failed", str(e))
        return False
