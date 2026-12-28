"""
Preview panel: shows one page of the selected PDF (or an image file).

Pages are rendered with pypdfium2 in a background thread and cached, so
the UI never blocks on rendering.
"""

import threading
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image
from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from core.pdf_handler import PDFHandler
from gui import theme

_RENDER_LONG_SIDE = 1600   # px; rendered once, scaled down to fit the panel
_CACHE_LIMIT = 24
_EMPTY_TEXT = "파일을 추가하거나 여기로 끌어다 놓으세요"
# What Qt item views put on the clipboard when their rows are dragged
_LIST_ITEMS_MIME = "application/x-qabstractitemmodeldatalist"


def _to_qimage(pil_image: Image.Image) -> QImage:
    rgba = pil_image.convert("RGBA")
    data = rgba.tobytes()
    image = QImage(data, rgba.width, rgba.height, rgba.width * 4,
                   QImage.Format.Format_RGBA8888)
    return image.copy()  # detach from the Python buffer


def render_page(path: str, page: int) -> tuple[QImage, int]:
    """Render *page* (0-based) of *path*. Returns (image, page_count)."""
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    if PDFHandler.is_image(path):
        with Image.open(path) as img:
            img.thumbnail((_RENDER_LONG_SIDE, _RENDER_LONG_SIDE), Image.Resampling.LANCZOS)
            return _to_qimage(img), 1

    pdf = pdfium.PdfDocument(path)
    try:
        count = len(pdf)
        if page < 0 or page >= count:
            raise IndexError(f"Page {page} out of range (PDF has {count} pages)")
        pdf_page = pdf[page]
        width, height = pdf_page.get_size()
        scale = min(_RENDER_LONG_SIDE / max(width, height), 4.0)
        return _to_qimage(pdf_page.render(scale=scale).to_pil()), count
    finally:
        pdf.close()


