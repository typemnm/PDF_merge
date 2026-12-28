"""File list for the sidebar: checkable, reorderable rows with file info."""

import itertools
import threading
from pathlib import Path

from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractItemView, QListWidget, QListWidgetItem, QMenu, QStyle,
    QStyledItemDelegate,
)

from core.pdf_handler import PDFHandler, PDFError
from gui import theme

PATH_ROLE = Qt.ItemDataRole.UserRole
PAGES_ROLE = Qt.ItemDataRole.UserRole + 1   # None while loading, 0 on error
SIZE_ROLE = Qt.ItemDataRole.UserRole + 2
UID_ROLE = Qt.ItemDataRole.UserRole + 3

_ROW_HEIGHT = 52
_CHECK_ZONE = 38  # px from the row's left edge that toggles the checkbox


def _format_size(num_bytes: int) -> str:
    kb = num_bytes / 1024
    return f"{kb / 1024:.1f} MB" if kb > 1024 else f"{kb:.0f} KB"


def _is_checked(index) -> bool:
    return Qt.CheckState(index.data(Qt.ItemDataRole.CheckStateRole)) == Qt.CheckState.Checked


def _meta_text(index) -> str:
    pages = index.data(PAGES_ROLE)
    if pages is None:
        return "불러오는 중…"
    if pages == 0:
        return "읽을 수 없음"
    kind = "이미지" if PDFHandler.is_image(index.data(PATH_ROLE)) else f"{pages}페이지"
    return f"{kind} · {index.data(SIZE_ROLE)}"


class _RowDelegate(QStyledItemDelegate):
    """Paints a row as: checkbox, file name, and a muted info line."""

    def sizeHint(self, option, index):
        return QSize(0, _ROW_HEIGHT)

    def paint(self, painter: QPainter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        row = QRectF(option.rect).adjusted(4, 2, -4, -2)

        if option.state & QStyle.StateFlag.State_Selected:
            self._fill(painter, row, theme.SELECT)
        elif option.state & QStyle.StateFlag.State_MouseOver:
            self._fill(painter, row, theme.HOVER)

        box = QRectF(row.left() + 10, row.center().y() - 8, 16, 16)
        self._paint_checkbox(painter, box, _is_checked(index))

        text_left = box.right() + 12
        text_width = row.right() - text_left - 8
        name_font = QFont(option.font)
        name_font.setPixelSize(13)
        painter.setFont(name_font)
        painter.setPen(QColor(theme.TEXT))
        name = painter.fontMetrics().elidedText(
            Path(index.data(PATH_ROLE)).name, Qt.TextElideMode.ElideMiddle, int(text_width)
        )
        painter.drawText(
            QRectF(text_left, row.top() + 6, text_width, 20),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, name,
        )

        meta_font = QFont(option.font)
        meta_font.setPixelSize(11)
        painter.setFont(meta_font)
        painter.setPen(QColor(theme.MUTED))
        painter.drawText(
            QRectF(text_left, row.top() + 26, text_width, 16),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, _meta_text(index),
        )
        painter.restore()

    @staticmethod
    def _fill(painter, rect, color):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))
        painter.drawRoundedRect(rect, 8, 8)

    @staticmethod
    def _paint_checkbox(painter, box, checked):
        if checked:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(theme.ACCENT))
            painter.drawRoundedRect(box, 4, 4)
            pen = QPen(QColor(theme.ON_ACCENT), 1.8)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.drawPolyline([
                QPointF(box.left() + 4, box.center().y()),
                QPointF(box.left() + 7, box.bottom() - 4.5),
                QPointF(box.right() - 3.5, box.top() + 4.5),
            ])
        else:
            painter.setPen(QPen(QColor(theme.BORDER_STRONG), 1.2))
            painter.setBrush(QColor(theme.CARD))
            painter.drawRoundedRect(box.adjusted(0.5, 0.5, -0.5, -0.5), 4, 4)

    def editorEvent(self, event, model, option, index):
        if (event.type() == QEvent.Type.MouseButtonRelease
                and event.button() == Qt.MouseButton.LeftButton
                and event.position().x() - option.rect.left() <= _CHECK_ZONE):
            new_state = Qt.CheckState.Unchecked if _is_checked(index) else Qt.CheckState.Checked
            model.setData(index, new_state, Qt.ItemDataRole.CheckStateRole)
            return True
        return False


