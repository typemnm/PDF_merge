"""GUI tests. Run headless (QT_QPA_PLATFORM=offscreen is set in conftest)."""

import json

import pytest
from pypdf import PdfReader
from PySide6.QtCore import QMimeData, QPointF, QSettings, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDragLeaveEvent, QDropEvent
from PySide6.QtWidgets import QMessageBox

from gui.app import MainApp
from gui.composer import Composer
from gui import guide
from gui.file_list import FileListWidget, PAGES_ROLE
from gui.preview import render_page


def _names(widget):
    return [p.rsplit("/", 1)[-1].rsplit("\\", 1)[-1] for p in widget.get_files()]


# ── File list ───────────────────────────────────────────────────────

@pytest.fixture
def file_list(qapp, fixtures, wait_until):
    widget = FileListWidget()
    for name in ("sample.pdf", "test1.pdf", "test2.pdf"):
        widget.add_file(str(fixtures / name))
    wait_until(lambda: all(widget.item(i).data(PAGES_ROLE) is not None for i in range(3)))
    return widget


def test_file_list_loads_page_counts(file_list):
    assert _names(file_list) == ["sample.pdf", "test1.pdf", "test2.pdf"]
    assert [file_list.item(i).data(PAGES_ROLE) for i in range(3)] == [3, 1, 1]


def test_file_list_empty(qapp):
    widget = FileListWidget()
    assert widget.get_files() == []
    assert widget.get_checked_files() == []
    assert widget.current_path() is None
    widget.move_up()
    widget.remove_selected()


def test_file_list_unreadable_file_is_flagged(qapp, tmp_path, wait_until):
    bad = tmp_path / "broken.pdf"
    bad.write_bytes(b"not a pdf")
    widget = FileListWidget()
    widget.add_file(str(bad))
    wait_until(lambda: widget.item(0).data(PAGES_ROLE) is not None)
    assert widget.item(0).data(PAGES_ROLE) == 0


def test_file_list_reorder(file_list):
    file_list.item(2).setSelected(True)
    file_list.move_up()
    assert _names(file_list) == ["sample.pdf", "test2.pdf", "test1.pdf"]
    file_list.move_up()
    file_list.move_up()  # already at the top: no change
    assert _names(file_list) == ["test2.pdf", "sample.pdf", "test1.pdf"]
    file_list.move_down()
    assert _names(file_list) == ["sample.pdf", "test2.pdf", "test1.pdf"]


def test_file_list_move_multiple_at_edge_keeps_order(file_list):
    file_list.item(0).setSelected(True)
    file_list.item(1).setSelected(True)
    file_list.move_up()
    assert _names(file_list) == ["sample.pdf", "test1.pdf", "test2.pdf"]


def test_file_list_remove_and_checked(file_list):
    file_list.item(0).setCheckState(Qt.CheckState.Checked)
    file_list.item(2).setCheckState(Qt.CheckState.Checked)
    assert file_list.get_checked_files() == [("sample.pdf", 3), ("test2.pdf", 1)]
    file_list.item(0).setSelected(True)
    file_list.remove_selected()
    assert _names(file_list) == ["test1.pdf", "test2.pdf"]
    assert file_list.get_checked_files() == [("test2.pdf", 1)]


# ── Composer ────────────────────────────────────────────────────────

def test_composer_valid_syntax(qapp):
    composer = Composer()
    composer.set_syntax("doc.pdf:1-5,7")
    assert composer.validate() is True
    assert composer.status_label.text().startswith("✓")
    assert composer.property("state") != "error"


@pytest.mark.parametrize("syntax", ["doc.pdf:abc", "doc.pdf:1-", "doc.pdf", "doc.pdf:5-1"])
def test_composer_invalid_syntax(qapp, syntax):
    composer = Composer()
    composer.set_syntax(syntax)
    assert composer.validate() is False
    assert composer.status_label.text().startswith("✗")
    assert composer.property("state") == "error"


def test_composer_empty_syntax_is_not_an_error(qapp):
    composer = Composer()
    composer.set_syntax("doc.pdf:abc")
    composer.set_syntax("   ")
    assert composer.validate() is False
    assert composer.status_label.text() == ""
    assert composer.property("state") != "error"


def test_composer_merge_button_follows_state(qapp):
    composer = Composer()
    assert not composer.btn_merge.isEnabled()
    composer.set_can_merge(True)
    assert composer.btn_merge.isEnabled()
    composer.set_busy(True)
    assert not composer.btn_merge.isEnabled()


