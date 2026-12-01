"""File Protection UI - shredder + encryption."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QFileDialog, QMessageBox, QFrame, QTabWidget, QSpinBox
)
from PyQt6.QtCore import Qt
from core.files import shred_file, shred_folder, encrypt_file, decrypt_file


class FilesView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("📁 File Protection")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._shred_tab(), "Shredder")
        tabs.addTab(self._encrypt_tab(), "Encrypt/Decrypt")
        layout.addWidget(tabs, 1)

    def _shred_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        info = QLabel("Securely delete files/folders (multi-pass overwrite). Irreversible!")
        info.setStyleSheet("color: #f59e0b; font-size: 12px;")
        v.addWidget(info)
        btn = QPushButton("🗑 Shred File")
        btn.setStyleSheet("background: #ef4444;")
        btn.clicked.connect(self._shred_file)
        v.addWidget(btn)
        btn2 = QPushButton("🗑 Shred Folder")
        btn2.setStyleSheet("background: #ef4444;")
        btn2.clicked.connect(self._shred_folder)
        v.addWidget(btn2)
        v.addStretch()
        return w

    def _encrypt_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        info = QLabel("Encrypt files with a password (AES-256). Keep the password safe!")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        v.addWidget(info)
        pw = QLineEdit()
        pw.setEchoMode(QLineEdit.EchoMode.Password)
        pw.setPlaceholderText("Encryption password")
        v.addWidget(pw)
        self._pw = pw
        enc_btn = QPushButton("🔒 Encrypt File")
        enc_btn.clicked.connect(lambda: self._encrypt(pw.text()))
        v.addWidget(enc_btn)
        dec_btn = QPushButton("🔓 Decrypt File")
        dec_btn.clicked.connect(lambda: self._decrypt(pw.text()))
        v.addWidget(dec_btn)
        v.addStretch()
        return w

    def _shred_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select file to shred")
        if not path:
            return
        reply = QMessageBox.warning(self, "Confirm", f"Permanently shred {path}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            ok, msg = shred_file(path)
            QMessageBox.information(self, "Result", msg)

    def _shred_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Select folder to shred")
        if not path:
            return
        reply = QMessageBox.warning(self, "Confirm", f"Permanently shred entire folder {path}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            n = shred_folder(path)
            QMessageBox.information(self, "Result", f"Shredded {n} files.")

    def _encrypt(self, password):
        if not password:
            QMessageBox.warning(self, "Error", "Enter a password.")
            return
        path, _ = QFileDialog.getOpenFileName(self, "Select file to encrypt")
        if not path:
            return
        ok, out = encrypt_file(path, password)
        if ok:
            QMessageBox.information(self, "Done", f"Encrypted:\n{out}")
        else:
            QMessageBox.warning(self, "Error", out)

    def _decrypt(self, password):
        if not password:
            QMessageBox.warning(self, "Error", "Enter a password.")
            return
        path, _ = QFileDialog.getOpenFileName(self, "Select .enc file", "", "Encrypted (*.enc)")
        if not path:
            return
        ok, out = decrypt_file(path, password)
        if ok:
            QMessageBox.information(self, "Done", f"Decrypted:\n{out}")
        else:
            QMessageBox.warning(self, "Error", out)