class FileListWidget(QListWidget):
    """
    List of PDF/image files. Rows can be checked, reordered by drag or
    buttons, and removed. Page count and size load in the background.
    """

    files_changed = Signal()
    drag_started = Signal()    # the user began dragging rows out of the list
    drag_finished = Signal()   # ...and released them (dropped or cancelled)
    click_finished = Signal()  # mouse released on the list without a drag
    _info_ready = Signal(str, int, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("fileList")
        self._uids = itertools.count()

        self.setItemDelegate(_RowDelegate(self))
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setMouseTracking(True)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        self._info_ready.connect(self._apply_info)

    # ── Public API ──────────────────────────────────────────────────

    def add_file(self, path: str) -> None:
        uid = str(next(self._uids))
        item = QListWidgetItem()
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked)
        item.setData(PATH_ROLE, str(Path(path).absolute()))
        item.setData(PAGES_ROLE, None)
        item.setData(SIZE_ROLE, "")
        item.setData(UID_ROLE, uid)
        item.setToolTip(str(Path(path).absolute()))
        self.addItem(item)
        self.files_changed.emit()
        threading.Thread(target=self._fetch_info, args=(uid, path), daemon=True).start()

    def clear(self) -> None:
        super().clear()
        self.files_changed.emit()

    def remove_selected(self) -> None:
        for item in self.selectedItems():
            self.takeItem(self.row(item))
        self.files_changed.emit()

    def get_files(self) -> list[str]:
        return [self.item(i).data(PATH_ROLE) for i in range(self.count())]

    def current_path(self) -> str | None:
        items = self.selectedItems()
        return items[0].data(PATH_ROLE) if items else None

    def get_checked_files(self) -> list[tuple[str, int]]:
        """Return (filename, page_count) for each checked row in display order."""
        return self._files_where(lambda item: item.checkState() == Qt.CheckState.Checked)

    def get_selected_files(self) -> list[tuple[str, int]]:
        """Return (filename, page_count) for each selected row in display order."""
        return self._files_where(lambda item: item.isSelected())

    def _files_where(self, predicate) -> list[tuple[str, int]]:
        items = (self.item(i) for i in range(self.count()))
        return [
            (Path(item.data(PATH_ROLE)).name, item.data(PAGES_ROLE) or 1)
            for item in items if predicate(item)
        ]

    def move_up(self) -> None:
        self._move_selected(-1)

    def move_down(self) -> None:
        self._move_selected(1)

    # ── Internals ───────────────────────────────────────────────────

    def _move_selected(self, step: int) -> None:
        rows = sorted((self.row(i) for i in self.selectedItems()), reverse=step > 0)
        limit = self.count() - 1 if step > 0 else 0
        moved = []
        for row in rows:
            if row == limit:
                # Rows already at the edge stay put and block those behind them
                limit -= step
                moved.append(self.item(row))
                continue
            item = self.takeItem(row)
            self.insertItem(row + step, item)
            moved.append(item)
        for item in moved:
            item.setSelected(True)

    def _fetch_info(self, uid: str, path: str) -> None:
        try:
            size = _format_size(Path(path).stat().st_size)
        except OSError:
            size = "N/A"
        try:
            pages = 1 if PDFHandler.is_image(path) else PDFHandler.get_page_count(path)
        except PDFError:
            pages = 0
        try:
            self._info_ready.emit(uid, pages, size)
        except RuntimeError:
            pass  # widget was destroyed while loading

    def _apply_info(self, uid: str, pages: int, size: str) -> None:
        for i in range(self.count()):
            item = self.item(i)
            if item.data(UID_ROLE) == uid:
                item.setData(PAGES_ROLE, pages)
                item.setData(SIZE_ROLE, size)
                return

    def _show_context_menu(self, pos) -> None:
        item = self.itemAt(pos)
        if item is None:
            return
        if not item.isSelected():
            self.clearSelection()
            item.setSelected(True)
        menu = QMenu(self)
        menu.addAction("삭제", self.remove_selected)
        menu.exec(self.viewport().mapToGlobal(pos))

    def startDrag(self, supported_actions):
        self.drag_started.emit()
        try:
            super().startDrag(supported_actions)  # blocks until the drag ends
        finally:
            self.drag_finished.emit()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self.click_finished.emit()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.remove_selected()
        else:
            super().keyPressEvent(event)

    # Let file drops from the OS fall through to the main window
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.ignore()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.ignore()
        else:
            super().dragMoveEvent(event)
