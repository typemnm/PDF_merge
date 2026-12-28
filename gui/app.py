"""Main window: file sidebar on the left, preview and composer on the right."""

import os
import tempfile
import threading
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QProgressBar, QPushButton, QVBoxLayout, QWidget,
)

from utils.constants import (
    APP_NAME, APP_VERSION, WINDOW_SIZE, PAGE_SIZES,
    SUPPORTED_EXTENSIONS, SUPPORTED_IMAGE_EXTENSIONS,
)
from gui.composer import Composer
from gui.file_list import FileListWidget
from gui.guide import GuideDialog
from gui.preview import PreviewPanel
from core.pdf_handler import PDFHandler, PDFError
from core.parser import parse_page_range, ParseError
from core.preset import Preset

_SIDEBAR_WIDTH = 320
_DROP_FILES_OVERLAY = ("여기에 놓으면 파일이 추가됩니다", "PDF와 이미지 파일을 놓을 수 있습니다")
_DROP_RANGE_OVERLAY = ("여기에 놓으면 범위에 추가됩니다", "끌어온 파일의 전체 페이지가 범위 입력에 들어갑니다")
_HINT = "파일명:페이지 형식으로 입력하고 + 로 이어 붙입니다. 파일명은 목록의 이름과 같아야 합니다."


def _ghost_button(text: str, tooltip: str = "") -> QPushButton:
    button = QPushButton(text)
    button.setProperty("variant", "ghost")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    if tooltip:
        button.setToolTip(tooltip)
    return button


def _label(text: str, role: str) -> QLabel:
    label = QLabel(text)
    label.setProperty("role", role)
    return label


def _unlink_all(paths) -> None:
    for path in paths:
        try:
            os.unlink(path)
        except OSError:
            pass


