"""
Composer: the prompt-style card where the page-range syntax is typed,
the output page size is chosen, and the merge is started.
"""

from PySide6.QtCore import QEvent, QTimer, Signal
from PySide6.QtGui import QAction, QActionGroup
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QVBoxLayout,
)

from core.parser import parse_page_range, ParseError
from gui import theme

PAGE_SIZE_OPTIONS = [
    ("원본 크기 유지", "keep"),
    ("A4 (210×297 mm)", "A4"),
    ("A3 (297×420 mm)", "A3"),
    ("A5 (148×210 mm)", "A5"),
    ("Letter (216×279 mm)", "Letter"),
    ("Legal (216×356 mm)", "Legal"),
    ("첫 페이지 크기에 맞춤", "first"),
]


class Composer(QFrame):
    merge_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("composer")
        self._page_size_key = PAGE_SIZE_OPTIONS[0][1]
        self._can_merge = False
        self._busy = False
        self._error = False

        self._build_ui()
        self.entry.textChanged.connect(lambda _: self.validate())
        self.entry.returnPressed.connect(self._on_return)
        self.entry.installEventFilter(self)
        self._refresh()

    def _build_ui(self) -> None:
        prompt = QLabel("›")
        prompt.setObjectName("prompt")

        self.entry = QLineEdit()
        self.entry.setObjectName("syntaxEdit")
        self.entry.setPlaceholderText("doc.pdf:1-5,7 + other.pdf:3-10")

        input_row = QHBoxLayout()
        input_row.setSpacing(10)
        input_row.addWidget(prompt)
        input_row.addWidget(self.entry, 1)

        self.size_button = QPushButton()
        self.size_button.setProperty("variant", "ghost")
        self.size_button.setMenu(self._build_size_menu())

        self.status_label = QLabel("")
        self.status_label.setProperty("role", "small")

        self.btn_merge = QPushButton("병합하기")
        self.btn_merge.setProperty("variant", "primary")
        self.btn_merge.setToolTip("Ctrl+S")
        self.btn_merge.clicked.connect(self.merge_requested)

        action_row = QHBoxLayout()
        action_row.setSpacing(10)
        action_row.addWidget(self.size_button)
        action_row.addWidget(self.status_label, 1)
        action_row.addWidget(self.btn_merge)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 14, 12)
        layout.setSpacing(10)
        layout.addLayout(input_row)
        layout.addLayout(action_row)

    def _build_size_menu(self) -> QMenu:
        menu = QMenu(self)
        group = QActionGroup(menu)
        for label, key in PAGE_SIZE_OPTIONS:
            action = QAction(label, menu, checkable=True)
            action.setChecked(key == self._page_size_key)
            action.triggered.connect(lambda _=False, k=key: self._set_page_size(k))
            group.addAction(action)
            menu.addAction(action)
        return menu

    # ── Public API ──────────────────────────────────────────────────

    def get_syntax(self) -> str:
        return self.entry.text()

    def set_syntax(self, syntax: str) -> None:
        self.entry.setText(syntax)
        self.validate()

    def page_size_key(self) -> str:
        return self._page_size_key

    def set_can_merge(self, can_merge: bool) -> None:
        """Whether there is anything to merge (i.e. the file list is non-empty)."""
        self._can_merge = can_merge
        self._refresh()

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.entry.setReadOnly(busy)
        self.size_button.setEnabled(not busy)
        self._refresh()

    def validate(self) -> bool:
        """Check the syntax, update the status line and border. True if valid."""
        syntax = self.get_syntax().strip()
        if not syntax:
            self._set_status("", theme.MUTED, error=False)
            return False
        try:
            parse_page_range(syntax)
        except ParseError as e:
            self._set_status(f"✗ {e}", theme.ERROR, error=True)
            return False
        self._set_status("✓ 문법 확인됨", theme.SUCCESS, error=False)
        return True

    # ── Internals ───────────────────────────────────────────────────

    def _set_page_size(self, key: str) -> None:
        self._page_size_key = key
        self._refresh()

    def _set_status(self, text: str, color: str, error: bool) -> None:
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"color: {color};")
        self._error = error
        self._refresh()

    def _refresh(self) -> None:
        label = dict((k, l) for l, k in PAGE_SIZE_OPTIONS)[self._page_size_key]
        self.size_button.setText(f"페이지 크기: {label}  ▾")
        self.btn_merge.setEnabled(self._can_merge and not self._busy)

        if self._error:
            state = "error"
        elif self.entry.hasFocus():
            state = "focus"
        else:
            state = ""
        if self.property("state") != state:
            self.setProperty("state", state)
            self.style().unpolish(self)
            self.style().polish(self)

    def _on_return(self) -> None:
        if self.btn_merge.isEnabled():
            self.merge_requested.emit()

    def eventFilter(self, watched, event):
        if watched is self.entry and event.type() in (QEvent.Type.FocusIn, QEvent.Type.FocusOut):
            # hasFocus() is updated after the event is delivered
            QTimer.singleShot(0, self._refresh)
        return super().eventFilter(watched, event)