def test_composer_page_size_menu(qapp):
    composer = Composer()
    assert composer.page_size_key() == "keep"
    actions = composer.size_button.menu().actions()
    next(a for a in actions if a.text().startswith("A4")).trigger()
    assert composer.page_size_key() == "A4"
    assert "A4" in composer.size_button.text()


# ── Preview ─────────────────────────────────────────────────────────

def test_render_page(fixtures):
    image, count = render_page(str(fixtures / "sample.pdf"), 0)
    assert count == 3
    assert not image.isNull()


def test_render_page_out_of_range(fixtures):
    with pytest.raises(IndexError):
        render_page(str(fixtures / "sample.pdf"), 99)


def test_render_page_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        render_page(str(tmp_path / "nope.pdf"), 0)


# ── Main window ─────────────────────────────────────────────────────

@pytest.fixture
def window(qapp, fixtures, wait_until):
    win = MainApp()
    win.show()
    win.add_files([str(fixtures / "sample.pdf"), str(fixtures / "test1.pdf")])
    wait_until(win.preview_panel.has_image)
    yield win
    win.close()


def test_window_starts_empty(qapp):
    win = MainApp()
    assert not win.composer.btn_merge.isEnabled()
    assert not win.btn_clear.isEnabled()
    assert win.btn_add_file.isEnabled()


def test_adding_files_selects_first_and_autofills(window):
    assert window.file_list_widget.current_path().endswith("sample.pdf")
    assert window.composer.get_syntax() == "sample.pdf:1-3"
    assert window.count_label.text() == "2개"
    assert window.composer.btn_merge.isEnabled()


def test_preview_navigation(window, wait_until):
    panel = window.preview_panel
    assert panel.page_label.text() == "1 / 3"
    assert not panel.btn_prev.isEnabled()
    panel.btn_next.click()
    wait_until(lambda: panel.page_label.text() == "2 / 3" and panel.has_image())
    panel.show_page(99)  # out of range: ignored
    assert panel.page_label.text() == "2 / 3"


def test_add_checked_to_syntax(window):
    window.file_list_widget.item(1).setCheckState(Qt.CheckState.Checked)
    window.btn_add_checked.click()
    assert window.composer.get_syntax() == "sample.pdf:1-3 + test1.pdf:1"


def test_add_checked_with_nothing_checked_leaves_syntax(window):
    window.btn_add_checked.click()
    assert window.composer.get_syntax() == "sample.pdf:1-3"


def test_resolve_sources_unknown_file_reports_error(window, monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: shown.append(a[1]))
    assert window._resolve_sources([("missing.pdf", [1])], window.file_list_widget.get_files()) is None
    assert shown == ["파일 오류"]


def test_merge_writes_selected_pages(window, tmp_path, monkeypatch, wait_until):
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    files = window.file_list_widget.get_files()
    sources = window._resolve_sources([("sample.pdf", [1, 3]), ("test1.pdf", [1])], files)
    output = tmp_path / "merged.pdf"

    window._run_merge_async(sources, str(output), [], "keep")
    assert not window.composer.btn_merge.isEnabled()
    wait_until(lambda: not window._merging)

    assert len(PdfReader(str(output)).pages) == 3
    assert window.composer.btn_merge.isEnabled()
    assert window.progress_bar.isHidden()


def test_merge_failure_is_reported(window, tmp_path, monkeypatch, wait_until):
    shown = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: shown.append(a[1]))
    window._run_merge_async([(str(tmp_path / "gone.pdf"), [1])], str(tmp_path / "out.pdf"))
    wait_until(lambda: not window._merging)
    assert shown == ["병합 오류"]


def test_drop_accepts_only_supported_files(window, fixtures):
    mime = QMimeData()
    mime.setUrls([
        QUrl.fromLocalFile(str(fixtures / "test2.pdf")),
        QUrl.fromLocalFile("/tmp/notes.txt"),
        QUrl("https://example.com/a.pdf"),
    ])
    assert window._droppable_paths(mime) == [str(fixtures / "test2.pdf")]


def _drag_args(mime):
    return (QPointF(5, 5).toPoint(), Qt.DropAction.CopyAction, mime,
            Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)


def _file_mime(*paths):
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(str(p)) for p in paths])
    return mime