class MainApp(QMainWindow):
    _merge_done = Signal(str)
    _merge_failed = Signal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(*WINDOW_SIZE)
        self.setMinimumSize(900, 600)
        self.setAcceptDrops(True)

        self._merging = False
        self._autofilled_syntax: str | None = None

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_sidebar())
        layout.addWidget(self._build_main_area(), 1)
        self.setCentralWidget(root)

        self._setup_bindings()
        self._update_button_states()

    # ── Layout ──────────────────────────────────────────────────────

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(_SIDEBAR_WIDTH)

        title = QLabel(APP_NAME)
        title.setObjectName("appTitle")
        title_row = QHBoxLayout()
        title_row.addWidget(title)
        title_row.addWidget(_label(f"v{APP_VERSION}", "small"), 1, Qt.AlignmentFlag.AlignBottom)
        self.btn_guide = _ghost_button("?", "사용 가이드")
        self.btn_guide.setFixedWidth(30)
        title_row.addWidget(self.btn_guide)

        self.btn_add_file = QPushButton("+  파일 추가")
        self.btn_add_file.setToolTip("PDF 또는 이미지 추가 (Ctrl+O)")
        self.btn_add_file.setCursor(Qt.CursorShape.PointingHandCursor)

        self.count_label = _label("", "section")
        section_row = QHBoxLayout()
        section_row.setContentsMargins(6, 0, 6, 0)
        section_row.addWidget(_label("파일", "section"))
        section_row.addWidget(self.count_label, 1, Qt.AlignmentFlag.AlignRight)

        self.file_list_widget = FileListWidget()

        self.btn_up = _ghost_button("↑", "위로 이동")
        self.btn_down = _ghost_button("↓", "아래로 이동")
        self.btn_remove = _ghost_button("삭제", "선택한 파일을 목록에서 제거 (Delete)")
        self.btn_add_checked = _ghost_button("범위에 추가", "체크한 파일을 전체 페이지로 범위 입력에 추가")
        tools_row = QHBoxLayout()
        tools_row.setSpacing(2)
        for button in (self.btn_up, self.btn_down, self.btn_remove):
            tools_row.addWidget(button)
        tools_row.addStretch(1)
        tools_row.addWidget(self.btn_add_checked)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #E0DDD1;")

        self.btn_save_preset = _ghost_button("프리셋 저장")
        self.btn_load_preset = _ghost_button("프리셋 불러오기")
        self.btn_clear = _ghost_button("비우기", "파일 목록 초기화")
        footer_row = QHBoxLayout()
        footer_row.setSpacing(2)
        footer_row.addWidget(self.btn_save_preset)
        footer_row.addWidget(self.btn_load_preset)
        footer_row.addStretch(1)
        footer_row.addWidget(self.btn_clear)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 22, 16, 14)
        layout.setSpacing(10)
        layout.addLayout(title_row)
        layout.addSpacing(8)
        layout.addWidget(self.btn_add_file)
        layout.addSpacing(10)
        layout.addLayout(section_row)
        layout.addWidget(self.file_list_widget, 1)
        layout.addLayout(tools_row)
        layout.addWidget(divider)
        layout.addLayout(footer_row)
        return sidebar

    def _build_main_area(self) -> QWidget:
        area = QWidget()
        area.setObjectName("mainArea")

        self.preview_panel = PreviewPanel()
        self.composer = Composer()

        self.hint_label = _label(_HINT, "small")
        self.status_label = _label("준비", "small")
        status_row = QHBoxLayout()
        status_row.setContentsMargins(6, 0, 6, 0)
        status_row.addWidget(self.hint_label, 1)
        status_row.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 0)  # indeterminate
        self.progress_bar.hide()

        layout = QVBoxLayout(area)
        layout.setContentsMargins(28, 20, 28, 18)
        layout.setSpacing(12)
        layout.addWidget(self.preview_panel, 1)
        layout.addSpacing(4)
        layout.addWidget(self.composer)
        layout.addLayout(status_row)
        layout.addWidget(self.progress_bar)
        return area

    def _setup_bindings(self) -> None:
        QShortcut(QKeySequence("Ctrl+O"), self, self._on_add_file)
        QShortcut(QKeySequence("Ctrl+S"), self, self._on_merge)

        self.btn_add_file.clicked.connect(self._on_add_file)
        self.btn_guide.clicked.connect(self.show_guide)
        self.btn_up.clicked.connect(self.file_list_widget.move_up)
        self.btn_down.clicked.connect(self.file_list_widget.move_down)
        self.btn_remove.clicked.connect(self.file_list_widget.remove_selected)
        self.btn_add_checked.clicked.connect(self._on_add_checked_to_syntax)
        self.btn_save_preset.clicked.connect(self._on_save_preset)
        self.btn_load_preset.clicked.connect(self._on_load_preset)
        self.btn_clear.clicked.connect(self._on_clear)

        self.file_list_widget.itemSelectionChanged.connect(self._on_file_selected)
        self.file_list_widget.files_changed.connect(self._update_button_states)
        self.preview_panel.list_items_dropped.connect(self._on_add_selected_to_syntax)
        self.file_list_widget.drag_started.connect(self._on_list_drag_started)
        self.file_list_widget.drag_finished.connect(self._on_list_drag_finished)
        self.composer.entry.textEdited.connect(self._forget_autofill)
        self.file_list_widget.click_finished.connect(self._forget_autofill)
        self.composer.merge_requested.connect(self._on_merge)
        self._merge_done.connect(self._on_merge_success)
        self._merge_failed.connect(self._on_merge_error)

    # ── File handling ───────────────────────────────────────────────

    def _on_file_selected(self) -> None:
        path = self.file_list_widget.current_path()
        if path is None:
            if not self.file_list_widget.get_files():
                self.preview_panel.clear()
            return
        self.preview_panel.load(path)

        if not self.composer.get_syntax().strip():
            page_hint = "1"
            if not PDFHandler.is_image(path):
                try:
                    count = PDFHandler.get_page_count(path)
                    page_hint = f"1-{count}" if count > 1 else "1"
                except PDFError:
                    pass
            syntax = f"{Path(path).name}:{page_hint}"
            self.composer.set_syntax(syntax)
            # Remember an auto-fill caused by a mouse press that may turn into a drag
            pressing = bool(QApplication.mouseButtons() & Qt.MouseButton.LeftButton)
            self._autofilled_syntax = syntax if pressing else None

    def _on_add_file(self) -> None:
        if self._merging:
            return
        img_exts = " ".join(f"*{e}" for e in SUPPORTED_IMAGE_EXTENSIONS)
        filters = ";;".join([
            f"PDF 및 이미지 (*.pdf {img_exts})",
            "PDF 파일 (*.pdf)",
            f"이미지 파일 ({img_exts})",
            "모든 파일 (*)",
        ])
        paths, _ = QFileDialog.getOpenFileNames(self, "PDF / 이미지 파일 선택", "", filters)
        self.add_files(paths)

    def add_files(self, paths) -> None:
        """Add files to the list and select the first one added."""
        first_new = self.file_list_widget.count()
        for path in paths:
            self._add_single_file(path)
        if self.file_list_widget.count() > first_new and not self.file_list_widget.selectedItems():
            self.file_list_widget.setCurrentRow(first_new)

    def _add_single_file(self, path: str) -> bool:
        """Add one file, handling encryption. Returns True on success."""
        if PDFHandler.is_image(path):
            self.file_list_widget.add_file(path)
            return True

        name = Path(path).name
        try:
            if PDFHandler.is_encrypted(path):
                password, ok = QInputDialog.getText(
                    self, "암호화된 PDF",
                    f"'{name}'은 암호화되어 있습니다.\n비밀번호를 입력하세요:",
                    QLineEdit.EchoMode.Password,
                )
                if not ok:
                    return False
                try:
                    PDFHandler.decrypt(path, password)
                except PDFError:
                    QMessageBox.critical(self, "비밀번호 오류", f"'{name}': 비밀번호가 올바르지 않습니다.")
                    return False
        except PDFError as e:
            QMessageBox.critical(self, "파일 오류", f"파일을 열 수 없습니다:\n{name}\n\n{e}")
            return False

        self.file_list_widget.add_file(path)
        return True

    def _on_clear(self) -> None:
        if self._merging or not self.file_list_widget.get_files():
            return
        answer = QMessageBox.question(self, "초기화 확인", "파일 목록을 모두 지우겠습니까?")
        if answer == QMessageBox.StandardButton.Yes:
            self.file_list_widget.clear()
            self.composer.set_syntax("")
            self.preview_panel.clear()

    def _on_add_checked_to_syntax(self) -> None:
        files = self.file_list_widget.get_checked_files()
        if not files:
            self.status_label.setText("먼저 파일 왼쪽의 체크박스를 선택하세요")
            return
        self._append_full_ranges(files)
        self.status_label.setText("준비")

    def _on_add_selected_to_syntax(self) -> None:
        """Rows dragged from the list onto the preview: add them to the range."""
        files = self.file_list_widget.get_selected_files()
        if not files or self._merging:
            return
        # Pressing a row to drag it selects it, which may have just auto-filled
        # this very range into an empty input. Don't add it a second time.
        current = self.composer.get_syntax().strip()
        already_there = current and current == self._autofilled_syntax == self._full_ranges(files)
        self._autofilled_syntax = None
        if not already_there:
            self._append_full_ranges(files)
        self.status_label.setText("범위에 추가했습니다")

    def _on_list_drag_started(self) -> None:
        if not self._merging:
            self.preview_panel.set_drop_overlay(_DROP_RANGE_OVERLAY)

    def _on_list_drag_finished(self) -> None:
        self.preview_panel.set_drop_overlay(None)
        self.preview_panel.set_drop_target(False)

    def _forget_autofill(self, _text: str = "") -> None:
        self._autofilled_syntax = None

    @staticmethod
    def _full_ranges(files) -> str:
        return " + ".join(f"{name}:{f'1-{n}' if n > 1 else '1'}" for name, n in files)

    def _append_full_ranges(self, files) -> None:
        """Append each (filename, page_count) to the syntax as its full page range."""
        addition = self._full_ranges(files)
        current = self.composer.get_syntax().strip()
        self.composer.set_syntax(f"{current} + {addition}" if current else addition)

    # ── Drag and drop from the OS ───────────────────────────────────

    @staticmethod
    def _droppable_paths(mime) -> list[str]:
        allowed = set(SUPPORTED_EXTENSIONS) | set(SUPPORTED_IMAGE_EXTENSIONS)
        return [
            url.toLocalFile() for url in mime.urls()
            if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in allowed
        ]

    def dragEnterEvent(self, event):
        if not self._merging and self._droppable_paths(event.mimeData()):
            event.acceptProposedAction()
            self._set_drop_hint(True)

    def dragLeaveEvent(self, event):
        self._set_drop_hint(False)

    def dragMoveEvent(self, event):
        if not self._merging and self._droppable_paths(event.mimeData()):
            event.acceptProposedAction()

    def dropEvent(self, event):
        self._set_drop_hint(False)
        paths = self._droppable_paths(event.mimeData())
        if paths:
            event.acceptProposedAction()
            self.add_files(paths)

    # ── Merge ───────────────────────────────────────────────────────

    def _on_merge(self) -> None:
        if self._merging:
            return

        file_list = self.file_list_widget.get_files()
        if not file_list:
            QMessageBox.warning(self, "경고", "파일을 먼저 추가하세요.")
            return

        syntax = self.composer.get_syntax().strip()
        if not syntax:
            QMessageBox.warning(self, "경고", "페이지 범위를 입력하세요.\n예: doc.pdf:1-5")
            return

        try:
            parsed = parse_page_range(syntax)
        except ParseError as e:
            QMessageBox.critical(self, "문법 오류", f"페이지 범위 문법 오류:\n{e}")
            return

        sources = self._resolve_sources(parsed, file_list)
        if sources is None:
            return

        output_path, _ = QFileDialog.getSaveFileName(
            self, "저장 위치 선택", "merged.pdf", "PDF 파일 (*.pdf)"
        )
        if not output_path:
            return
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        page_size_key = self.composer.page_size_key()
        converted = self._convert_images(sources, page_size_key)
        if converted is None:
            return
        resolved_sources, temp_files = converted
        self._run_merge_async(resolved_sources, output_path, temp_files, page_size_key)

    def _resolve_sources(self, parsed, file_list):
        """Map parsed filenames to full paths. Returns None after reporting an error."""
        name_to_path = {Path(p).name: p for p in file_list}
        sources = []
        for filename, pages in parsed:
            if filename in name_to_path:
                full_path = name_to_path[filename]
            elif Path(filename).exists():
                full_path = str(Path(filename).resolve())
            else:
                QMessageBox.critical(
                    self, "파일 오류",
                    f"'{filename}' 파일을 찾을 수 없습니다.\n\n"
                    "파일 목록에 추가했는지 확인하고,\n"
                    "문법의 파일명이 목록의 파일명과 일치하는지 확인하세요.",
                )
                return None
            sources.append((full_path, pages))
        return sources

    @staticmethod
    def _image_target_size(sources, page_size_key):
        """Page size (in points) that image pages should be fitted to, if any."""
        if page_size_key == "first":
            for file_path, pages in sources:
                if not PDFHandler.is_image(file_path):
                    try:
                        from pypdf import PdfReader
                        box = PdfReader(file_path).pages[pages[0] - 1].mediabox
                        return float(box.width), float(box.height)
                    except Exception:
                        return None
            return None
        return PAGE_SIZES.get(page_size_key)

    def _convert_images(self, sources, page_size_key):
        """
        Convert image sources to temporary single-page PDFs.
        Returns (sources, temp_files), or None after reporting an error.
        """
        target_size = self._image_target_size(sources, page_size_key)
        temp_files = []
        resolved = []
        for file_path, pages in sources:
            if not PDFHandler.is_image(file_path):
                resolved.append((file_path, pages))
                continue
            tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
            tmp.close()
            temp_files.append(tmp.name)
            try:
                PDFHandler.image_to_pdf(file_path, tmp.name, target_size=target_size)
            except PDFError as e:
                _unlink_all(temp_files)
                QMessageBox.critical(
                    self, "변환 오류", f"이미지 변환 실패:\n{Path(file_path).name}\n\n{e}"
                )
                return None
            resolved.append((tmp.name, [1]))
        return resolved, temp_files

    def _run_merge_async(self, sources, output_path, temp_files=None, page_size=None) -> None:
        self._set_merging(True)
        self.status_label.setText("병합 중…")

        def do_merge():
            try:
                PDFHandler.merge_pdfs(sources, output_path, page_size=page_size)
                self._merge_done.emit(output_path)
            except PDFError as e:
                self._merge_failed.emit(str(e))
            except Exception as e:
                self._merge_failed.emit(f"예기치 않은 오류: {e}")
            finally:
                _unlink_all(temp_files or [])

        threading.Thread(target=do_merge, daemon=True).start()

    def _on_merge_success(self, output_path: str) -> None:
        self._set_merging(False)
        self.status_label.setText("완료")
        QMessageBox.information(
            self, "병합 완료", f"PDF 병합이 완료되었습니다!\n\n저장 위치:\n{output_path}"
        )
        self.status_label.setText("준비")

    def _on_merge_error(self, error_msg: str) -> None:
        self._set_merging(False)
        self.status_label.setText("오류 발생")
        QMessageBox.critical(
            self, "병합 오류", f"PDF 병합 중 오류가 발생했습니다:\n\n{error_msg}"
        )
        self.status_label.setText("준비")

    # ── Presets ─────────────────────────────────────────────────────

    def _on_save_preset(self) -> None:
        if self._merging:
            return
        file_list = self.file_list_widget.get_files()
        if not file_list:
            QMessageBox.warning(self, "경고", "저장할 파일이 없습니다.")
            return

        preset_path, _ = QFileDialog.getSaveFileName(self, "프리셋 저장", "", "JSON 파일 (*.json)")
        if not preset_path:
            return
        if not preset_path.lower().endswith(".json"):
            preset_path += ".json"

        files = [{"path": p, "pages": ""} for p in file_list]
        try:
            Preset.save(preset_path, files, self.composer.get_syntax().strip())
            self.status_label.setText("프리셋을 저장했습니다")
        except Exception as e:
            QMessageBox.critical(self, "오류", f"프리셋 저장 실패:\n{e}")

    def _on_load_preset(self) -> None:
        if self._merging:
            return
        preset_path, _ = QFileDialog.getOpenFileName(self, "프리셋 불러오기", "", "JSON 파일 (*.json)")
        if preset_path:
            self.load_preset(preset_path)

    def load_preset(self, preset_path: str) -> None:
        try:
            data = Preset.load(preset_path)
        except FileNotFoundError:
            QMessageBox.critical(self, "오류", "프리셋 파일을 찾을 수 없습니다.")
            return
        except Exception as e:
            QMessageBox.critical(self, "오류", f"프리셋 불러오기 실패:\n{e}")
            return

        self.file_list_widget.clear()
        self.preview_panel.clear()
        # Set the syntax first so selecting a file does not auto-fill over it
        self.composer.set_syntax(data.get("syntax") or "")

        paths = [info["path"] for info in data["files"]]
        missing = [p for p in paths if not Path(p).exists()]
        self.add_files([p for p in paths if Path(p).exists()])

        if missing:
            QMessageBox.warning(
                self, "파일 없음", "다음 파일을 찾을 수 없습니다:\n\n" + "\n".join(missing)
            )

    # ── Helpers ─────────────────────────────────────────────────────

    def _set_drop_hint(self, active: bool) -> None:
        """Feedback while files from the OS are dragged over the window."""
        self.preview_panel.set_drop_target(active)
        self.preview_panel.set_drop_overlay(_DROP_FILES_OVERLAY if active else None)

    def show_guide(self) -> None:
        GuideDialog(self).exec()

    def _set_merging(self, merging: bool) -> None:
        self._merging = merging
        self.progress_bar.setVisible(merging)
        self.composer.set_busy(merging)
        self._update_button_states()

    def _update_button_states(self) -> None:
        count = self.file_list_widget.count()
        has_files = count > 0
        idle = not self._merging
        self.count_label.setText(f"{count}개" if has_files else "")
        self.composer.set_can_merge(has_files)
        self.btn_add_file.setEnabled(idle)
        self.btn_load_preset.setEnabled(idle)
        self.btn_save_preset.setEnabled(has_files and idle)
        self.btn_clear.setEnabled(has_files and idle)
        for button in (self.btn_up, self.btn_down, self.btn_remove, self.btn_add_checked):
            button.setEnabled(has_files and idle)
