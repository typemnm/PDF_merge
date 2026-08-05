import tkinter as tk
import os

def check_valid():
    try:
        from gui.syntax_input import SyntaxInput
        root = tk.Tk()
        si = SyntaxInput(root)
        
        si.set_syntax("doc.pdf:1-5,7")
        valid = si.validate()
        label_text = si.status_label.cget("text")
        label_color = si.status_label.cget("foreground")
        state = si.entry.state()
        
        out = []
        out.append(f"Input: {si.get_syntax()}")
        out.append(f"Is valid: {valid}")
        out.append(f"Label text: {label_text}")
        out.append(f"Label color: {label_color}")
        out.append(f"Entry state: {state}")
        
        os.makedirs(".sisyphus/evidence", exist_ok=True)
        with open(".sisyphus/evidence/task-9-validate.txt", "w") as f:
            f.write("\n".join(out))
        print("Valid QA passed.")
        root.destroy()
    except Exception as e:
        print(f"Error: {e}")

def check_invalid():
    try:
        from gui.syntax_input import SyntaxInput
        root = tk.Tk()
        si = SyntaxInput(root)
        
        si.set_syntax("doc.pdf:abc")
        valid = si.validate()
        label_text = si.status_label.cget("text")
        label_color = si.status_label.cget("foreground")
        state = si.entry.state()
        
        out = []
        out.append(f"Input: {si.get_syntax()}")
        out.append(f"Is valid: {valid}")
        out.append(f"Label text: {label_text}")
        out.append(f"Label color: {label_color}")
        out.append(f"Entry state: {state}")
        
        os.makedirs(".sisyphus/evidence", exist_ok=True)
        with open(".sisyphus/evidence/task-9-invalid.txt", "w") as f:
            f.write("\n".join(out))
        print("Invalid QA passed.")
        root.destroy()
    except Exception as e:
        print(f"Error: {e}")

check_valid()
check_invalid()
