"""Privacy Guardian - entry point with master-password login."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QStackedWidget, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor
from db.database import init_db, ensure_dirs, log_action
from ui.vault import VaultView
from ui.app_privacy import AppPrivacyView
from ui.network import NetworkView
from ui.telemetry import TelemetryView
from ui.browser import BrowserView
from ui.files import FilesView
from ui.audit import AuditView
from ui.dashboard import DashboardView
from ui.settings import SettingsView
from core.crypto import hash_password, verify_password

APP_NAME = "Privacy Guardian"
VAULT_PASSWORD_KEY = "vault_password_hash"
IDLE_TIMEOUT_MS = 5 * 60 * 1000  # 5 minutes


class LoginScreen(QWidget):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.attempts = 0
        self.locked_until = 0
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(APP_NAME)
        self.setFixedSize(420, 520)
        self.setStyleSheet("""
            QWidget { background: #1e1e2e; color: #e2e8f0; font-family: 'Segoe UI', 'Inter', sans-serif; }
            QLineEdit {
                background: #2a2a3c; border: 1px solid #3f3f5a; border-radius: 8px;
                padding: 10px 14px; font-size: 14px; color: #e2e8f0;
            }
            QLineEdit:focus { border: 1px solid #7c3aed; }
            QPushButton {
                background: #7c3aed; color: white; border: none; border-radius: 8px;
                padding: 12px; font-size: 14px; font-weight: 600;
            }
            QPushButton:hover { background: #6d28d9; }
            QPushButton:pressed { background: #5b21b6; }
            QPushButton:disabled { background: #3f3f5a; color: #64748b; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 60, 40, 40)
        layout.setSpacing(16)

        # Logo / title
        icon = QLabel("🔒")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 64px;")
        layout.addWidget(icon)

        title = QLabel(APP_NAME)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        subtitle = QLabel("Your all-in-one privacy control center")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 12px; color: #94a3b8;")
        layout.addWidget(subtitle)

        layout.addSpacing(20)

        # Password field
        self.pw = QLineEdit()
        self.pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw.setPlaceholderText("Enter master password")
        self.pw.returnPressed.connect(self._try_login)
        layout.addWidget(self.pw)

        # Strength bar (shown on first setup)
        self.strength = QProgressBar()
        self.strength.setVisible(False)
        self.strength.setStyleSheet("""
            QProgressBar { background: #2a2a3c; border-radius: 4px; height: 6px; text-align: center; }
            QProgressBar::chunk { background: #7c3aed; border-radius: 4px; }
        """)
        layout.addWidget(self.strength)

        self.pw.textChanged.connect(self._update_strength)

        # Login button
        self.btn = QPushButton("Unlock")
        self.btn.clicked.connect(self._try_login)
        layout.addWidget(self.btn)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setStyleSheet("font-size: 12px; color: #ef4444;")
        layout.addWidget(self.status)

        layout.addStretch()

        footer = QLabel("Zero-knowledge • All data stays on this device")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("font-size: 10px; color: #64748b;")
        layout.addWidget(footer)

    def _is_first_run(self):
        from db.database import get_conn
        conn = get_conn()
        row = conn.execute("SELECT value FROM settings WHERE key=?", (VAULT_PASSWORD_KEY,)).fetchone()
        conn.close()
        return row is None

    def _update_strength(self, text):
        if not self._is_first_run():
            self.strength.setVisible(False)
            return
        self.strength.setVisible(True)
        score = 0
        if len(text) >= 8: score += 25
        if len(text) >= 12: score += 25
        if any(c.isupper() for c in text): score += 15
        if any(c.isdigit() for c in text): score += 15
        if any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?" for c in text): score += 20
        self.strength.setValue(min(score, 100))
        # color
        if score < 40:
            color = "#ef4444"
        elif score < 70:
            color = "#f59e0b"
        else:
            color = "#22c55e"
        self.strength.setStyleSheet(f"""
            QProgressBar {{ background: #2a2a3c; border-radius: 4px; height: 6px; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 4px; }}
        """)

    def _try_login(self):
        import time
        now = time.time()
        if now < self.locked_until:
            remaining = int(self.locked_until - now)
            self.status.setText(f"Locked. Try again in {remaining}s")
            return

        pw = self.pw.text()
        if not pw:
            self.status.setText("Password cannot be empty")
            return

        if self._is_first_run():
            # Setup master password
            if len(pw) < 8:
                self.status.setText("Password must be at least 8 characters")
                return
            h = hash_password(pw)
            from db.database import get_conn
            conn = get_conn()
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?,?)",
                         (VAULT_PASSWORD_KEY, h))
            conn.commit()
            conn.close()
            log_action("vault_created", "Master password set")
            self.status.setStyleSheet("font-size: 12px; color: #22c55e;")
            self.status.setText("Vault created! Unlocking...")
            QTimer.singleShot(800, lambda: self.on_success(pw))
        else:
            from db.database import get_conn
            conn = get_conn()
            row = conn.execute("SELECT value FROM settings WHERE key=?", (VAULT_PASSWORD_KEY,)).fetchone()
            conn.close()
            if row and verify_password(pw, row["value"]):
                log_action("login_success", "Vault unlocked")
                self.on_success(pw)
            else:
                self.attempts += 1
                log_action("login_failed", f"Attempt {self.attempts}")
                if self.attempts >= 5:
                    self.locked_until = time.time() + 30
                    self.status.setText("Too many attempts. Locked for 30s.")
                else:
                    self.status.setText(f"Wrong password. {5 - self.attempts} attempts left.")
                self.pw.clear()


class MainWindow(QWidget):
    def __init__(self, master_pw):
        super().__init__()
        self.master_pw = master_pw
        self.setWindowTitle(APP_NAME)
        self.resize(1100, 720)
        self.setStyleSheet("""
            QWidget { background: #1e1e2e; color: #e2e8f0; font-family: 'Segoe UI', 'Inter', sans-serif; }
        """)
        self._build_ui()
        self._start_idle_timer()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("background: #181825; border-right: 1px solid #2a2a3c;")
        sb = QVBoxLayout(self.sidebar)
        sb.setContentsMargins(12, 20, 12, 20)
        sb.setSpacing(4)

        logo = QLabel("🔒 Privacy Guardian")
        logo.setStyleSheet("font-size: 16px; font-weight: 700; color: #7c3aed; padding: 8px;")
        sb.addWidget(logo)
        sb.addSpacing(16)

        self.nav_items = [
            ("🏠", "Dashboard", "dashboard"),
            ("🔒", "Vault", "vault"),
            ("📱", "App Privacy", "apps"),
            ("🌐", "Network", "network"),
            ("📊", "Data Collection", "data"),
            ("🌍", "Browser", "browser"),
            ("📁", "Files", "files"),
            ("📋", "Audit Log", "audit"),
            ("⚙", "Settings", "settings"),
        ]
        self.nav_buttons = {}
        for icon, label, key in self.nav_items:
            btn = QPushButton(f"  {icon}  {label}")
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left; background: transparent; border: none;
                    border-radius: 8px; padding: 10px 12px; font-size: 13px; color: #94a3b8;
                }
                QPushButton:hover { background: #2a2a3c; color: #e2e8f0; }
                QPushButton:checked { background: #7c3aed; color: white; font-weight: 600; }
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, k=key: self._switch(k))
            sb.addWidget(btn)
            self.nav_buttons[key] = btn

        sb.addStretch()
        lock_btn = QPushButton("  🔒  Lock Vault")
        lock_btn.setStyleSheet("""
            QPushButton { text-align: left; background: #ef4444; border: none; border-radius: 8px;
                          padding: 10px 12px; font-size: 13px; color: white; font-weight: 600; }
            QPushButton:hover { background: #dc2626; }
        """)
        lock_btn.clicked.connect(self._lock)
        sb.addWidget(lock_btn)

        root.addWidget(self.sidebar)

        # Content area
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #1e1e2e;")
        root.addWidget(self.stack, 1)

        # Build pages
        for icon, label, key in self.nav_items:
            if key == "dashboard":
                page = DashboardView()
            elif key == "vault":
                page = VaultView(self.master_pw)
            elif key == "apps":
                page = AppPrivacyView()
            elif key == "network":
                page = NetworkView()
            elif key == "data":
                page = TelemetryView()
            elif key == "browser":
                page = BrowserView()
            elif key == "files":
                page = FilesView()
            elif key == "audit":
                page = AuditView()
            elif key == "settings":
                page = SettingsView(self.master_pw)
            else:
                page = self._make_page(label)
            self.stack.addWidget(page)
            setattr(self, f"page_{key}", page)

        self.nav_buttons["dashboard"].setChecked(True)

    def _make_page(self, title):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(30, 30, 30, 30)
        h = QLabel(title)
        h.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        v.addWidget(h)
        placeholder = QLabel("Module coming soon...")
        placeholder.setStyleSheet("font-size: 14px; color: #64748b; margin-top: 20px;")
        v.addWidget(placeholder)
        v.addStretch()
        return w

    def _switch(self, key):
        for k, btn in self.nav_buttons.items():
            btn.setChecked(k == key)
        idx = [k for _, _, k in self.nav_items].index(key)
        self.stack.setCurrentIndex(idx)

    def _lock(self):
        self.close()

    def _start_idle_timer(self):
        self.idle_timer = QTimer(self)
        self.idle_timer.setInterval(60_000)  # check every minute
        self.idle_timer.timeout.connect(self._check_idle)
        self.idle_timer.start()
        self.last_activity = __import__("time").time()

    def _check_idle(self):
        import time
        if time.time() - self.last_activity > (IDLE_TIMEOUT_MS / 1000):
            self._lock()

    def mouseMoveEvent(self, event):
        import time
        self.last_activity = time.time()
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        import time
        self.last_activity = time.time()
        super().keyPressEvent(event)


def main():
    ensure_dirs()
    init_db()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(APP_NAME)

    # Dark palette
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor("#1e1e2e"))
    pal.setColor(QPalette.ColorRole.WindowText, QColor("#e2e8f0"))
    pal.setColor(QPalette.ColorRole.Base, QColor("#2a2a3c"))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#181825"))
    pal.setColor(QPalette.ColorRole.Text, QColor("#e2e8f0"))
    pal.setColor(QPalette.ColorRole.Button, QColor("#2a2a3c"))
    pal.setColor(QPalette.ColorRole.ButtonText, QColor("#e2e8f0"))
    pal.setColor(QPalette.ColorRole.Highlight, QColor("#7c3aed"))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("white"))
    app.setPalette(pal)

    login = LoginScreen(on_success=lambda pw: launch_main(pw))
    login.show()
    sys.exit(app.exec())


def launch_main(pw):
    global _main
    _main = MainWindow(pw)
    _main.show()


if __name__ == "__main__":
    main()
