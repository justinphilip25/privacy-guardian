# Privacy Guardian — Project Report

## 1. Introduction
### 1.1 Background
Privacy on personal computers is increasingly threatened by app permissions, telemetry, network tracking, and data collection. Users lack a single, easy-to-use tool to audit and control all privacy aspects of their device.

### 1.2 Problem Statement
Existing privacy tools are fragmented (separate tools for VPN, password manager, file shredder, telemetry disabler). Users need one unified, privacy-first application.

### 1.3 Objectives
- Build a unified Windows privacy control center
- Provide zero-knowledge encrypted credential storage
- Enable one-click privacy hardening
- Calculate and display a privacy score
- Ensure 100% local processing (no telemetry from the app itself)

### 1.4 Scope
- Windows 10/11 desktop application
- PyQt6-based GUI with dark theme
- Python backend with local SQLite storage
- No cloud dependency

## 2. System Design
### 2.1 Architecture
- MVC pattern: UI (PyQt6) → Core (business logic) → DB (SQLite)
- Modular design: each privacy domain is a separate module

### 2.2 Modules
1. Dashboard (privacy score)
2. Vault (encrypted credentials)
3. App Privacy (permissions + startup)
4. Network Privacy (IP/DNS/VPN/firewall)
5. Data Collection (telemetry hardening)
6. Browser Privacy (cache/cookies/history)
7. File Protection (shredder + encryption)
8. Audit Log

### 2.3 Database Schema
- vault_items, audit_log, settings tables

### 2.4 Security Design
- Master password → PBKDF2 key derivation (600K iterations)
- AES-256-GCM encryption for vault data
- Zero-knowledge: password never stored
- Auto-lock, attempt lockout, clipboard auto-clear

## 3. Implementation
### 3.1 Tech Stack
Python 3.12, PyQt6, cryptography, psutil, winreg, SQLite, PyInstaller

### 3.2 Key Algorithms
- PBKDF2-HMAC-SHA256 for key derivation
- AES-256 via Fernet (cryptography library)
- Multi-pass file shredding (3-pass overwrite)
- Privacy score: weighted sum across 7 categories

### 3.3 UI Design
- Dark theme with violet/cyan accent
- Sidebar navigation, card-based layout
- Animated score counter, toggle switches
- Frameless window with custom title bar

## 4. Testing
### 4.1 Unit Tests
- Crypto: encrypt/decrypt round-trip, wrong password rejection
- Vault: add/list/delete items, search
- Scorer: score calculation with mocked data

### 4.2 Integration Tests
- Login flow (first run + subsequent)
- Permission revoke (mocked registry)
- File shred (temp file)

### 4.3 Manual Testing
- All 8 modules tested on Windows 11
- Auto-lock verified after 5 min idle
- Vault lockout after 5 failed attempts

## 5. Results
- Privacy score accurately reflects system state
- Vault protects credentials with AES-256
- All modules functional and tested
- App runs as standalone .exe (~50MB)

## 6. Conclusion
Privacy Guardian successfully unifies privacy controls into one application with zero-knowledge architecture. The modular design allows easy extension. Future work includes multi-OS support, scheduled scans, and browser extension companion.

## 7. References
1. NIST SP 800-63B (Digital Identity Guidelines)
2. OWASP Cryptographic Storage Cheat Sheet
3. Windows Privacy documentation (Microsoft)
4. PyQt6 documentation
5. Python cryptography library documentation
