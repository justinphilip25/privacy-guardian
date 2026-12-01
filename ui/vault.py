"""Vault UI - encrypted credential storage."""
import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QComboBox, QTextEdit, QFileDialog,
    QMessageBox, QFrame, QScrollArea, QInputDialog, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QClipboard
from PyQt6.QtGui import QFont, QGuiApplication

from core.vault import (add_item, list_items, get_item, update_item, delete_item,
                        search_items, add_file, export_vault, import_vault)
from core.crypto import secure_clear


class VaultView(QWidget):
    def __init__(self, master_key):
        super().__init__()
        self.key = master_key
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("🔒 Privacy Vault")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        header.addWidget(title)
        header.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search items...")
        self.search.setFixedWidth(260)
        self.search.textChanged.connect(self._search)
        header.addWidget(self.search)
        layout.addLayout(header)

        # Category filter
        filter_row = QHBoxLayout()
        self.cat_filter = QComboBox()
        self.cat_filter.addItems(["All", "Passwords", "Notes", "API Keys", "Files", "General"])
        self.cat_filter.currentTextChanged.connect(self.refresh)
        filter_row.addWidget(QLabel("Category:"))
        filter_row.addWidget(self.cat_filter)
        filter_row.addStretch()
        add_btn = QPushButton("+ Add Item")
        add_btn.clicked.connect(self._add_dialog)
        filter_row.addWidget(add_btn)
        import_btn = QPushButton("📁 Import File")
        import_btn.clicked.connect(self._import_file)
        filter_row.addWidget(import_btn)
        export_btn = QPushButton("💾 Backup")
        export_btn.clicked.connect(self._export)
        filter_row.addWidget(export_btn)
        import_vault_btn = QPushButton("📥 Restore")
        import_vault_btn.clicked.connect(self._import_vault)
        filter_row.addWidget(import_vault_btn)
        layout.addLayout(filter_row)

        # Items list
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget { background: #2a2a3c; border: 1px solid #3f3f5a; border-radius: 8px; }
            QListWidget::item { padding: 10px; border-bottom: 1px solid #3f3f5a; }
            QListWidget::item:selected { background: #7c3aed; }
            QListWidget::item:hover { background: #32324a; }
        """)
        self.list_widget.itemClicked.connect(self._show_item)
        layout.addWidget(self.list_widget, 1)

        # Detail panel
        self.detail = QFrame()
        self.detail.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 12px;")
        self.detail.setVisible(False)
        dl = QVBoxLayout(self.detail)
        self.detail_title = QLabel("")
        self.detail_title.setStyleSheet("font-size: 16px; font-weight: 600;")
        dl.addWidget(self.detail_title)
        self.detail_user = QLabel("")
        self.detail_user.setStyleSheet("color: #94a3b8; font-size: 12px;")
        dl.addWidget(self.detail_user)
        self.detail_secret = QLabel("")
        self.detail_secret.setStyleSheet("font-size: 14px; font-family: 'Consolas', monospace;")
        self.detail_secret.setWordWrap(True)
        dl.addWidget(self.detail_secret)
        self.detail_url = QLabel("")
        self.detail_url.setStyleSheet("color: #06b6d4; font-size: 12px;")
        dl.addWidget(self.detail_url)
        # action buttons
        ab = QHBoxLayout()
        self.show_btn = QPushButton("👁 Show")
        self.show_btn.clicked.connect(self._toggle_secret)
        ab.addWidget(self.show_btn)
        copy_btn = QPushButton("📋 Copy (auto-clear 30s)")
        copy_btn.clicked.connect(self._copy_secret)
        ab.addWidget(copy_btn)
        edit_btn = QPushButton("✏ Edit")
        edit_btn.clicked.connect(self._edit_item)
        ab.addWidget(edit_btn)
        del_btn = QPushButton("🗑 Delete")
        del_btn.setStyleSheet("background: #ef4444;")
        del_btn.clicked.connect(self._delete_item)
        ab.addWidget(del_btn)
        dl.addLayout(ab)
        layout.addWidget(self.detail)

        self._selected_id = None
        self._secret_visible = False

    def refresh(self, category=None):
        if category is None:
            category = self.cat_filter.currentText()
        # map display -> stored
        cat_map = {"Passwords": "Passwords", "Notes": "Notes", "API Keys": "API Keys",
                   "Files": "Files", "General": "General", "All": None}
        cat = cat_map.get(category, None)
        if category == "All":
            cat = None
        items = list_items(self.key, cat)
        self.list_widget.clear()
        for it in items:
            icon = {"password": "🔑", "note": "📝", "apikey": "🔐", "file": "📎"}.get(it["type"], "📄")
            li = QListWidgetItem(f"{icon}  {it['title']}   [{it['category']}]")
            li.setData(Qt.ItemDataRole.UserRole, it["id"])
            self.list_widget.addItem(li)
        self.detail.setVisible(False)

    def _search(self, text):
        if not text.strip():
            self.refresh()
            return
        items = search_items(self.key, text)
        self.list_widget.clear()
        for it in items:
            icon = {"password": "🔑", "note": "📝", "apikey": "🔐", "file": "📎"}.get(it["type"], "📄")
            li = QListWidgetItem(f"{icon}  {it['title']}   [{it['category']}]")
            li.setData(Qt.ItemDataRole.UserRole, it["id"])
            self.list_widget.addItem(li)

    def _show_item(self, item):
        iid = item.data(Qt.ItemDataRole.UserRole)
        self._selected_id = iid
        data = get_item(self.key, iid)
        if not data:
            return
        self.detail.setVisible(True)
        self.detail_title.setText(data["title"])
        self.detail_user.setText(f"User: {data['username']}" if data["username"] else "")
        self._current_secret = data["secret"]
        self._secret_visible = False
        self.detail_secret.setText("••••••••••••")
        self.detail_url.setText(data["url"] if data["url"] else "")

    def _toggle_secret(self):
        self._secret_visible = not self._secret_visible
        if self._secret_visible:
            self.detail_secret.setText(self._current_secret)
            self.show_btn.setText("🙈 Hide")
        else:
            self.detail_secret.setText("••••••••••••")
            self.show_btn.setText("👁 Show")

    def _copy_secret(self):
        QGuiApplication.clipboard().setText(self._current_secret)
        # auto-clear after 30s
        QTimer.singleShot(30000, lambda: QGuiApplication.clipboard().clear())
        QMessageBox.information(self, "Copied", "Copied to clipboard. Will auto-clear in 30 seconds.")

    def _delete_item(self):
        if self._selected_id is None:
            return
        reply = QMessageBox.question(self, "Delete", "Delete this item permanently?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            delete_item(self._selected_id)
            self.detail.setVisible(False)
            self.refresh()

    def _edit_item(self):
        if self._selected_id is None:
            return
        data = get_item(self.key, self._selected_id)
        if not data:
            return
        title, ok = QInputDialog.getText(self, "Edit Title", "Title:", text=data["title"])
        if not ok:
            return
        secret, ok = QInputDialog.getText(self, "Edit Secret", "Secret/Password:", text=data["secret"])
        if not ok:
            return
        update_item(self.key, self._selected_id, title=title, secret=secret)
        self.refresh()
        QMessageBox.information(self, "Updated", "Item updated.")

    def _add_dialog(self):
        from PyQt6.QtWidgets import QDialog, QFormLayout, QDialogButtonBox
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Vault Item")
        dlg.setMinimumWidth(400)
        form = QFormLayout(dlg)
        type_combo = QComboBox()
        type_combo.addItems(ITEM_TYPES)
        form.addRow("Type:", type_combo)
        title_input = QLineEdit()
        form.addRow("Title:", title_input)
        user_input = QLineEdit()
        form.addRow("Username/Email:", user_input)
        secret_input = QLineEdit()
        secret_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Secret/Password:", secret_input)
        url_input = QLineEdit()
        form.addRow("URL:", url_input)
        cat_input = QComboBox()
        cat_input.addItems(["General", "Passwords", "Notes", "API Keys", "Files"])
        form.addRow("Category:", cat_input)
        notes = QTextEdit()
        notes.setFixedHeight(60)
        form.addRow("Notes:", notes)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        form.addRow(btns)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            t = title_input.text().strip()
            if not t:
                QMessageBox.warning(self, "Error", "Title is required.")
                return
            secret = secret_input.text()
            if type_combo.currentText() == "note":
                secret = notes.toPlainText()
            add_item(self.key, type_combo.currentText(), t, secret,
                     username=user_input.text(), url=url_input.text(),
                     category=cat_input.currentText())
            self.refresh()
            QMessageBox.information(self, "Added", f"'{t}' added to vault.")

    def _import_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select file to encrypt into vault")
        if not path:
            return
        title, ok = QInputDialog.getText(self, "File title", "Title for this file:", text=os.path.basename(path))
        if not ok or not title.strip():
            return
        if add_file(self.key, path, title=title.strip()):
            self.refresh()
            QMessageBox.information(self, "Imported", f"File encrypted and stored in vault.\nOriginal securely deleted.")
        else:
            QMessageBox.warning(self, "Error", "Failed to import file.")

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save backup", "vault_backup.pvault", "Vault Backup (*.pvault)")
        if not path:
            return
        if export_vault(self.key, path):
            QMessageBox.information(self, "Backup", f"Encrypted backup saved to:\n{path}")
        else:
            QMessageBox.warning(self, "Error", "Backup failed.")

    def _import_vault(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select backup file", "", "Vault Backup (*.pvault)")
        if not path:
            return
        try:
            n = import_vault(self.key, path)
            self.refresh()
            QMessageBox.information(self, "Restored", f"Imported {n} items.")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Restore failed: {e}")
