# Privacy Guardian

A comprehensive Windows privacy control center — all-round protection in one place.

## Features

- **Dashboard** — Real-time privacy score (0–100) with breakdown and recommendations
- **Vault** — Encrypted credential folder (AES-256, master password, zero-knowledge)
- **App Privacy** — Permission scanner (camera/mic/location/files) + startup app manager
- **Network Privacy** — IP/DNS/VPN status, secure DNS switch, firewall control
- **Data Collection** — One-click privacy hardening (telemetry, advertising ID, activity history)
- **Browser Privacy** — Clear cache/cookies/history for Chrome, Edge, Firefox, Brave
- **File Protection** — Secure file shredder (multi-pass), AES-256 encrypt/decrypt
- **Audit Log** — Full activity log with timestamps

## Privacy-by-Design
- Zero telemetry from the app itself
- No network calls except explicit IP/DNS checks
- Zero-knowledge vault (master password never stored)
- All data stored locally (encrypted SQLite)
- No account/registration required
- Open source — audit every line

## Tech Stack
- Python 3.12 + PyQt6
- cryptography (AES-256, PBKDF2)
- psutil, winreg, subprocess (Windows system access)
- SQLite (local storage)
- PyInstaller (packaging)

## Installation

### From source
```bash
git clone https://github.com/yourusername/privacy-guardian.git
cd privacy-guardian
pip install -r requirements.txt
python main.py
```

### From executable
Download `PrivacyGuardian.exe` from Releases and run. No installation needed.

## Usage
1. Launch the app → set your master password (first run)
2. Navigate modules via the sidebar
3. Click "Lock" to secure the vault when done
4. Auto-locks after 5 minutes of inactivity

## Building the .exe
```bash
build.bat
```
Output in `dist/PrivacyGuardian/`.

## Project Structure
```
privacy-guardian/
├── main.py
├── core/          # business logic
├── ui/            # PyQt6 views
├── db/            # SQLite database
├── assets/        # icons, styles
└── tests/
```

## License
MIT

## Author
Justin Philip