@pytest.mark.parametrize("area", ["file_list", "preview", "input", "window"])
def test_files_can_be_dropped_anywhere_in_the_window(window, fixtures, qapp, area):
    target = {
        "file_list": window.file_list_widget.viewport(),
        "preview": window.preview_panel.canvas,
        "input": window.composer.entry,
        "window": window,
    }[area]
    mime = _file_mime(fixtures / "test2.pdf")
    syntax_before = window.composer.get_syntax()

    enter = QDragEnterEvent(*_drag_args(mime))
    enter.ignore()
    qapp.sendEvent(target, enter)
    assert enter.isAccepted()
    assert window.preview_panel._well.property("dropTarget") is True

    qapp.sendEvent(window, QDropEvent(QPointF(5, 5), *_drag_args(mime)[1:]))
    assert _names(window.file_list_widget) == ["sample.pdf", "test1.pdf", "test2.pdf"]
    assert window.composer.get_syntax() == syntax_before
    assert window.preview_panel._well.property("dropTarget") is False


def test_drag_of_unsupported_file_is_rejected(window, tmp_path, qapp):
    notes = tmp_path / "notes.txt"
    notes.write_text("x")
    mime = _file_mime(notes)  # keep a reference: the event does not own it
    enter = QDragEnterEvent(*_drag_args(mime))
    enter.ignore()
    qapp.sendEvent(window, enter)
    assert not enter.isAccepted()
    assert not window.preview_panel._well.property("dropTarget")


def test_drag_leave_clears_highlight(window, fixtures, qapp):
    mime = _file_mime(fixtures / "test2.pdf")
    qapp.sendEvent(window, QDragEnterEvent(*_drag_args(mime)))
    assert window.preview_panel._well.property("dropTarget") is True
    qapp.sendEvent(window, QDragLeaveEvent())
    assert window.preview_panel._well.property("dropTarget") is False
    assert window.file_list_widget.count() == 2


def test_drop_is_ignored_while_merging(window, fixtures, qapp):
    window._merging = True
    mime = _file_mime(fixtures / "test2.pdf")
    enter = QDragEnterEvent(*_drag_args(mime))
    enter.ignore()
    qapp.sendEvent(window, enter)
    window._merging = False
    assert not enter.isAccepted()


def _list_rows_mime(window):
    """The mime data Qt creates when the selected list rows are dragged."""
    widget = window.file_list_widget
    return widget.model().mimeData(widget.selectedIndexes())


def _drop_rows_on_preview(window, qapp, mime):
    """A drop is only delivered to the widget that accepted the preceding drag-enter."""
    qapp.sendEvent(window.preview_panel.canvas, QDragEnterEvent(*_drag_args(mime)))
    qapp.sendEvent(window.preview_panel, QDropEvent(QPointF(5, 5), *_drag_args(mime)[1:]))


def test_dragging_list_row_onto_preview_appends_its_range(window, qapp):
    widget = window.file_list_widget
    widget.clearSelection()
    widget.item(1).setSelected(True)        # test1.pdf, 1 page
    mime = _list_rows_mime(window)

    enter = QDragEnterEvent(*_drag_args(mime))
    enter.ignore()
    qapp.sendEvent(window.preview_panel.canvas, enter)
    assert enter.isAccepted()
    assert enter.dropAction() == Qt.DropAction.CopyAction
    assert window.preview_panel._well.property("dropTarget") is True

    qapp.sendEvent(window.preview_panel, QDropEvent(QPointF(5, 5), *_drag_args(mime)[1:]))

    assert window.composer.get_syntax() == "sample.pdf:1-3 + test1.pdf:1"
    assert _names(widget) == ["sample.pdf", "test1.pdf"]     # nothing moved or removed
    assert window.preview_panel._well.property("dropTarget") is False


def test_dragging_several_list_rows_appends_them_in_list_order(window, qapp):
    window.file_list_widget.item(1).setSelected(True)
    window.file_list_widget.item(0).setSelected(True)
    window.composer.set_syntax("")
    mime = _list_rows_mime(window)
    _drop_rows_on_preview(window, qapp, mime)
    assert window.composer.get_syntax() == "sample.pdf:1-3 + test1.pdf:1"


def test_drop_does_not_duplicate_range_autofilled_by_the_drag_press(window, qapp):
    # Pressing the row to start the drag selected it and auto-filled the empty input
    window._autofilled_syntax = "sample.pdf:1-3"
    mime = _list_rows_mime(window)
    drop = lambda: _drop_rows_on_preview(window, qapp, mime)

    drop()
    assert window.composer.get_syntax() == "sample.pdf:1-3"
    drop()  # a deliberate second drag does add it again
    assert window.composer.get_syntax() == "sample.pdf:1-3 + sample.pdf:1-3"


