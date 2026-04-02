"""
Preset management for PDF Merge application.

Handles saving and loading PDF merge configurations as JSON files with relative paths.
Presets store file lists, page ranges, and the original syntax string for portability.
"""

import json
from pathlib import Path
from typing import Any


class Preset:
    """Handles saving and loading PDF merge presets as JSON files."""
    
    VERSION = "1.0"
    
    @staticmethod
    def save(path: str, files: list[dict], syntax: str) -> None:
        """
        Save preset to JSON file with relative paths.
        
        Args:
            path: Preset file path (.json extension)
            files: List of file dicts with 'path' and 'pages' keys
            syntax: Original syntax string (e.g., "doc.pdf:1-5,7")
        
        Raises:
            ValueError: If path is invalid or files list is empty
            OSError: If file cannot be written
        """
        if not path:
            raise ValueError("Preset path cannot be empty")
        
        if not files:
            raise ValueError("Files list cannot be empty")
        
        preset_path = Path(path).resolve()
        preset_dir = preset_path.parent
        
        # Convert absolute paths to relative paths
        relative_files = []
        for file_info in files:
            file_path = Path(file_info["path"]).resolve()
            try:
                relative_path = file_path.relative_to(preset_dir)
            except ValueError:
                # If files are on different drives or cannot be made relative,
                # use path as-is (fallback to absolute)
                relative_path = file_path
            
            relative_files.append({
                "path": str(relative_path),
                "pages": file_info.get("pages", "")
            })
        
        # Build preset structure
        preset_data = {
            "version": Preset.VERSION,
            "files": relative_files,
            "syntax": syntax
        }
        
        # Write JSON file
        preset_path.parent.mkdir(parents=True, exist_ok=True)
        with open(preset_path, 'w', encoding='utf-8') as f:
            json.dump(preset_data, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def load(path: str) -> dict[str, Any]:
        """
        Load preset from JSON file and resolve relative paths.
        
        Args:
            path: Preset file path (.json extension)
        
        Returns:
            Dict with keys:
                - 'version': Preset format version
                - 'files': List of dicts with absolute 'path' and 'pages'
                - 'syntax': Original syntax string
        
        Raises:
            FileNotFoundError: If preset file doesn't exist
            ValueError: If JSON is invalid or missing required fields
            json.JSONDecodeError: If file is not valid JSON
        """
        preset_path = Path(path).resolve()
        
        if not preset_path.exists():
            raise FileNotFoundError(f"Preset file not found: {path}")
        
        # Read JSON file
        with open(preset_path, 'r', encoding='utf-8') as f:
            preset_data = json.load(f)
        
        # Validate structure
        if not isinstance(preset_data, dict):
            raise ValueError("Invalid preset format: root must be an object")
        
        if "version" not in preset_data:
            raise ValueError("Invalid preset: missing 'version' field")
        
        if "files" not in preset_data:
            raise ValueError("Invalid preset: missing 'files' field")
        
        if "syntax" not in preset_data:
            raise ValueError("Invalid preset: missing 'syntax' field")
        
        if not isinstance(preset_data["files"], list):
            raise ValueError("Invalid preset: 'files' must be a list")
        
        preset_dir = preset_path.parent
        
        # Convert relative paths back to absolute
        absolute_files = []
        for file_info in preset_data["files"]:
            if not isinstance(file_info, dict):
                raise ValueError("Invalid preset: file entries must be objects")
            
            if "path" not in file_info:
                raise ValueError("Invalid preset: file entry missing 'path' field")
            
            file_path = Path(file_info["path"])
            
            # Resolve relative paths against preset directory
            if not file_path.is_absolute():
                file_path = (preset_dir / file_path).resolve()
            else:
                file_path = file_path.resolve()
            
            absolute_files.append({
                "path": str(file_path),
                "pages": file_info.get("pages", "")
            })
        
        return {
            "version": preset_data["version"],
            "files": absolute_files,
            "syntax": preset_data["syntax"]
        }
