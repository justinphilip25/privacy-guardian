"""Audit Log UI."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox
)
from PyQt6.QtCore import Qt
from db.database import get_conn


class AuditView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("📋 Audit Log")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        info = QLabel("All privacy-related actions are logged locally. Nothing leaves this device.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        layout.addWidget(info)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Timestamp", "Action", "Details"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table, 1)

        btn = QPushButton("🔄 Refresh")
        btn.clicked.connect(self.refresh)
        layout.addWidget(btn)

    def refresh(self):
        conn = get_conn()
        rows = conn.execute("SELECT timestamp, action, details FROM audit_log ORDER BY id DESC LIMIT 500").fetchall()
        conn.close()
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(r["timestamp"]))
            self.table.setItem(i, 1, QTableWidgetItem(r["action"]))
            self.table.setItem(i, 2, QTableWidgetItem(r["details"] or ""))
