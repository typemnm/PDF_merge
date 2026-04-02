"""
Page range parser for PDF merge syntax.

Supports syntax:
- Single file: doc.pdf:1-5,7 → [('doc.pdf', [1, 2, 3, 4, 5, 7])]
- Multi file: a.pdf:1-2 + b.pdf:3 → [('a.pdf', [1, 2]), ('b.pdf', [3])]
"""


class ParseError(Exception):
    """Exception raised for invalid page range syntax."""
    pass


def parse_page_range(syntax: str) -> list[tuple[str, list[int]]]:
    """
    Parse page range syntax into list of (filename, pages) tuples.
    
    Args:
        syntax: Page range syntax string
        
    Returns:
        List of tuples containing (filename, list of page numbers)
        
    Raises:
        ParseError: If syntax is invalid
        
    Examples:
        >>> parse_page_range('doc.pdf:1-3,5')
        [('doc.pdf', [1, 2, 3, 5])]
        
        >>> parse_page_range('a.pdf:1-2 + b.pdf:3')
        [('a.pdf', [1, 2]), ('b.pdf', [3])]
    """
    if not syntax or not syntax.strip():
        raise ParseError("Empty syntax string")
    
    result = []
    
    # Split by '+' for multiple files
    file_parts = syntax.split('+')
    
    for file_part in file_parts:
        file_part = file_part.strip()
        
        if not file_part:
            raise ParseError("Empty file part in syntax")
        
        # Must contain colon separator
        if ':' not in file_part:
            raise ParseError(f"Missing ':' separator in '{file_part}'")
        
        # Split filename and page ranges
        parts = file_part.split(':', 1)
        if len(parts) != 2:
            raise ParseError(f"Invalid syntax in '{file_part}'")
        
        filename = parts[0].strip()
        page_syntax = parts[1].strip()
        
        if not filename:
            raise ParseError("Empty filename")
        
        if not page_syntax:
            raise ParseError(f"Empty page range for file '{filename}'")
        
        # Parse page ranges
        pages = []
        page_parts = page_syntax.split(',')
        
        for page_part in page_parts:
            page_part = page_part.strip()
            
            if not page_part:
                raise ParseError(f"Empty page range in '{page_syntax}'")
            
            # Handle range (e.g., "1-5")
            if '-' in page_part:
                range_parts = page_part.split('-')
                if len(range_parts) != 2:
                    raise ParseError(f"Invalid range syntax '{page_part}'")
                
                try:
                    start = int(range_parts[0].strip())
                    end = int(range_parts[1].strip())
                except ValueError:
                    raise ParseError(f"Invalid page numbers in range '{page_part}'")
                
                if start < 1 or end < 1:
                    raise ParseError(f"Page numbers must be positive in '{page_part}'")
                
                if start > end:
                    raise ParseError(f"Invalid range: start ({start}) > end ({end})")
                
                pages.extend(range(start, end + 1))
            else:
                # Single page number
                try:
                    page_num = int(page_part)
                except ValueError:
                    raise ParseError(f"Invalid page number '{page_part}'")
                
                if page_num < 1:
                    raise ParseError(f"Page number must be positive: {page_num}")
                
                pages.append(page_num)
        
        result.append((filename, pages))
    
    return result
