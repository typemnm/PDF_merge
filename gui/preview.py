"""
PDF Preview Panel for displaying PDF page thumbnails.

This module implements the PreviewPanel class which renders PDF pages
as thumbnails using pypdfium2. Features include:
- Thumbnail caching to avoid re-rendering
- Background threading to prevent UI blocking
- Thread-safe UI updates via tkinter's after() mechanism
"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import pypdfium2 as pdfium
import threading
from typing import Dict, Tuple, Optional
from pathlib import Path

from utils.constants import THUMBNAIL_SIZE


class PreviewPanel(ttk.Frame):
    """
    A panel for displaying PDF page previews as thumbnails.
    
    This class renders PDF pages using pypdfium2 and displays them as
    thumbnails. Rendering is done in background threads to prevent UI
    freezing, and thumbnails are cached to improve performance.
    
    Attributes:
        _cache: Dictionary mapping (path, page_num) to ImageTk.PhotoImage
        _current_pdf_path: Path to currently loaded PDF file
        _thumbnail_label: Label widget for displaying thumbnail
    """
    
    def __init__(self, parent: tk.Widget):
        """
        Initialize the PreviewPanel.
        
        Args:
            parent: Parent tkinter widget
        """
        super().__init__(parent)
        
        # Thumbnail cache: (path, page_num) -> ImageTk.PhotoImage
        self._cache: Dict[Tuple[str, int], ImageTk.PhotoImage] = {}
        
        # Currently loaded PDF path
        self._current_pdf_path: Optional[str] = None
        
        # UI setup
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Set up the UI components."""
        # Container frame for centering thumbnail
        container = ttk.Frame(self, style="Sunken.TFrame")
        container.pack(expand=True, fill=tk.BOTH)
        
        # Label for displaying thumbnail
        self._thumbnail_label = ttk.Label(container, text="No preview available", style="Preview.TLabel")
        self._thumbnail_label.pack(expand=True)
    
    def load_pdf(self, path: str) -> None:
        """
        Load a PDF file for preview.

        Args:
            path: Path to the PDF file to load
        """
        self._current_pdf_path = path
        # Automatically show first page
        self.show_page(0)

    def load_image(self, path: str) -> None:
        """Display an image file as a thumbnail preview."""
        self._current_pdf_path = None
        self._thumbnail_label.config(image='', text="로딩 중...")

        def _render():
            try:
                with Image.open(path) as img:
                    img_copy = img.copy()
                img_copy.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
                self.after(0, lambda: self._show_pil_image(img_copy))
            except Exception as e:
                try:
                    self.after(0, lambda: self._show_error(f"이미지 로드 오류: {e}"))
                except Exception:
                    pass

        import threading
        threading.Thread(target=_render, daemon=True).start()
    
    def show_page(self, page_num: int) -> None:
        """
        Display a specific page as thumbnail.
        
        This method checks the cache first. If the thumbnail is not cached,
        it renders the page in a background thread to avoid blocking the UI.
        
        Args:
            page_num: Page number (0-based indexing)
        """
        if self._current_pdf_path is None:
            self._thumbnail_label.config(
                image='',
                text="No PDF loaded"
            )
            return
        
        cache_key = (self._current_pdf_path, page_num)
        
        # Check cache first
        if cache_key in self._cache:
            thumbnail = self._cache[cache_key]
            self._thumbnail_label.config(image=thumbnail, text='')
            # Keep a reference to prevent garbage collection
            self._thumbnail_label.image = thumbnail
        else:
            # Show loading message
            self._thumbnail_label.config(
                image='',
                text=f"Loading page {page_num + 1}..."
            )
            
            # Render in background thread
            thread = threading.Thread(
                target=self._render_thumbnail_background,
                args=(self._current_pdf_path, page_num),
                daemon=True
            )
            thread.start()
    
    def _render_thumbnail_background(self, path: str, page_num: int) -> None:
        """
        Render thumbnail in background thread.
        
        This method runs in a separate thread to avoid blocking the UI.
        Once rendering is complete, it schedules a UI update on the main
        thread using tkinter's after() mechanism.
        
        Args:
            path: Path to PDF file
            page_num: Page number (0-based)
        """
        try:
            # Render to PIL Image (safe in background thread)
            pil_image = self._render_to_pil(path, page_num)
            
            # Schedule UI update on main thread (PhotoImage creation must be on main thread)
            self.after(0, lambda: self._update_thumbnail_ui(pil_image, path, page_num))
            
        except Exception as e:
            error_msg = f"Error rendering page: {str(e)}"
            # Must use try-except because after() may fail if widget is destroyed
            try:
                self.after(0, lambda: self._show_error(error_msg))
            except:
                pass
    
    def _show_pil_image(self, pil_image: Image.Image) -> None:
        """Display a PIL Image in the thumbnail label (main thread)."""
        photo = ImageTk.PhotoImage(pil_image)
        self._thumbnail_label.config(image=photo, text='')
        self._thumbnail_label.image = photo

    def _update_thumbnail_ui(
        self,
        pil_image: Image.Image,
        path: str,
        page_num: int
    ) -> None:
        """
        Update UI with rendered thumbnail (runs on main thread).
        
        Args:
            pil_image: PIL Image to convert to PhotoImage
            path: PDF file path
            page_num: Page number
        """
        # Convert to ImageTk.PhotoImage (must happen on main thread)
        thumbnail = ImageTk.PhotoImage(pil_image)
        
        self._thumbnail_label.config(image=thumbnail, text='')
        # Keep reference to prevent garbage collection
        self._thumbnail_label.image = thumbnail
        
        cache_key = (path, page_num)
        self._cache[cache_key] = thumbnail
    
    def _show_error(self, message: str) -> None:
        """
        Show error message in UI (runs on main thread).
        
        Args:
            message: Error message to display
        """
        self._thumbnail_label.config(image='', text=message)
    
    def _render_to_pil(self, path: str, page: int) -> Image.Image:
        """
        Render a PDF page to a PIL Image (safe for background threads).
        
        Args:
            path: Path to the PDF file
            page: Page number (0-based indexing)
        
        Returns:
            PIL.Image.Image resized to thumbnail dimensions
        
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            IndexError: If page number is out of range
        """
        pdf_path = Path(path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {path}")
        
        pdf = pdfium.PdfDocument(path)
        
        try:
            if page < 0 or page >= len(pdf):
                raise IndexError(
                    f"Page {page} out of range (PDF has {len(pdf)} pages)"
                )
            
            pdf_page = pdf[page]
            
            # pypdfium2 uses 1 unit = 1/72 inch, scale=1 gives 72dpi
            # For better quality thumbnails, render at higher resolution then downscale
            scale = 2.0
            
            bitmap = pdf_page.render(scale=scale)
            pil_image = bitmap.to_pil()
            
            # Resize to thumbnail size (maintains aspect ratio)
            pil_image.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            
            return pil_image
            
        finally:
            pdf.close()
    
    def get_thumbnail(self, path: str, page: int) -> ImageTk.PhotoImage:
        """
        Render a PDF page to a thumbnail image.
        
        This method uses pypdfium2 to render a PDF page at the appropriate
        scale, then resizes it to the thumbnail size defined in constants.
        
        Note: This method must be called from the main thread as it creates
        an ImageTk.PhotoImage. For background rendering, use _render_to_pil.
        
        Args:
            path: Path to the PDF file
            page: Page number (0-based indexing)
        
        Returns:
            ImageTk.PhotoImage suitable for display in tkinter
        
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            IndexError: If page number is out of range
            Exception: For other PDF rendering errors
        """
        pil_image = self._render_to_pil(path, page)
        return ImageTk.PhotoImage(pil_image)
