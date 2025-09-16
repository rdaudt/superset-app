import os
import pandas as pd
from werkzeug.utils import secure_filename
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class FileHandler:
    def __init__(self):
        self.upload_folder = os.path.join(os.path.dirname(__file__), '../../data/uploads')
        os.makedirs(self.upload_folder, exist_ok=True)
    
    def process_upload(self, file) -> Dict[str, Any]:
        """Process uploaded file"""
        filename = secure_filename(file.filename)
        file_path = os.path.join(self.upload_folder, filename)
        file.save(file_path)
        
        file_info = {
            'name': filename,
            'path': file_path,
            'size': os.path.getsize(file_path),
            'type': self._get_file_type(filename)
        }
        
        # Add preview for text files
        if file_info['type'] in ['txt', 'md', 'csv']:
            file_info['preview'] = self._get_file_preview(file_path)
        
        logger.info(f"Processed upload: {filename}")
        return file_info
    
    def _get_file_type(self, filename: str) -> str:
        """Get file extension"""
        return filename.split('.')[-1].lower()
    
    def _get_file_preview(self, file_path: str, max_chars: int = 500) -> str:
        """Get preview of file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(max_chars)
                return content
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return "Error reading file content"