class _PageCanvas(QWidget):
    """Paints the page image scaled to fit, with a soft shadow, or a message."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._image: QImage | None = None
        self._message = _EMPTY_TEXT
        self._overlay: tuple[str, str] | None = None
        self.setMinimumSize(200, 200)

    def set_image(self, image: QImage) -> None:
        self._image, self._message = image, ""
        self.update()

    def set_message(self, message: str) -> None:
        self._image, self._message = None, message
        self.update()

    def has_image(self) -> bool:
        return self._image is not None

    def set_overlay(self, overlay: tuple[str, str] | None) -> None:
        """Dim the canvas and show (title, subtitle) on top; None removes it."""
        if overlay != self._overlay:
            self._overlay = overlay
            self.update()

    def overlay(self) -> tuple[str, str] | None:
        return self._overlay

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self._paint_content(painter)
        if self._overlay:
            self._paint_overlay(painter, *self._overlay)

    def _paint_overlay(self, painter: QPainter, title: str, subtitle: str) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 20, 19, 190))
        painter.drawRoundedRect(QRectF(self.rect()), 12, 12)

        center_y = self.height() / 2
        title_font = QFont(self.font())
        title_font.setPixelSize(18)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.setPen(QColor(theme.ON_ACCENT))
        painter.drawText(
            QRectF(0, center_y - 34, self.width(), 30),
            Qt.AlignmentFlag.AlignCenter, title,
        )
        subtitle_font = QFont(self.font())
        subtitle_font.setPixelSize(13)
        painter.setFont(subtitle_font)
        painter.setPen(QColor(255, 255, 255, 200))
        painter.drawText(
            QRectF(0, center_y + 2, self.width(), 24),
            Qt.AlignmentFlag.AlignCenter, subtitle,
        )

    def _paint_content(self, painter: QPainter) -> None:
        if self._image is None:
            painter.setPen(QColor(theme.MUTED))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self._message)
            return

        margin = 28
        available = QSize(self.width() - 2 * margin, self.height() - 2 * margin)
        size = self._image.size().scaled(available, Qt.AspectRatioMode.KeepAspectRatio)
        target = QRectF(
            (self.width() - size.width()) / 2, (self.height() - size.height()) / 2,
            size.width(), size.height(),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        for spread, alpha in ((8, 4), (5, 7), (2, 12)):
            painter.setBrush(QColor(20, 20, 19, alpha))
            painter.drawRoundedRect(
                target.adjusted(-spread, -spread + 2, spread, spread + 2), 4, 4
            )
        painter.drawImage(target, self._image)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(theme.BORDER_STRONG), 1))
        painter.drawRect(target)


class PreviewPanel(QWidget):
    """File name, page navigation, and the rendered page."""

    list_items_dropped = Signal()   # rows dragged from the file list were dropped here
    _rendered = Signal(int, str, int, object, int)   # token, path, page, image, count
    _failed = Signal(int, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cache: dict[tuple[str, int], tuple[QImage, int]] = {}
        self._path: str | None = None
        self._page = 0
        self._page_count = 0
        self._token = 0

        self._build_ui()
        self.setAcceptDrops(True)
        self._rendered.connect(self._on_rendered)
        self._failed.connect(self._on_failed)
        self._update_nav()

    def _build_ui(self) -> None:
        self.title_label = QLabel("미리보기")
        self.title_label.setObjectName("previewTitle")

        self.btn_prev = QPushButton("‹")
        self.btn_next = QPushButton("›")
        for button, step in ((self.btn_prev, -1), (self.btn_next, 1)):
            button.setProperty("variant", "ghost")
            button.setFixedWidth(32)
            button.clicked.connect(lambda _=False, s=step: self.show_page(self._page + s))
        self.page_label = QLabel("")
        self.page_label.setProperty("role", "muted")

        header = QHBoxLayout()
        header.setContentsMargins(4, 0, 0, 0)
        header.addWidget(self.title_label, 1)
        header.addWidget(self.btn_prev)
        header.addWidget(self.page_label)
        header.addWidget(self.btn_next)

        self.canvas = _PageCanvas()
        self._well = well = QFrame()
        well.setObjectName("previewWell")
        well_layout = QVBoxLayout(well)
        well_layout.setContentsMargins(2, 2, 2, 2)
        well_layout.addWidget(self.canvas)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addLayout(header)
        layout.addWidget(well, 1)

    # ── Public API ──────────────────────────────────────────────────

    def load(self, path: str) -> None:
        """Show the first page of a PDF, or an image file."""
        self._path = path
        self._page_count = 0
        self.title_label.setText(Path(path).name)
        self.show_page(0)

    def clear(self) -> None:
        self._path = None
        self._page_count = 0
        self._token += 1
        self.title_label.setText("미리보기")
        self.canvas.set_message(_EMPTY_TEXT)
        self._update_nav()

    def show_page(self, page: int) -> None:
        """Display *page* (0-based) of the loaded file."""
        if self._path is None:
            return
        if self._page_count and not 0 <= page < self._page_count:
            return
        self._page = page
        self._token += 1

        cached = self._cache.get((self._path, page))
        if cached:
            self._show(*cached)
            return

        self.canvas.set_message("불러오는 중…")
        self._update_nav()
        threading.Thread(
            target=self._render_in_background,
            args=(self._token, self._path, page), daemon=True,
        ).start()

    def has_image(self) -> bool:
        return self.canvas.has_image()

    def set_drop_overlay(self, overlay: tuple[str, str] | None) -> None:
        """Dim the preview and show (title, subtitle) while something is dragged."""
        self.canvas.set_overlay(overlay)

    def drop_overlay(self) -> tuple[str, str] | None:
        return self.canvas.overlay()

    def set_drop_target(self, active: bool) -> None:
        """Outline the panel while a drag is hovering where it can be dropped."""
        if bool(self._well.property("dropTarget")) == active:
            return
        self._well.setProperty("dropTarget", active)
        self._well.style().unpolish(self._well)
        self._well.style().polish(self._well)

    # ── Rows dragged from the file list ─────────────────────────────
    # Anything else (files from the OS) is ignored so it reaches the main window.

    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat(_LIST_ITEMS_MIME):
            event.setDropAction(Qt.DropAction.CopyAction)  # never move rows out of the list
            event.accept()
            self.set_drop_target(True)
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat(_LIST_ITEMS_MIME):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.set_drop_target(False)

    def dropEvent(self, event):
        self.set_drop_target(False)
        if event.mimeData().hasFormat(_LIST_ITEMS_MIME):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            self.list_items_dropped.emit()
        else:
            event.ignore()

    # ── Internals ───────────────────────────────────────────────────

    def _render_in_background(self, token: int, path: str, page: int) -> None:
        try:
            try:
                image, count = render_page(path, page)
            except Exception as e:
                self._failed.emit(token, str(e))
                return
            self._rendered.emit(token, path, page, image, count)
        except RuntimeError:
            pass  # panel was destroyed while rendering

    def _on_rendered(self, token, path, page, image, count) -> None:
        if len(self._cache) >= _CACHE_LIMIT:
            self._cache.pop(next(iter(self._cache)))
        self._cache[(path, page)] = (image, count)
        if token == self._token:
            self._show(image, count)

    def _on_failed(self, token: int, message: str) -> None:
        if token == self._token:
            self.canvas.set_message(f"미리보기를 표시할 수 없습니다\n{message}")
            self._update_nav()

    def _show(self, image: QImage, count: int) -> None:
        self._page_count = count
        self.canvas.set_image(image)
        self._update_nav()

    def _update_nav(self) -> None:
        multi = self._page_count > 1
        for widget in (self.btn_prev, self.btn_next, self.page_label):
            widget.setVisible(multi)
        if multi:
            self.page_label.setText(f"{self._page + 1} / {self._page_count}")
            self.btn_prev.setEnabled(self._page > 0)
            self.btn_next.setEnabled(self._page < self._page_count - 1)
