"""
Constants and configuration for PDF Merge application.

This module contains all application-level constants including:
- Application metadata (name, version)
- UI configuration (window size, thumbnail size)
- File handling settings (supported extensions, preset extension)
"""

# Application metadata
APP_NAME = "PDF Merge"
APP_VERSION = "1.0.0"

# UI configuration
WINDOW_SIZE = (1200, 800)
THUMBNAIL_SIZE = (150, 200)

# Standard page sizes in points (1 pt = 1/72 inch)
PAGE_SIZES = {
    "A4":     (595.28, 841.89),
    "A3":     (841.89, 1190.55),
    "A5":     (420.94, 595.28),
    "Letter": (612.0,  792.0),
    "Legal":  (612.0,  1008.0),
}

# File handling
SUPPORTED_EXTENSIONS = [".pdf"]
SUPPORTED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".gif", ".webp"]
PRESET_EXTENSION = ".json"
