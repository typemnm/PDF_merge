"""
PDF handling module for reading, merging, and manipulating PDF files.

Handles:
- Page count retrieval
- Page extraction with 1-based to 0-based index conversion
- PDF merging with page selection
- Encryption detection and decryption
- Korean filename support via pathlib
"""

from pathlib import Path
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter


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
    def merge_pdfs(sources: List[Tuple[str, List[int]]], output_path: str) -> None:
        """
        Merge multiple PDFs with page selection into a single output file.
        
        Args:
            sources: List of (file_path, page_numbers) tuples
                    Page numbers are 1-based (e.g., [1, 2, 3])
            output_path: Path for the merged PDF output
            
        Raises:
            PDFError: If merge fails, files cannot be read, or pages are invalid
            
        Example:
            merge_pdfs([
                ('doc1.pdf', [1, 2, 3]),
                ('doc2.pdf', [5, 7])
            ], 'output.pdf')
        """
        if not sources:
            raise PDFError("No source files provided for merging")
        
        try:
            writer = PdfWriter()
            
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
                    
                    # Convert 1-based to 0-based index
                    zero_based_index = page_num - 1
                    writer.add_page(reader.pages[zero_based_index])
            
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
