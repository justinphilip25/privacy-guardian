"""Dashboard with real privacy score."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QProgressBar, QMessageBox
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont
from core.scorer import calculate_score


class DashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("🏠 Privacy Dashboard")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #e2e8f0;")
        layout.addWidget(title)

        # Score card
        self.score_frame = QFrame()
        self.score_frame.setStyleSheet("background: #2a2a3c; border-radius: 16px; padding: 24px;")
        sf = QVBoxLayout(self.score_frame)
        sf.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score_label = QLabel("0")
        self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score_label.setStyleSheet("font-size: 64px; font-weight: 800; color: #7c3aed;")
        sf.addWidget(self.score_label)
        score_sub = QLabel("Privacy Score (out of 100)")
        score_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        score_sub.setStyleSheet("font-size: 13px; color: #94a3b8;")
        sf.addWidget(score_sub)
        self.score_bar = QProgressBar()
        self.score_bar.setRange(0, 100)
        self.score_bar.setValue(0)
        self.score_bar.setFixedHeight(10)
        sf.addWidget(self.score_bar)
        layout.addWidget(self.score_frame)

        # Breakdown cards
        self.breakdown_layout = QHBoxLayout()
        layout.addLayout(self.breakdown_layout)

        # Recommendations
        rec_title = QLabel("Recommendations")
        rec_title.setStyleSheet("font-size: 16px; font-weight: 600; color: #e2e8f0; margin-top: 8px;")
        layout.addWidget(rec_title)
        self.rec_label = QLabel("")
        self.rec_label.setStyleSheet("color: #94a3b8; font-size: 12px;")
        self.rec_label.setWordWrap(True)
        layout.addWidget(self.rec_label)

        layout.addStretch()

        refresh_btn = QPushButton("🔄 Recalculate Score")
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

    def refresh(self):
        score, breakdown, recs = calculate_score()
        self.score_label.setText(str(score))
        self.score_bar.setValue(score)
        # color
        if score >= 80:
            color = "#22c55e"
        elif score >= 50:
            color = "#f59e0b"
        else:
            color = "#ef4444"
        self.score_label.setStyleSheet(f"font-size: 64px; font-weight: 800; color: {color};")

        # rebuild breakdown
        for i in reversed(range(self.breakdown_layout.count())):
            w = self.breakdown_layout.itemAt(i).widget()
            if w:
                w.deleteLater()
        for name, val in breakdown.items():
            card = QFrame()
            card.setStyleSheet("background: #2a2a3c; border-radius: 8px; padding: 8px;")
            v = QVBoxLayout(card)
            v.setAlignment(Qt.AlignmentFlag.AlignCenter)
            n = QLabel(name)
            n.setStyleSheet("font-size: 10px; color: #94a3b8;")
            n.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v.addWidget(n)
            val_lbl = QLabel(str(val))
            val_lbl.setStyleSheet("font-size: 20px; font-weight: 700; color: #06b6d4;")
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v.addWidget(val_lbl)
            self.breakdown_layout.addWidget(card)

        self.rec_label.setText("\n".join(f"• {r}" for r in recs))
