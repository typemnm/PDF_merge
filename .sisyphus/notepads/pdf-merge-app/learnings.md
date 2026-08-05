# Learnings and Conventions

## [2026-04-02] Wave 1 Complete

### Technical Stack Decisions
- **pypdf>=4.0.0** - Modern replacement for deprecated PyPDF2
- **pypdfium2>=4.0.0** - Self-contained PDF rendering (no poppler dependency needed)
- **Pillow>=10.0.0** - Image manipulation for thumbnails

### Code Patterns
- Page indexing: pypdf uses 0-based, user input is 1-based (conversion required)
- Korean filenames: Use `pathlib.Path` for Unicode support
- Threading: All PDF operations must run in background threads (Tkinter is single-threaded)

### Project Structure
```
PDF_merge/
├── gui/              # Tkinter GUI components
├── core/             # PDF processing logic
│   └── parser.py     # ✅ Page range syntax parser
├── utils/            # Configuration and constants
│   └── constants.py  # ✅ App constants
└── tests/fixtures/   # Test PDF files
```

### Parser Syntax
- Single file: `doc.pdf:1-5,7`
- Multi file: `a.pdf:1-2 + b.pdf:3-5`
- Uses `ParseError` exception for invalid syntax

## [2026-04-02 11:56:00] Task 5: Preset Module

### Implementation Summary
- Created `core/preset.py` with Preset class for JSON-based preset persistence
- Implements save() and load() methods with relative path handling
- JSON structure: {version, files, syntax} as per specification

### Path Conversion Strategy
- **Save**: Converts absolute paths → relative paths (using Path.relative_to())
  - Relative to preset file directory for portability
  - Fallback to absolute if paths cannot be relativized (different drives)
- **Load**: Converts relative paths → absolute paths (using preset dir as base)
  - Enables direct file access without path resolution in GUI

### Error Handling
- FileNotFoundError for missing preset files
- ValueError for invalid structure (missing version/files/syntax fields)
- JSONDecodeError for malformed JSON (propagated from json.load)
- Validation ensures files list is non-empty before saving

### Testing Results
- ✓ Save test: Relative paths confirmed (pdfs/doc.pdf instead of /tmp/.../pdfs/doc.pdf)
- ✓ Load test: Absolute path restoration confirmed
- ✓ Syntax retrieval: Original syntax string preserved correctly
- ✓ Error handling: All exception cases validated

### Integration Notes
- GUI will pass absolute paths to save() - conversion handled automatically
- GUI receives absolute paths from load() - ready for direct file operations
- PRESET_EXTENSION constant (".json") available in utils/constants.py

## [2026-04-02T11:56:30+09:00] Task 6: GUI Shell
- Layout strategy: Used ttk.PanedWindow for 30/70 resizable split. grid() for main app areas and pack() for internal components.
- Widget choices: ttk widgets for modern OS look over classic tk widgets.
- Thread safety notes: All widgets are stored as instance variables (e.g. self.progress_bar), which prepares for easy updating via thread-safe callbacks/queues later.

## [2026-04-02 11:55] Task 4: PDF Handler Implementation

### pypdf API Patterns
- **PdfReader**: Used for reading PDFs - accepts Path objects for Unicode support
- **PdfWriter**: Used for creating/merging PDFs - `add_page()` to add individual pages
- **Page indexing**: pypdf uses 0-based indexing (`pages[0]` = first page), must convert from user's 1-based input
- **Encryption**: `reader.is_encrypted` property, `reader.decrypt(password)` returns 0/1/2 (fail/user/owner password)

### Critical Index Conversion
- User input: 1-based (page 1 = first page, natural language)
- pypdf internal: 0-based (pages[0] = first page, Python convention)
- Conversion formula: `zero_based_index = user_page_number - 1`
- MUST validate user input before conversion to catch out-of-range errors

### Korean Filename Support
- Using `pathlib.Path` throughout handles Unicode filenames perfectly
- Tested with actual Korean filenames (샘플파일.pdf, 병합결과.pdf) - no issues
- No special encoding handling needed when using Path objects

### Error Handling Pattern
- Custom `PDFError` exception class (follows parser.py's `ParseError` pattern)
- All pypdf exceptions wrapped in PDFError with clear context
- Validate inputs before pypdf operations to provide better error messages
- File existence checks before attempting PDF operations

### Gotchas Discovered
- `decrypt()` return value is NOT boolean - returns 0/1/2 (must check `== 0` for failure)
- Must create output directories with `mkdir(parents=True, exist_ok=True)` before writing
- Page validation must happen before merge loop to fail fast

### Thread Safety Consideration
- All methods are static and stateless (good for future threading)
- Each operation creates fresh PdfReader/PdfWriter instances
- No shared mutable state between calls

## [2026-04-02] Task 7: PDF Preview Panel

### pypdfium2 API Patterns
- `PdfDocument(path)` opens PDF, `pdf[page_num]` accesses pages (0-based)
- `page.render(scale=2.0)` renders at 144 DPI for quality
- `bitmap.to_pil()` converts to PIL Image for Pillow processing
- `Image.thumbnail(size, Image.Resampling.LANCZOS)` preserves aspect ratio

### Threading Constraints
- **CRITICAL**: `ImageTk.PhotoImage` MUST be created on main thread
- Pattern: Render to PIL Image in background → Convert to PhotoImage on main thread
- Use `widget.after(0, callback)` to schedule UI updates from background threads
- Wrap `after()` calls in try-except (widget may be destroyed during async operation)

### Caching Strategy
- Cache key: `(pdf_path, page_num)` tuple
- Store `ImageTk.PhotoImage` objects (keep reference to prevent GC)
- Build cache lazily as pages are viewed

### Tkinter Memory Management
- Must keep reference to PhotoImage: `label.image = photo_image`
- Without reference, garbage collector destroys image → blank display
## [2026-04-02T12:31:26+09:00] Task 9: Syntax Input Widget
- Used `ttk.Entry` and a `ttk.Label` instead of direct `bg` color changes to gracefully handle validation visual feedback since Tkinter's `ttk` widgets don't trivially support background overrides without custom styles.
- Utilized `<KeyRelease>` and variable tracing to achieve real-time validation via `core.parser.parse_page_range`.
- Set widget state to `invalid` and modified the label's foreground to `red` upon catching `ParseError`.

## [2026-04-02 12:31:45] Task 8: File List Widget
- Used `ttk.Treeview` for displaying file list with columns (filename, pages, size).
- Implemented background threading for PDF page count retrieval to prevent UI freezing. Safely updated main thread using `self.after()`.
- Bypassed external drag-and-drop due to lack of `tkinterdnd2` in requirements, relying on internal drag-and-drop bindings (`<ButtonPress-1>`, `<ButtonRelease-1>`) and 'Move Up'/'Move Down' buttons.
- Context menu for removal implemented via `<Button-3>` (and Mac alternatives).
