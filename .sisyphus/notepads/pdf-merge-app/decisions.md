# Architectural Decisions

## [2026-04-02] Wave 1 - Foundation Layer

### Library Selection
- **Rejected**: PyPDF2 (deprecated), pdf2image (requires poppler binaries)
- **Chosen**: pypdf (modern, maintained), pypdfium2 (self-contained rendering)
- **Rationale**: PyInstaller compatibility, no external dependencies

### Constants Strategy
- Centralized in `utils/constants.py`
- Window size: 1200x800
- Thumbnail size: 150x200
- JSON-based presets with `.json` extension
