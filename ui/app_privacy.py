"""App Privacy UI - permission scanner & startup manager."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QTabWidget, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from core.app_privacy import scan_permissions, scan_startup_apps, revoke_permission, disable_startup


class AppPrivacyView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("📱 App Privacy")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._perms_tab(), "Permissions")
        tabs.addTab(self._startup_tab(), "Startup Apps")
        layout.addWidget(tabs, 1)

    def _perms_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        info = QLabel("Apps with access to sensitive capabilities. Revoke to protect privacy.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        v.addWidget(info)
        self.perm_table = QTableWidget()
        self.perm_table.setColumnCount(4)
        self.perm_table.setHorizontalHeaderLabels(["App", "Capability", "Status", "Action"])
        self.perm_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.perm_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v.addWidget(self.perm_table, 1)
        refresh_btn = QPushButton("🔄 Rescan")
        refresh_btn.clicked.connect(self._scan_perms)
        v.addWidget(refresh_btn)
        return w

    def _startup_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        info = QLabel("Apps that start automatically with Windows.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        v.addWidget(info)
        self.startup_table = QTableWidget()
        self.startup_table.setColumnCount(3)
        self.startup_table.setHorizontalHeaderLabels(["Name", "Source", "Action"])
        self.startup_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.startup_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v.addWidget(self.startup_table, 1)
        refresh_btn = QPushButton("🔄 Rescan")
        refresh_btn.clicked.connect(self._scan_startup)
        v.addWidget(refresh_btn)
        return w

    def refresh(self):
        self._scan_perms()
        self._scan_startup()

    def _scan_perms(self):
        perms = scan_permissions()
        self.perm_table.setRowCount(len(perms))
        for i, p in enumerate(perms):
            self.perm_table.setItem(i, 0, QTableWidgetItem(p["app"]))
            self.perm_table.setItem(i, 1, QTableWidgetItem(p["capability"]))
            self.perm_table.setItem(i, 2, QTableWidgetItem(p["status"]))
            btn = QPushButton("Revoke")
            btn.setStyleSheet("background: #ef4444; padding: 4px 8px; font-size: 11px;")
            cap_key = p["capability"].lower().replace(" ", "")
            # map back to key
            cap_map = {"camera": "webcam", "microphone": "microphone", "location": "location",
                       "documents": "documentsLibrary", "pictures": "picturesLibrary",
                       "videos": "videosLibrary", "filesystem": "broadFileSystemAccess"}
            ck = cap_map.get(cap_key, cap_key)
            btn.clicked.connect(lambda _, a=p["app"], c=ck: self._revoke(a, c))
            self.perm_table.setCellWidget(i, 3, btn)

    def _revoke(self, app, cap):
        reply = QMessageBox.question(self, "Revoke", f"Revoke {cap} access for {app}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if revoke_permission(cap, app):
                QMessageBox.information(self, "Done", "Permission revoked.")
                self._scan_perms()
            else:
                QMessageBox.warning(self, "Error", "Failed to revoke (may need admin).")

    def _scan_startup(self):
        apps = scan_startup_apps()
        self.startup_table.setRowCount(len(apps))
        for i, a in enumerate(apps):
            self.startup_table.setItem(i, 0, QTableWidgetItem(a["name"]))
            self.startup_table.setItem(i, 1, QTableWidgetItem(a["source"]))
            btn = QPushButton("Disable")
            btn.setStyleSheet("background: #ef4444; padding: 4px 8px; font-size: 11px;")
            btn.clicked.connect(lambda _, n=a["name"], s=a["source"]: self._disable(n, s))
            self.startup_table.setCellWidget(i, 2, btn)

    def _disable(self, name, source):
        reply = QMessageBox.question(self, "Disable", f"Disable startup for {name}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if disable_startup(name, source):
                QMessageBox.information(self, "Done", "Startup entry removed.")
                self._scan_startup()
            else:
                QMessageBox.warning(self, "Error", "Failed (may need admin).")
