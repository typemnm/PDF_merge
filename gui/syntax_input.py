import tkinter as tk
from tkinter import ttk

from core.parser import parse_page_range, ParseError

class SyntaxInput(ttk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.columnconfigure(0, weight=1)
        
        self.entry_var = tk.StringVar()
        
        self.entry = ttk.Entry(self, textvariable=self.entry_var)
        self.entry.grid(row=0, column=0, sticky="ew")
        
        self.status_label = ttk.Label(self, text="", )
        self.status_label.grid(row=1, column=0, sticky="w")
        
        self.entry.bind('<KeyRelease>', lambda event: self.validate())
        
        self.entry_var.trace_add("write", lambda *args: self.validate())

    def get_syntax(self) -> str:
        return self.entry_var.get()

    def set_syntax(self, syntax: str) -> None:
        self.entry_var.set(syntax)
        self.validate()

    def validate(self) -> bool:
        syntax = self.get_syntax().strip()
        
        if not syntax:
            self.status_label.config(text="", foreground="")
            self.entry.state(['!invalid'])
            return False
            
        try:
            parse_page_range(syntax)
            self.status_label.config(text="✓ Valid syntax", foreground="green")
            self.entry.state(['!invalid'])
            return True
        except ParseError as e:
            self.status_label.config(text=f"✗ {str(e)}", foreground="red")
            self.entry.state(['invalid'])
            return False
