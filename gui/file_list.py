import tkinter as tk
from tkinter import ttk
import threading
from pathlib import Path

from core.pdf_handler import PDFHandler, PDFError
from gui.theme import style_menu

class FileListWidget(ttk.Frame):
    """
    Widget for displaying and managing a list of PDF files.
    Supports displaying file info, reordering, and removal.
    """
    def __init__(self, parent, on_add_checked=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._paths = {}
        self._checked = {}
        self._on_add_checked = on_add_checked

        self._create_widgets()
        self._setup_bindings()
        
    def _create_widgets(self):
        self.toolbar = ttk.Frame(self)
        self.toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        
        self.btn_up = ttk.Button(self.toolbar, text="▲ 위로", command=self.move_up, width=7, style="Small.TButton")
        self.btn_up.pack(side="left", padx=(0, 2))
        
        self.btn_down = ttk.Button(self.toolbar, text="▼ 아래로", command=self.move_down, width=7, style="Small.TButton")
        self.btn_down.pack(side="left", padx=2)
        
        self.btn_remove = ttk.Button(self.toolbar, text="✖ 삭제", command=self.remove_selected, width=7, style="Small.TButton")
        self.btn_remove.pack(side="left", padx=2)

        self.btn_add_checked = ttk.Button(self.toolbar, text="✚ 추가", command=self._on_btn_add_checked, width=7, style="Small.TButton")
        self.btn_add_checked.pack(side="left", padx=2)

        columns = ("check", "filename", "pages", "size")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="extended")
        self.tree.heading("check", text="")
        self.tree.heading("filename", text="파일명")
        self.tree.heading("pages", text="페이지 수")
        self.tree.heading("size", text="크기")

        self.tree.column("check", width=25, anchor="center", stretch=False)
        self.tree.column("filename", width=150, anchor="w")
        self.tree.column("pages", width=70, anchor="center")
        self.tree.column("size", width=70, anchor="e")
        
        self.tree.grid(row=1, column=0, sticky="nsew")
        
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scrollbar.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        self.context_menu = tk.Menu(self, tearoff=0)
        style_menu(self.context_menu)
        self.context_menu.add_command(label="삭제", command=self.remove_selected)
        
    def _setup_bindings(self):
        self.tree.bind("<Button-3>", self._show_context_menu)
        if self.tk.call('tk', 'windowingsystem') == 'aqua':
            self.tree.bind("<Button-2>", self._show_context_menu)
            self.tree.bind("<Control-Button-1>", self._show_context_menu)

        self.tree.bind("<ButtonPress-1>", self._on_drag_start)
        self.tree.bind("<ButtonRelease-1>", self._on_click_or_drag_release)
        self._drag_item = None

    def add_file(self, path: str) -> None:
        path_obj = Path(path)
        filename = path_obj.name

        item_id = self.tree.insert("", "end", values=("☐", filename, "Loading...", "Loading..."))
        self._paths[item_id] = str(path_obj.absolute())
        self._checked[item_id] = False
        
        thread = threading.Thread(target=self._fetch_file_info, args=(item_id, path), daemon=True)
        thread.start()
        
    def _fetch_file_info(self, item_id: str, path: str):
        try:
            path_obj = Path(path)
            
            if path_obj.exists():
                size_kb = path_obj.stat().st_size / 1024
                if size_kb > 1024:
                    size_str = f"{size_kb / 1024:.1f} MB"
                else:
                    size_str = f"{size_kb:.0f} KB"
            else:
                size_str = "N/A"
                
            try:
                if PDFHandler.is_image(path):
                    pages_str = "1 (이미지)"
                else:
                    pages = PDFHandler.get_page_count(path)
                    pages_str = str(pages)
            except PDFError:
                pages_str = "Error"
                
            self.after(0, self._update_item, item_id, pages_str, size_str)
            
        except Exception:
            self.after(0, self._update_item, item_id, "Error", "Error")
            
    def _update_item(self, item_id: str, pages_str: str, size_str: str):
        if self.tree.exists(item_id):
            current_values = self.tree.item(item_id, "values")
            self.tree.item(item_id, values=(current_values[0], current_values[1], pages_str, size_str))

    def clear(self) -> None:
        """Remove all files from the list."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._paths.clear()
        self._checked.clear()

    def remove_selected(self) -> None:
        selected = self.tree.selection()
        for item in selected:
            if item in self._paths:
                del self._paths[item]
            self._checked.pop(item, None)
            self.tree.delete(item)

    def get_files(self) -> list[str]:
        return [self._paths[item] for item in self.tree.get_children() if item in self._paths]

    def move_up(self) -> None:
        selected = self.tree.selection()
        for item in selected:
            idx = self.tree.index(item)
            if idx > 0:
                self.tree.move(item, "", idx - 1)

    def move_down(self) -> None:
        selected = reversed(self.tree.selection())
        last_idx = len(self.tree.get_children()) - 1
        for item in selected:
            idx = self.tree.index(item)
            if idx < last_idx:
                self.tree.move(item, "", idx + 1)
                
    def _show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            if item not in self.tree.selection():
                self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def _on_drag_start(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self._drag_item = item

    def _on_click_or_drag_release(self, event):
        col = self.tree.identify_column(event.x)
        item = self.tree.identify_row(event.y)

        if col == "#1" and item:
            self._toggle_check(item)
            return

        if not self._drag_item:
            return

        target = self.tree.identify_row(event.y)
        if target and target != self._drag_item:
            target_idx = self.tree.index(target)
            self.tree.move(self._drag_item, "", target_idx)
            self.tree.selection_set(self._drag_item)

        self._drag_item = None

    def _toggle_check(self, item_id: str) -> None:
        self._checked[item_id] = not self._checked.get(item_id, False)
        current_values = self.tree.item(item_id, "values")
        check_char = "☑" if self._checked[item_id] else "☐"
        self.tree.item(item_id, values=(check_char,) + tuple(current_values[1:]))

    def get_checked_files(self) -> list[tuple[str, str]]:
        """Return (filename, pages_str) for each checked item in display order."""
        result = []
        for item in self.tree.get_children():
            if self._checked.get(item, False):
                values = self.tree.item(item, "values")
                result.append((values[1], values[2]))
        return result

    def _on_btn_add_checked(self) -> None:
        if self._on_add_checked:
            self._on_add_checked()
