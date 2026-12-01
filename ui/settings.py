"""Settings UI."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSpinBox,
    QComboBox, QCheckBox, QLineEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from db.database import get_conn, log_action
from core.crypto import hash_password, verify_password


class SettingsView(QWidget):
    def __init__(self, master_key):
        super().__init__()
        self.key = master_key
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("⚙ Settings")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        # Auto-lock timeout
        row = QHBoxLayout()
        row.addWidget(QLabel("Auto-lock timeout (minutes):"))
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 60)
        self.timeout_spin.setValue(5)
        row.addWidget(self.timeout_spin)
        row.addStretch()
        layout.addLayout(row)

        # Theme
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        row2.addWidget(self.theme_combo)
        row2.addStretch()
        layout.addLayout(row2)

        # Change password
        pw_frame_title = QLabel("Change Master Password")
        pw_frame_title.setStyleSheet("font-size: 14px; font-weight: 600; margin-top: 12px;")
        layout.addWidget(pw_frame_title)

        self.old_pw = QLineEdit()
        self.old_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.old_pw.setPlaceholderText("Current password")
        layout.addWidget(self.old_pw)

        self.new_pw = QLineEdit()
        self.new_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pw.setPlaceholderText("New password (min 8 chars)")
        layout.addWidget(self.new_pw)

        self.confirm_pw = QLineEdit()
        self.confirm_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pw.setPlaceholderText("Confirm new password")
        layout.addWidget(self.confirm_pw)

        change_btn = QPushButton("Change Password")
        change_btn.clicked.connect(self._change_password)
        layout.addWidget(change_btn)

        # About
        about = QLabel("Privacy Guardian v1.0 — Zero-knowledge, offline-first privacy control center.")
        about.setStyleSheet("color: #64748b; font-size: 11px; margin-top: 20px;")
        about.setWordWrap(True)
        layout.addWidget(about)

        layout.addStretch()

    def _change_password(self):
        old = self.old_pw.text()
        new = self.new_pw.text()
        confirm = self.confirm_pw.text()
        if not old or not new:
            QMessageBox.warning(self, "Error", "Fill all fields.")
            return
        if new != confirm:
            QMessageBox.warning(self, "Error", "New passwords don't match.")
            return
        if len(new) < 8:
            QMessageBox.warning(self, "Error", "New password must be at least 8 chars.")
            return
        conn = get_conn()
        row = conn.execute("SELECT value FROM settings WHERE key='vault_password_hash'").fetchone()
        conn.close()
        if not row or not verify_password(old, row["value"]):
            QMessageBox.warning(self, "Error", "Current password is wrong.")
            return
        h = hash_password(new)
        conn = get_conn()
        conn.execute("UPDATE settings SET value=? WHERE key='vault_password_hash'", (h,))
        conn.commit()
        conn.close()
        log_action("password_changed", "Master password updated")
        QMessageBox.information(self, "Done", "Password changed successfully.")
        self.old_pw.clear()
        self.new_pw.clear()
        self.confirm_pw.clear()
