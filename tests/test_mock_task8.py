import sys
import unittest.mock as mock
import threading
import time
from pathlib import Path

# Mock tkinter and ttk
tk_mock = mock.MagicMock()
ttk_mock = mock.MagicMock()
sys.modules['tkinter'] = tk_mock
sys.modules['tkinter.ttk'] = ttk_mock

from gui.file_list import FileListWidget
from core.pdf_handler import PDFHandler

# Setup test environment
test_dir = Path(".sisyphus/evidence")
test_dir.mkdir(parents=True, exist_ok=True)

test_pdf1 = Path("tests/fixtures/test1.pdf")
test_pdf2 = Path("tests/fixtures/test2.pdf")

# Create dummy PDFs if needed
for p in [test_pdf1, test_pdf2]:
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        from pypdf import PdfWriter
        w = PdfWriter()
        w.add_blank_page(width=100, height=100)
        w.write(str(p))

def test_addfile():
    root = mock.MagicMock()
    # Mock some behavior
    def after(ms, func, *args):
        func(*args)
        
    FileListWidget.after = after
    widget = FileListWidget(root)
    
    # Mock treeview
    item_ids = ["item1", "item2"]
    tree_items = {}
    
    def mock_insert(parent, index, values):
        item_id = item_ids.pop(0)
        tree_items[item_id] = values
        return item_id
        
    def mock_item(item_id, values=None):
        if values is not None:
            tree_items[item_id] = values
        return tree_items[item_id]
        
    def mock_exists(item_id):
        return item_id in tree_items
        
    def mock_get_children():
        return list(tree_items.keys())
        
    widget.tree.insert = mock_insert
    widget.tree.item = mock_item
    widget.tree.exists = mock_exists
    widget.tree.get_children = mock_get_children
    
    # Add files
    widget.add_file(str(test_pdf1))
    widget.add_file(str(test_pdf2))
    
    # Wait for threads
    time.sleep(0.5)
    
    files = widget.get_files()
    
    with open(".sisyphus/evidence/task-8-addfile.txt", "w") as f:
        f.write("=== Task 8: Add File Test ===\n")
        f.write(f"Returned paths: {files}\n")
        for item_id, vals in tree_items.items():
            f.write(f"Tree Item '{item_id}': values={vals}\n")

def test_reorder():
    root = mock.MagicMock()
    widget = FileListWidget(root)
    
    item_ids = ["item1", "item2", "item3"]
    tree_items = {"item1": "test1.pdf", "item2": "test2.pdf", "item3": "test3.pdf"}
    widget._paths = {"item1": "/path/to/test1.pdf", "item2": "/path/to/test2.pdf", "item3": "/path/to/test3.pdf"}
    
    current_order = ["item1", "item2", "item3"]
    
    def mock_get_children():
        return current_order
        
    def mock_selection():
        return ["item2"]
        
    def mock_index(item):
        return current_order.index(item)
        
    def mock_move(item, parent, index):
        current_order.remove(item)
        current_order.insert(index, item)
        
    widget.tree.get_children = mock_get_children
    widget.tree.selection = mock_selection
    widget.tree.index = mock_index
    widget.tree.move = mock_move
    
    with open(".sisyphus/evidence/task-8-reorder.txt", "w") as f:
        f.write("=== Task 8: Reorder Test ===\n")
        f.write(f"Initial order: {widget.get_files()}\n")
        
        # Move up
        widget.move_up()
        f.write(f"After move_up ('item2'): {widget.get_files()}\n")
        
        # Move down
        widget.move_down()
        f.write(f"After move_down ('item2'): {widget.get_files()}\n")
        
test_addfile()
test_reorder()
print("Tests completed, evidence saved.")