def test_typing_forgets_the_autofill(window):
    window._autofilled_syntax = "sample.pdf:1-3"
    window.composer.entry.textEdited.emit("sample.pdf:1-3")
    assert window._autofilled_syntax is None


def test_dragging_from_list_dims_preview_until_released(window, monkeypatch):
    from PySide6.QtWidgets import QListWidget
    during = []
    monkeypatch.setattr(QListWidget, "startDrag",
                        lambda self, actions: during.append(window.preview_panel.drop_overlay()))

    assert window.preview_panel.drop_overlay() is None
    window.file_list_widget.startDrag(Qt.DropAction.MoveAction)

    assert during[0] is not None and "범위" in during[0][0]
    assert window.preview_panel.drop_overlay() is None
    assert not window.preview_panel._well.property("dropTarget")


def test_os_file_drag_dims_preview_with_file_message(window, fixtures, qapp):
    mime = _file_mime(fixtures / "test2.pdf")
    qapp.sendEvent(window, QDragEnterEvent(*_drag_args(mime)))
    assert "파일" in window.preview_panel.drop_overlay()[0]
    qapp.sendEvent(window, QDragLeaveEvent())
    assert window.preview_panel.drop_overlay() is None


def test_list_row_drop_is_ignored_while_merging(window, qapp):
    window._merging = True
    mime = _list_rows_mime(window)
    _drop_rows_on_preview(window, qapp, mime)
    window._merging = False
    assert window.composer.get_syntax() == "sample.pdf:1-3"


def test_os_file_dropped_on_preview_is_added_as_file_not_range(window, fixtures, qapp):
    mime = _file_mime(fixtures / "test2.pdf")
    enter = QDragEnterEvent(*_drag_args(mime))
    enter.ignore()
    qapp.sendEvent(window.preview_panel.canvas, enter)
    assert enter.isAccepted()
    qapp.sendEvent(window, QDropEvent(QPointF(5, 5), *_drag_args(mime)[1:]))
    assert _names(window.file_list_widget) == ["sample.pdf", "test1.pdf", "test2.pdf"]
    assert window.composer.get_syntax() == "sample.pdf:1-3"


def test_get_selected_files(file_list):
    assert file_list.get_selected_files() == []
    file_list.item(2).setSelected(True)
    file_list.item(0).setSelected(True)
    assert file_list.get_selected_files() == [("sample.pdf", 3), ("test2.pdf", 1)]


def test_load_preset_restores_files_and_syntax(window, fixtures, tmp_path, monkeypatch):
    warned = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warned.append(a[2]))
    preset = tmp_path / "preset.json"
    preset.write_text(json.dumps({
        "version": "1.0",
        "files": [
            {"path": str(fixtures / "test2.pdf"), "pages": ""},
            {"path": str(tmp_path / "missing.pdf"), "pages": ""},
        ],
        "syntax": "test2.pdf:1",
    }), encoding="utf-8")

    window.load_preset(str(preset))

    assert _names(window.file_list_widget) == ["test2.pdf"]
    assert window.composer.get_syntax() == "test2.pdf:1"
    assert len(warned) == 1 and "missing.pdf" in warned[0]


# ── Usage guide ─────────────────────────────────────────────────────

def test_guide_is_first_run_until_marked_seen(tmp_path):
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    assert guide.is_first_run(settings) is True
    guide.mark_seen(settings)
    assert guide.is_first_run(settings) is False
    reopened = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    assert guide.is_first_run(reopened) is False


def test_guide_dialog_lists_every_step_and_closes(qapp):
    dialog = guide.GuideDialog()
    text = " ".join(label.text() for label in dialog.findChildren(guide.QLabel))
    for title, _, example in guide._STEPS:
        assert title in text
        if example:
            assert example in text
    dialog.btn_close.click()
    assert dialog.result() == guide.QDialog.DialogCode.Accepted


def test_guide_button_opens_guide(window, monkeypatch):
    opened = []
    monkeypatch.setattr(guide.GuideDialog, "exec", lambda self: opened.append(self))
    window.btn_guide.click()
    assert len(opened) == 1


# ── App icon ────────────────────────────────────────────────────────

def test_app_icon_is_bundled_and_loadable(qapp):
    from PySide6.QtGui import QPixmap
    import main

    path = main.resource_path("assets/icon.png")
    pixmap = QPixmap(path)
    assert not pixmap.isNull()
    assert pixmap.width() == pixmap.height() == 256
