"""Network Privacy UI."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QFrame, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from core.network import get_public_ip, get_dns_servers, is_vpn_active, get_firewall_status, set_dns, toggle_firewall


class NetworkView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("🌐 Network Privacy")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        # Info cards
        self.ip_card = self._card("Public IP", "Checking...")
        layout.addWidget(self.ip_card)
        self.dns_card = self._card("DNS Servers", "Checking...")
        layout.addWidget(self.dns_card)
        self.vpn_card = self._card("VPN Status", "Checking...")
        layout.addWidget(self.vpn_card)

        # Firewall
        fw_frame = QFrame()
        fw_frame.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 12px;")
        fw_layout = QVBoxLayout(fw_frame)
        fw_title = QLabel("Firewall Profiles")
        fw_title.setStyleSheet("font-weight: 600;")
        fw_layout.addWidget(fw_title)
        self.fw_checks = {}
        for prof in ["Domain", "Private", "Public"]:
            cb = QCheckBox(prof)
            cb.stateChanged.connect(lambda s, p=prof: self._toggle_fw(p, s == 2))
            self.fw_checks[prof] = cb
            fw_layout.addWidget(cb)
        layout.addWidget(fw_frame)

        # DNS switch
        dns_frame = QFrame()
        dns_frame.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 12px;")
        dns_layout = QHBoxLayout(dns_frame)
        dns_layout.addWidget(QLabel("Quick DNS:"))
        self.dns_combo = QComboBox()
        self.dns_combo.addItems(["Cloudflare (1.1.1.1)", "Quad9 (9.9.9.9)", "AdGuard (94.140.14.14)", "Google (8.8.8.8)"])
        dns_layout.addWidget(self.dns_combo)
        apply_btn = QPushButton("Apply (Admin)")
        apply_btn.clicked.connect(self._apply_dns)
        dns_layout.addWidget(apply_btn)
        layout.addWidget(dns_frame)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)
        layout.addStretch()

    def _card(self, label, value):
        frame = QFrame()
        frame.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 12px;")
        v = QVBoxLayout(frame)
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #94a3b8; font-size: 11px;")
        v.addWidget(lbl)
        val = QLabel(value)
        val.setStyleSheet("font-size: 16px; font-weight: 600; color: #06b6d4;")
        val.setObjectName("value")
        v.addWidget(val)
        return frame

    def _set_card(self, card, value):
        for child in card.findChildren(QLabel):
            if child.objectName() == "value":
                child.setText(value)

    def refresh(self):
        ip = get_public_ip()
        self._set_card(self.ip_card, ip)
        dns = get_dns_servers()
        self._set_card(self.dns_card, ", ".join(dns))
        vpn = "Active ✅" if is_vpn_active() else "Not detected"
        self._set_card(self.vpn_card, vpn)
        fw = get_firewall_status()
        for prof, cb in self.fw_checks.items():
            cb.blockSignals(True)
            cb.setChecked(fw.get(prof, False))
            cb.blockSignals(False)

    def _toggle_fw(self, profile, enabled):
        if toggle_firewall(profile, enabled):
            pass
        else:
            QMessageBox.warning(self, "Error", "Failed (need admin rights).")
            self.refresh()

    def _apply_dns(self):
        mapping = {
            "Cloudflare (1.1.1.1)": ["1.1.1.1", "1.0.0.1"],
            "Quad9 (9.9.9.9)": ["9.9.9.9", "149.112.112.112"],
            "AdGuard (94.140.14.14)": ["94.140.14.14", "94.140.14.15"],
            "Google (8.8.8.8)": ["8.8.8.8", "8.8.4.4"],
        }
        servers = mapping[self.dns_combo.currentText()]
        if set_dns(servers):
            QMessageBox.information(self, "Done", f"DNS set to {servers[0]}")
            self.refresh()
        else:
            QMessageBox.warning(self, "Error", "Failed (run as admin).")
