import tkinter as tk
import time
from gui.file_list import FileListWidget
from pathlib import Path

root = tk.Tk()
widget = FileListWidget(root)
widget.pack(fill="both", expand=True)

# Add a test file
test_pdf = Path("tests/fixtures/sample.pdf")
if not test_pdf.exists():
    test_pdf.parent.mkdir(parents=True, exist_ok=True)
    from pypdf import PdfWriter
    w = PdfWriter()
    w.add_blank_page(width=100, height=100)
    w.add_blank_page(width=100, height=100)
    w.add_blank_page(width=100, height=100)
    w.write(str(test_pdf))

widget.add_file(str(test_pdf))

# Wait for thread to finish
root.update()
time.sleep(0.5)
root.update()

files = widget.get_files()
print(f"Files in list: {files}")

items = widget.tree.get_children()
for item in items:
    print(f"Values: {widget.tree.item(item, 'values')}")

with open(".sisyphus/evidence/task-8-addfile.txt", "w") as f:
    f.write(f"Files: {files}\n")
    for item in items:
        f.write(f"Values: {widget.tree.item(item, 'values')}\n")

root.destroy()
