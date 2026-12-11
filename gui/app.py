import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import threading
from pathlib import Path

from utils.constants import APP_NAME, APP_VERSION, WINDOW_SIZE, SUPPORTED_IMAGE_EXTENSIONS
from gui.file_list import FileListWidget
from gui.preview import PreviewPanel
from gui.syntax_input import SyntaxInput
from gui.theme import apply_theme
from core.pdf_handler import PDFHandler, PDFError
from core.parser import parse_page_range, ParseError
from core.preset import Preset


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_SIZE[0]}x{WINDOW_SIZE[1]}")
        self.minsize(800, 600)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._merging = False

        apply_theme(self)
        self._create_widgets()
        self._setup_bindings()
        self._update_button_states()

    def _create_widgets(self):
        # --- Toolbar ---
        self.toolbar_frame = ttk.Frame(self)
        self.toolbar_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 8))

        self.title_label = ttk.Label(self.toolbar_frame, text=APP_NAME, style="Title.TLabel")
        self.title_label.pack(side="left")
        self.version_label = ttk.Label(
            self.toolbar_frame, text=f"v{APP_VERSION}", style="Muted.TLabel"
        )
        self.version_label.pack(side="left", padx=(8, 20), pady=(6, 0))

        self.btn_add_file = ttk.Button(
            self.toolbar_frame, text="파일 추가 (Ctrl+O)", command=self._on_add_file
        )
        self.btn_add_file.pack(side="left", padx=5)

        self.btn_save_preset = ttk.Button(
            self.toolbar_frame, text="프리셋 저장", command=self._on_save_preset
        )
        self.btn_save_preset.pack(side="left", padx=5)

        self.btn_load_preset = ttk.Button(
            self.toolbar_frame, text="프리셋 로드", command=self._on_load_preset
        )
        self.btn_load_preset.pack(side="left", padx=5)

        self.btn_clear = ttk.Button(
            self.toolbar_frame, text="목록 초기화", command=self._on_clear
        )
        self.btn_clear.pack(side="left", padx=5)

        # --- Main paned area ---
        self.paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned_window.grid(row=1, column=0, sticky="nsew", padx=20, pady=8)

        self.left_panel = ttk.LabelFrame(self.paned_window, text="파일 목록")
        self.file_list_widget = FileListWidget(self.left_panel, on_add_checked=self._on_add_checked_to_syntax)
        self.file_list_widget.pack(fill="both", expand=True, padx=12, pady=12)

        self.right_panel = ttk.LabelFrame(self.paned_window, text="미리보기")
        self.preview_panel = PreviewPanel(self.right_panel)
        self.preview_panel.pack(fill="both", expand=True, padx=12, pady=12)

        self.paned_window.add(self.left_panel, weight=3)
        self.paned_window.add(self.right_panel, weight=7)

        # --- Syntax input area ---
        self.input_frame = ttk.LabelFrame(self, text="페이지 범위 입력")
        self.input_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=8)
        self.input_frame.columnconfigure(0, weight=1)

        self.syntax_input = SyntaxInput(self.input_frame)
        self.syntax_input.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))

        hint_text = "예시: doc.pdf:1-5,7 + other.pdf:3-10   (파일명은 파일 목록의 이름과 일치해야 합니다)"
        self.hint_label = ttk.Label(self.input_frame, text=hint_text, style="Muted.TLabel")
        self.hint_label.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

        # --- Page size selector ---
        size_row = ttk.Frame(self.input_frame)
        size_row.grid(row=2, column=0, sticky="w", padx=12, pady=(0, 12))

        ttk.Label(size_row, text="병합 페이지 크기:").pack(side="left")

        self._size_options = [
            ("크기 유지 (원본 그대로)", "keep"),
            ("A4  (210×297 mm)", "A4"),
            ("A3  (297×420 mm)", "A3"),
            ("A5  (148×210 mm)", "A5"),
            ("Letter  (216×279 mm)", "Letter"),
            ("Legal  (216×356 mm)", "Legal"),
            ("첫 페이지 크기에 맞춤", "first"),
        ]
        self._size_key_of = {label: key for label, key in self._size_options}

        self._page_size_var = tk.StringVar(value=self._size_options[0][0])
        self.page_size_combo = ttk.Combobox(
            size_row,
            textvariable=self._page_size_var,
            values=[label for label, _ in self._size_options],
            state="readonly",
            width=26,
        )
        self.page_size_combo.pack(side="left", padx=8)

        # --- Action bar ---
        self.action_frame = ttk.Frame(self)
        self.action_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(8, 18))

        self.btn_merge = ttk.Button(
            self.action_frame, text="병합하기 (Ctrl+S)", command=self._on_merge,
            style="Accent.TButton",
        )
        self.btn_merge.pack(side="left")

        self.status_label = ttk.Label(self.action_frame, text="준비", style="Muted.TLabel")
        self.status_label.pack(side="left", padx=14)

        self.progress_bar = ttk.Progressbar(
            self.action_frame, orient="horizontal", mode="determinate", length=200
        )
        self.progress_bar.pack(side="right", fill="x", expand=True, padx=5)

    def _setup_bindings(self):
        self.bind("<Control-o>", lambda e: self._on_add_file())
        self.bind("<Control-O>", lambda e: self._on_add_file())
        self.bind("<Control-s>", lambda e: self._on_merge())
        self.bind("<Control-S>", lambda e: self._on_merge())

        self.file_list_widget.tree.bind("<<TreeviewSelect>>", self._on_file_selected)

    # ── Event handlers ──────────────────────────────────────────────

    def _on_file_selected(self, event=None):
        selected = self.file_list_widget.tree.selection()
        if not selected:
            return
        item_id = selected[0]
        path = self.file_list_widget._paths.get(item_id)
        if path:
            if PDFHandler.is_image(path):
                self.preview_panel.load_image(path)
            else:
                self.preview_panel.load_pdf(path)
            # Auto-fill syntax if empty
            if not self.syntax_input.get_syntax().strip():
                filename = Path(path).name
                if PDFHandler.is_image(path):
                    page_hint = "1"
                else:
                    try:
                        count = PDFHandler.get_page_count(path)
                        page_hint = f"1-{count}"
                    except PDFError:
                        page_hint = "1"
                self.syntax_input.set_syntax(f"{filename}:{page_hint}")
        self._update_button_states()

    def _on_add_file(self):
        if self._merging:
            return
        img_exts = " ".join(f"*{e}" for e in SUPPORTED_IMAGE_EXTENSIONS)
        paths = filedialog.askopenfilenames(
            title="PDF / 이미지 파일 선택",
            filetypes=[
                ("PDF 및 이미지", f"*.pdf {img_exts}"),
                ("PDF 파일", "*.pdf"),
                ("이미지 파일", img_exts),
                ("모든 파일", "*.*"),
            ],
        )
        for path in paths:
            self._add_single_file(path)
        self._update_button_states()

    def _add_single_file(self, path: str) -> bool:
        """Add one file, handling encryption. Returns True on success."""
        # Images skip PDF-specific checks
        if PDFHandler.is_image(path):
            self.file_list_widget.add_file(path)
            return True

        try:
            if PDFHandler.is_encrypted(path):
                password = simpledialog.askstring(
                    "암호화된 PDF",
                    f"'{Path(path).name}'은 암호화되어 있습니다.\n비밀번호를 입력하세요:",
                    show="*",
                )
                if password is None:
                    return False
                try:
                    PDFHandler.decrypt(path, password)
                except PDFError:
                    messagebox.showerror(
                        "비밀번호 오류",
                        f"'{Path(path).name}': 비밀번호가 올바르지 않습니다.",
                    )
                    return False
        except PDFError as e:
            messagebox.showerror(
                "파일 오류",
                f"파일을 열 수 없습니다:\n{Path(path).name}\n\n{e}",
            )
            return False

        self.file_list_widget.add_file(path)
        return True

    def _on_clear(self):
        if self._merging:
            return
        if not self.file_list_widget.get_files():
            return
        if messagebox.askyesno("초기화 확인", "파일 목록을 모두 지우겠습니까?"):
            self.file_list_widget.clear()
            self.syntax_input.set_syntax("")
            self._update_button_states()

    def _on_merge(self):
        if self._merging:
            return

        file_list = self.file_list_widget.get_files()
        if not file_list:
            messagebox.showwarning("경고", "파일을 먼저 추가하세요.")
            return

        syntax = self.syntax_input.get_syntax().strip()
        if not syntax:
            messagebox.showwarning("경고", "페이지 범위를 입력하세요.\n예: doc.pdf:1-5")
            return

        if not self.syntax_input.validate():
            messagebox.showerror(
                "문법 오류",
                "페이지 범위 문법이 올바르지 않습니다.\n입력창 아래 오류 메시지를 확인하세요.",
            )
            return

        try:
            parsed = parse_page_range(syntax)
        except ParseError as e:
            messagebox.showerror("문법 오류", f"페이지 범위 문법 오류:\n{e}")
            return

        # Map filenames to full paths
        name_to_path = {Path(p).name: p for p in file_list}
        sources = []
        for filename, pages in parsed:
            if filename in name_to_path:
                full_path = name_to_path[filename]
            elif Path(filename).exists():
                full_path = str(Path(filename).resolve())
            else:
                messagebox.showerror(
                    "파일 오류",
                    f"'{filename}' 파일을 찾을 수 없습니다.\n\n"
                    f"파일 목록에 추가했는지 확인하고,\n"
                    f"문법의 파일명이 목록의 파일명과 일치하는지 확인하세요.",
                )
                return
            sources.append((full_path, pages))

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF 파일", "*.pdf")],
            title="저장 위치 선택",
            initialfile="merged.pdf",
        )
        if not output_path:
            return

        # Resolve selected page size
        from utils.constants import PAGE_SIZES
        import tempfile, os
        size_label = self._page_size_var.get()
        page_size_key = self._size_key_of.get(size_label, "keep")

        # Determine image target_size for image_to_pdf
        img_target_size = None
        if page_size_key not in (None, "keep", "first"):
            img_target_size = PAGE_SIZES.get(page_size_key)
        elif page_size_key == "first":
            # Find first non-image source to get its page size
            for fp, pg in sources:
                if not PDFHandler.is_image(fp):
                    try:
                        from pypdf import PdfReader
                        r = PdfReader(fp)
                        p0 = r.pages[pg[0] - 1]
                        img_target_size = (float(p0.mediabox.width), float(p0.mediabox.height))
                    except Exception:
                        pass
                    break

        # Convert image sources to temp PDFs
        temp_files = []
        resolved_sources = []
        for file_path, pages in sources:
            if PDFHandler.is_image(file_path):
                tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
                tmp.close()
                try:
                    PDFHandler.image_to_pdf(file_path, tmp.name, target_size=img_target_size)
                except PDFError as e:
                    for t in temp_files:
                        try: os.unlink(t)
                        except OSError: pass
                    messagebox.showerror("변환 오류", f"이미지 변환 실패:\n{Path(file_path).name}\n\n{e}")
                    return
                temp_files.append(tmp.name)
                resolved_sources.append((tmp.name, [1]))
            else:
                resolved_sources.append((file_path, pages))

        self._run_merge_async(resolved_sources, output_path, temp_files, page_size_key)

    def _run_merge_async(self, sources, output_path, temp_files=None, page_size=None):
        import os
        self._merging = True
        self._set_controls_enabled(False)
        self.progress_bar.config(mode="indeterminate")
        self.progress_bar.start(10)
        self.status_label.config(text="병합 중...")

        def do_merge():
            try:
                PDFHandler.merge_pdfs(sources, output_path, page_size=page_size)
                self.after(0, self._on_merge_success, output_path)
            except PDFError as e:
                self.after(0, self._on_merge_error, str(e))
            except Exception as e:
                self.after(0, self._on_merge_error, f"예기치 않은 오류: {e}")
            finally:
                for t in (temp_files or []):
                    try: os.unlink(t)
                    except OSError: pass

        threading.Thread(target=do_merge, daemon=True).start()

    def _on_merge_success(self, output_path):
        self._merging = False
        self.progress_bar.stop()
        self.progress_bar.config(mode="determinate", value=100)
        self.status_label.config(text="완료!")
        self._set_controls_enabled(True)
        messagebox.showinfo(
            "병합 완료",
            f"PDF 병합이 완료되었습니다!\n\n저장 위치:\n{output_path}",
        )
        self.progress_bar.config(value=0)
        self.status_label.config(text="준비")

    def _on_merge_error(self, error_msg):
        self._merging = False
        self.progress_bar.stop()
        self.progress_bar.config(mode="determinate", value=0)
        self.status_label.config(text="오류 발생")
        self._set_controls_enabled(True)
        messagebox.showerror(
            "병합 오류",
            f"PDF 병합 중 오류가 발생했습니다:\n\n{error_msg}",
        )
        self.status_label.config(text="준비")

    def _on_save_preset(self):
        if self._merging:
            return
        file_list = self.file_list_widget.get_files()
        if not file_list:
            messagebox.showwarning("경고", "저장할 파일이 없습니다.")
            return

        syntax = self.syntax_input.get_syntax().strip()
        preset_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON 파일", "*.json")],
            title="프리셋 저장",
        )
        if not preset_path:
            return

        files = [{"path": p, "pages": ""} for p in file_list]
        try:
            Preset.save(preset_path, files, syntax)
            messagebox.showinfo("완료", "프리셋이 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("오류", f"프리셋 저장 실패:\n{e}")

    def _on_load_preset(self):
        if self._merging:
            return
        preset_path = filedialog.askopenfilename(
            filetypes=[("JSON 파일", "*.json")],
            title="프리셋 로드",
        )
        if not preset_path:
            return

        try:
            data = Preset.load(preset_path)
        except FileNotFoundError:
            messagebox.showerror("오류", "프리셋 파일을 찾을 수 없습니다.")
            return
        except Exception as e:
            messagebox.showerror("오류", f"프리셋 로드 실패:\n{e}")
            return

        self.file_list_widget.clear()

        missing = []
        for file_info in data["files"]:
            path = file_info["path"]
            if Path(path).exists():
                self.file_list_widget.add_file(path)
            else:
                missing.append(path)

        if data.get("syntax"):
            self.syntax_input.set_syntax(data["syntax"])

        if missing:
            messagebox.showwarning(
                "파일 없음",
                "다음 파일을 찾을 수 없습니다:\n\n" + "\n".join(missing),
            )

        self._update_button_states()

    def _on_add_checked_to_syntax(self):
        files = self.file_list_widget.get_checked_files()
        if not files:
            return
        parts = []
        for filename, pages_str in files:
            if "(이미지)" in pages_str:
                page_range = "1"
            elif pages_str.isdigit():
                n = int(pages_str)
                page_range = f"1-{n}" if n > 1 else "1"
            else:
                page_range = "1"
            parts.append(f"{filename}:{page_range}")
        addition = " + ".join(parts)
        current = self.syntax_input.get_syntax().strip()
        new_syntax = f"{current} + {addition}" if current else addition
        self.syntax_input.set_syntax(new_syntax)

    # ── Helpers ─────────────────────────────────────────────────────

    def _update_button_states(self):
        has_files = bool(self.file_list_widget.get_files())
        self.btn_merge.config(state="normal" if has_files and not self._merging else "disabled")
        self.btn_save_preset.config(state="normal" if has_files else "disabled")
        self.btn_clear.config(state="normal" if has_files else "disabled")

    def _set_controls_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        self.btn_add_file.config(state=state)
        self.btn_load_preset.config(state=state)
        self._update_button_states()
