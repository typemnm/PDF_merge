import tkinter as tk
from tkinter import ttk
from utils.constants import APP_NAME, APP_VERSION, WINDOW_SIZE

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_SIZE[0]}x{WINDOW_SIZE[1]}")
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        self._create_widgets()
        
    def _create_widgets(self):
        self.toolbar_frame = ttk.Frame(self)
        self.toolbar_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        self.btn_add_file = ttk.Button(self.toolbar_frame, text="파일 추가")
        self.btn_add_file.pack(side="left", padx=5)
        
        self.btn_save_preset = ttk.Button(self.toolbar_frame, text="프리셋 저장")
        self.btn_save_preset.pack(side="left", padx=5)
        
        self.btn_load_preset = ttk.Button(self.toolbar_frame, text="프리셋 로드")
        self.btn_load_preset.pack(side="left", padx=5)
        
        self.paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned_window.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self.left_panel = ttk.Frame(self.paned_window)
        self.file_list_label = ttk.Label(self.left_panel, text="파일 리스트", anchor="center")
        self.file_list_label.pack(expand=True, fill="both")
        
        self.right_panel = ttk.Frame(self.paned_window)
        self.preview_label = ttk.Label(self.right_panel, text="미리보기 패널", anchor="center")
        self.preview_label.pack(expand=True, fill="both")
        
        self.paned_window.add(self.left_panel, weight=3)
        self.paned_window.add(self.right_panel, weight=7)
        
        self.input_frame = ttk.Frame(self)
        self.input_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        
        self.lbl_page_range = ttk.Label(self.input_frame, text="페이지 범위 입력:")
        self.lbl_page_range.pack(side="left", padx=5)
        
        self.entry_page_range = ttk.Entry(self.input_frame)
        self.entry_page_range.pack(side="left", fill="x", expand=True, padx=5)
        
        self.action_frame = ttk.Frame(self)
        self.action_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(5, 10))
        
        self.btn_merge = ttk.Button(self.action_frame, text="병합하기")
        self.btn_merge.pack(side="left", padx=5)
        
        self.progress_bar = ttk.Progressbar(self.action_frame, orient="horizontal", mode="determinate")
        self.progress_bar.pack(side="right", fill="x", expand=True, padx=5)
