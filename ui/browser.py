"""Browser Privacy UI."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox,
    QComboBox, QFrame, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt
from core.browser import detect_browsers, clear_browser_data, clear_all_browsers


class BrowserView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("🌍 Browser Privacy")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        info = QLabel("Clear cache, cookies, history, and tracking data from browsers.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        layout.addWidget(info)

        # Browser selector
        row = QHBoxLayout()
        row.addWidget(QLabel("Browser:"))
        self.browser_combo = QComboBox()
        row.addWidget(self.browser_combo)
        row.addStretch()
        clear_all_btn = QPushButton("🧹 Clear ALL Browsers")
        clear_all_btn.setStyleSheet("background: #ef4444;")
        clear_all_btn.clicked.connect(self._clear_all)
        row.addWidget(clear_all_btn)
        layout.addLayout(row)

        # Targets
        frame = QFrame()
        frame.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 12px;")
        fl = QVBoxLayout(frame)
        fl.addWidget(QLabel("What to clear:"))
        self.targets = {}
        for t in ["Cache", "Cookies", "History", "Web Data", "Top Sites"]:
            cb = QCheckBox(t)
            cb.setChecked(True)
            self.targets[t] = cb
            fl.addWidget(cb)
        layout.addWidget(frame)

        clear_btn = QPushButton("Clear Selected Browser")
        clear_btn.clicked.connect(self._clear_one)
        layout.addWidget(clear_btn)

        self.status = QLabel("")
        self.status.setStyleSheet("color: #94a3b8; font-size: 12px;")
        layout.addWidget(self.status)
        layout.addStretch()

    def refresh(self):
        self.browser_combo.clear()
        browsers = detect_browsers()
        if browsers:
            self.browser_combo.addItems(browsers)
        else:
            self.browser_combo.addItem("No browsers detected")
        self.status.setText(f"Detected: {', '.join(browsers) if browsers else 'none'}")

    def _clear_one(self):
        browser = self.browser_combo.currentText()
        if browser == "No browsers detected":
            return
        targets = [t for t, cb in self.targets.items() if cb.isChecked()]
        if not targets:
            QMessageBox.warning(self, "Error", "Select at least one target.")
            return
        reply = QMessageBox.question(self, "Confirm", f"Clear {', '.join(targets)} from {browser}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            ok, msg = clear_browser_data(browser, targets)
            if ok:
                QMessageBox.information(self, "Done", msg)
            else:
                QMessageBox.warning(self, "Error", msg)

    def _clear_all(self):
        reply = QMessageBox.question(self, "Confirm", "Clear ALL data from ALL browsers?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            results = clear_all_browsers()
            msg = "\n".join(f"{b}: {m}" for b, (_, m) in results.items())
            QMessageBox.information(self, "Done", msg)
