"""
PDF handling module for reading, merging, and manipulating PDF files.

Handles:
- Page count retrieval
- Page extraction with 1-based to 0-based index conversion
- PDF merging with page selection
- Encryption detection and decryption
- Korean filename support via pathlib
"""

import io
from pathlib import Path
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter, Transformation
from PIL import Image

from utils.constants import SUPPORTED_IMAGE_EXTENSIONS, PAGE_SIZES


class PDFError(Exception):
    """Exception raised for PDF handling errors."""
    pass


class PDFHandler:
    """Handles PDF file operations using pypdf library."""
    
    @staticmethod
    def get_page_count(path: str) -> int:
        """
        Get total page count of a PDF file.
        
        Args:
            path: Path to PDF file
            
        Returns:
            Total number of pages
            
        Raises:
            PDFError: If file cannot be read or is corrupted
        """
        try:
            pdf_path = Path(path)
            if not pdf_path.exists():
                raise PDFError(f"File not found: {path}")
            
            reader = PdfReader(pdf_path)
            return len(reader.pages)
        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to read PDF '{path}': {str(e)}")
    
    @staticmethod
    def extract_pages(path: str, pages: List[int]) -> PdfReader:
        """
        Extract specified pages from a PDF file.
        
        Args:
            path: Path to PDF file
            pages: List of page numbers (1-based, e.g., [1, 2, 3])
            
        Returns:
            PdfReader object containing the PDF
            
        Raises:
            PDFError: If file cannot be read, pages are invalid, or file is corrupted
            
        Note:
            Input pages are 1-based (user convention: page 1 is first page).
            Internally converts to 0-based for pypdf (page[0] is first page).
        """
        try:
            pdf_path = Path(path)
            if not pdf_path.exists():
                raise PDFError(f"File not found: {path}")
            
            if not pages:
                raise PDFError(f"No pages specified for extraction from '{path}'")
            
            for page_num in pages:
                if page_num < 1:
                    raise PDFError(f"Invalid page number {page_num}: must be positive (1-based)")
            
            reader = PdfReader(pdf_path)
            total_pages = len(reader.pages)
            
            for page_num in pages:
                if page_num > total_pages:
                    raise PDFError(
                        f"Page {page_num} out of range for '{path}' "
                        f"(file has {total_pages} pages)"
                    )
            
            return reader
        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to extract pages from '{path}': {str(e)}")
    
    @staticmethod
    def merge_pdfs(
        sources: List[Tuple[str, List[int]]],
        output_path: str,
        page_size: str = None,
    ) -> None:
        """
        Merge multiple PDFs with page selection into a single output file.

        Args:
            sources: List of (file_path, page_numbers) tuples (1-based page numbers)
            output_path: Path for the merged PDF output
            page_size: None/"keep" = original size, "A4"/"A3"/"Letter"/etc. = standard,
                       "first" = match first page dimensions

        Raises:
            PDFError: If merge fails, files cannot be read, or pages are invalid
        """
        if not sources:
            raise PDFError("No source files provided for merging")

        try:
            writer = PdfWriter()

            # Resolve target size
            target_size = None
            if page_size and page_size != "keep":
                if page_size == "first":
                    # Use first page of first source file
                    first_path = sources[0][0]
                    first_reader = PdfReader(Path(first_path))
                    fp = first_reader.pages[0]
                    target_size = (float(fp.mediabox.width), float(fp.mediabox.height))
                elif page_size in PAGE_SIZES:
                    target_size = PAGE_SIZES[page_size]

            for file_path, pages in sources:
                pdf_path = Path(file_path)
                if not pdf_path.exists():
                    raise PDFError(f"Source file not found: {file_path}")

                if not pages:
                    raise PDFError(f"No pages specified for '{file_path}'")

                for page_num in pages:
                    if page_num < 1:
                        raise PDFError(
                            f"Invalid page number {page_num} in '{file_path}': "
                            f"must be positive (1-based)"
                        )

                reader = PdfReader(pdf_path)
                total_pages = len(reader.pages)

                for page_num in pages:
                    if page_num > total_pages:
                        raise PDFError(
                            f"Page {page_num} out of range for '{file_path}' "
                            f"(file has {total_pages} pages)"
                        )

                    zero_based_index = page_num - 1
                    page = reader.pages[zero_based_index]
                    if target_size:
                        PDFHandler._fit_page(page, target_size[0], target_size[1])
                    writer.add_page(page)
            
            output_pdf_path = Path(output_path)
            output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_pdf_path, 'wb') as output_file:
                writer.write(output_file)
                
        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to merge PDFs: {str(e)}")
    
    @staticmethod
    def is_encrypted(path: str) -> bool:
        """
        Check if a PDF file is password-protected.
        
        Args:
            path: Path to PDF file
            
        Returns:
            True if PDF is encrypted, False otherwise
            
        Raises:
            PDFError: If file cannot be read
        """
        try:
            pdf_path = Path(path)
            if not pdf_path.exists():
                raise PDFError(f"File not found: {path}")
            
            reader = PdfReader(pdf_path)
            return reader.is_encrypted
        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to check encryption status of '{path}': {str(e)}")
    
    @staticmethod
    def decrypt(path: str, password: str) -> PdfReader:
        """
        Decrypt a password-protected PDF file.
        
        Args:
            path: Path to encrypted PDF file
            password: Password to decrypt the PDF
            
        Returns:
            PdfReader object with decrypted PDF
            
        Raises:
            PDFError: If file is not encrypted, password is incorrect, or decryption fails
        """
        try:
            pdf_path = Path(path)
            if not pdf_path.exists():
                raise PDFError(f"File not found: {path}")
            
            reader = PdfReader(pdf_path)
            
            if not reader.is_encrypted:
                raise PDFError(f"PDF '{path}' is not encrypted")
            
            decrypt_result = reader.decrypt(password)
            
            if decrypt_result == 0:
                raise PDFError(f"Incorrect password for '{path}'")

            return reader
        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to decrypt '{path}': {str(e)}")

    @staticmethod
    def _fit_page(page, target_w: float, target_h: float) -> None:
        """Scale and center a PDF page to fit target dimensions (in points, in-place)."""
        orig_w = float(page.mediabox.width)
        orig_h = float(page.mediabox.height)
        if orig_w <= 0 or orig_h <= 0:
            return
        scale = min(target_w / orig_w, target_h / orig_h)
        tx = (target_w - orig_w * scale) / 2
        ty = (target_h - orig_h * scale) / 2
        page.add_transformation(Transformation().scale(scale, scale).translate(tx, ty))
        page.mediabox.lower_left = (0, 0)
        page.mediabox.upper_right = (round(target_w, 2), round(target_h, 2))

    @staticmethod
    def is_image(path: str) -> bool:
        """Return True if the file has a supported image extension."""
        return Path(path).suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS

    @staticmethod
    def image_to_pdf(
        image_path: str,
        output_path: str,
        target_size: Tuple[float, float] = None,
    ) -> None:
        """
        Convert an image file to a single-page PDF.

        Args:
            image_path: Path to source image (JPG, PNG, BMP, TIFF, GIF, WebP)
            output_path: Path for the output PDF
            target_size: Optional (width, height) in points. Image is scaled to fit
                         with white background. If None, uses image natural size.

        Raises:
            PDFError: If image cannot be read or PDF cannot be written
        """
        DPI = 150
        PTS_PER_INCH = 72.0

        try:
            img_path = Path(image_path)
            if not img_path.exists():
                raise PDFError(f"Image file not found: {image_path}")

            with Image.open(img_path) as img:
                # Convert to RGB — required for PDF (no alpha channel)
                if img.mode in ("RGBA", "LA", "P"):
                    tmp = img.convert("RGBA") if img.mode == "P" else img
                    rgb = Image.new("RGB", tmp.size, (255, 255, 255))
                    rgb.paste(tmp, mask=tmp.split()[-1])
                    img_rgb = rgb
                elif img.mode != "RGB":
                    img_rgb = img.convert("RGB")
                else:
                    img_rgb = img.copy()

            if target_size:
                # Convert target points → pixels at DPI
                target_w_px = int(target_size[0] / PTS_PER_INCH * DPI)
                target_h_px = int(target_size[1] / PTS_PER_INCH * DPI)

                # Scale image to fit within target (preserve aspect ratio)
                iw, ih = img_rgb.size
                scale = min(target_w_px / iw, target_h_px / ih)
                new_w, new_h = int(iw * scale), int(ih * scale)
                resized = img_rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)

                # Paste centred on white canvas of exact target size
                canvas = Image.new("RGB", (target_w_px, target_h_px), (255, 255, 255))
                canvas.paste(resized, ((target_w_px - new_w) // 2, (target_h_px - new_h) // 2))
                final = canvas
            else:
                final = img_rgb

            out_path = Path(output_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            final.save(str(out_path), "PDF", resolution=DPI)

        except Exception as e:
            if isinstance(e, PDFError):
                raise
            raise PDFError(f"Failed to convert image '{image_path}' to PDF: {str(e)}")
