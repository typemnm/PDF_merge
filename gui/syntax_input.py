import tkinter as tk
from tkinter import ttk

from core.parser import parse_page_range, ParseError
from gui import theme

class SyntaxInput(ttk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.columnconfigure(0, weight=1)
        
        self.entry_var = tk.StringVar()
        
        # Prompt-style input box: accent chevron + monospace entry
        self.box = ttk.Frame(self, style="Input.TFrame", padding=(10, 2))
        self.box.grid(row=0, column=0, sticky="ew")
        self.box.columnconfigure(1, weight=1)

        self.prompt_label = ttk.Label(self.box, text="›", style="Prompt.TLabel")
        self.prompt_label.grid(row=0, column=0, padx=(0, 4))

        self.entry = ttk.Entry(
            self.box, textvariable=self.entry_var, style="Prompt.TEntry",
            font="TkFixedFont",
        )
        self.entry.grid(row=0, column=1, sticky="ew")

        self.status_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.status_label.grid(row=1, column=0, sticky="w", pady=(6, 0))

        self._invalid = False
        self.entry.bind('<KeyRelease>', lambda event: self.validate())
        self.entry.bind('<FocusIn>', lambda event: self._refresh_border(), add="+")
        self.entry.bind('<FocusOut>', lambda event: self._refresh_border(), add="+")
        
        self.entry_var.trace_add("write", lambda *args: self.validate())

    def get_syntax(self) -> str:
        return self.entry_var.get()

    def set_syntax(self, syntax: str) -> None:
        self.entry_var.set(syntax)
        self.validate()

    def _refresh_border(self) -> None:
        if self._invalid:
            style = "InputError.TFrame"
        elif self.focus_get() is self.entry:
            style = "InputFocus.TFrame"
        else:
            style = "Input.TFrame"
        self.box.configure(style=style)

    def _set_invalid(self, invalid: bool) -> None:
        self._invalid = invalid
        self.entry.state(['invalid' if invalid else '!invalid'])
        self._refresh_border()

    def validate(self) -> bool:
        syntax = self.get_syntax().strip()
        
        if not syntax:
            self.status_label.config(text="", foreground="")
            self._set_invalid(False)
            return False
            
        try:
            parse_page_range(syntax)
            self.status_label.config(text="✓ Valid syntax", foreground=theme.SUCCESS)
            self._set_invalid(False)
            return True
        except ParseError as e:
            self.status_label.config(text=f"✗ {str(e)}", foreground=theme.ERROR)
            self._set_invalid(True)
            return False
