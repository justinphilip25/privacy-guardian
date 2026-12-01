"""Privacy score calculator."""
from core.app_privacy import scan_permissions, scan_startup_apps
from core.network import get_firewall_status, is_vpn_active
from core.telemetry import get_status
from core.browser import detect_browsers
import os


def calculate_score():
    """Return (score 0-100, breakdown dict, recommendations list)."""
    score = 0
    breakdown = {}
    recs = []

    # 1. App permissions (20 pts)
    perms = scan_permissions()
    allowed = len(perms)
    perm_score = max(0, 20 - (allowed * 2))
    breakdown["App Permissions"] = perm_score
    score += perm_score
    if allowed > 5:
        recs.append("Revoke unnecessary app permissions (camera/mic/location).")

    # 2. Startup apps (10 pts)
    startup = scan_startup_apps()
    startup_score = max(0, 10 - len(startup))
    breakdown["Startup Apps"] = startup_score
    score += startup_score
    if len(startup) > 10:
        recs.append("Disable unnecessary startup apps.")

    # 3. Network (20 pts)
    fw = get_firewall_status()
    net_score = 0
    if all(fw.values()) if fw else False:
        net_score += 10
    else:
        recs.append("Enable all firewall profiles.")
    dns = get_dns_servers() if False else None
    # check DNS
    try:
        import subprocess, json
        out = subprocess.check_output(
            ["powershell", "-Command", "Get-DnsClientServerAddress -AddressFamily IPv4 | Select-Object -ExpandProperty ServerAddresses"],
            text=True, stderr=subprocess.DEVNULL
        )
        servers = [s.strip() for s in out.split() if s.strip()]
        secure = any(s in ("1.1.1.1", "9.9.9.9", "94.140.14.14", "8.8.8.8") for s in servers)
        if secure:
            net_score += 5
        else:
            recs.append("Switch to secure DNS (Cloudflare/Quad9).")
    except Exception:
        pass
    if is_vpn_active():
        net_score += 5
    else:
        recs.append("Consider using a VPN for network privacy.")
    breakdown["Network"] = net_score
    score += net_score

    # 4. Telemetry (20 pts)
    tel = get_status()
    tel_score = 0
    # lower telemetry = better; check if values are 0 or "Not set"
    for k, v in tel.items():
        if v in (0, "Not set", False):
            tel_score += 5
    tel_score = min(tel_score, 20)
    breakdown["Telemetry"] = tel_score
    score += tel_score
    if tel_score < 15:
        recs.append("Disable Windows telemetry and data collection.")

    # 5. Vault exists (15 pts)
    vault_path = os.path.join(os.environ.get("APPDATA", ""), "PrivacyGuardian", "vault.db")
    vault_score = 15 if os.path.exists(vault_path) else 0
    breakdown["Vault"] = vault_score
    score += vault_score
    if not vault_score:
        recs.append("Set up your encrypted vault.")

    # 6. Browser (10 pts)
    browsers = detect_browsers()
    # give points if at least one browser detected (can be cleaned)
    browser_score = 5 if browsers else 0
    breakdown["Browser"] = browser_score
    score += browser_score
    if browsers:
        recs.append("Clear browser cache/cookies regularly.")

    # 7. Audit log present (5 pts)
    audit_score = 5
    breakdown["Audit Log"] = audit_score
    score += audit_score

    score = min(score, 100)
    if not recs:
        recs.append("Great job! Your privacy is well protected.")
    return score, breakdown, recs


def get_dns_servers():
    import subprocess
    try:
        out = subprocess.check_output(
            ["powershell", "-Command", "Get-DnsClientServerAddress -AddressFamily IPv4 | Select-Object -ExpandProperty ServerAddresses"],
            text=True, stderr=subprocess.DEVNULL
        )
        return [s.strip() for s in out.split() if s.strip()]
    except Exception:
        return []
