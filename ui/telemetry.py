"""Data Collection / Telemetry Privacy UI."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox,
    QFrame, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt
from core.telemetry import TELEMETRY_SETTINGS, apply_hardening, apply_all, get_status


class TelemetryView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("📊 Data Collection & Telemetry Privacy")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        info = QLabel("Disable Windows data collection, telemetry, and tracking. Requires admin rights.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        layout.addWidget(info)

        # One-click harden
        harden_btn = QPushButton("🛡 One-Click Privacy Hardening (Admin)")
        harden_btn.setStyleSheet("background: #22c55e; font-size: 14px; padding: 12px;")
        harden_btn.clicked.connect(self._harden_all)
        layout.addWidget(harden_btn)

        # Individual toggles
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        container = QWidget()
        cl = QVBoxLayout(container)
        cl.setSpacing(8)
        self.checks = []
        for i, (name, _) in enumerate(TELEMETRY_SETTINGS):
            frame = QFrame()
            frame.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 8px;")
            fl = QHBoxLayout(frame)
            cb = QCheckBox(name)
            cb.setStyleSheet("font-size: 13px;")
            cb.stateChanged.connect(lambda s, idx=i: self._toggle(idx, s == 2))
            fl.addWidget(cb)
            self.checks.append(cb)
            cl.addWidget(frame)
        cl.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 11px;")
        layout.addWidget(self.status_label)

    def refresh(self):
        status = get_status()
        self.status_label.setText(" | ".join(f"{k}: {v}" for k, v in status.items()))

    def _toggle(self, idx, enabled):
        if enabled:
            if apply_hardening(idx):
                pass
            else:
                QMessageBox.warning(self, "Error", "Failed (need admin rights).")
                self.checks[idx].blockSignals(True)
                self.checks[idx].setChecked(False)
                self.checks[idx].blockSignals(False)

    def _harden_all(self):
        reply = QMessageBox.question(self, "Confirm", "Apply all privacy hardening settings? (Requires admin)",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            results = apply_all()
            ok = sum(1 for _, r in results if r)
            QMessageBox.information(self, "Done", f"Applied {ok}/{len(results)} settings.")
            self.refresh()
