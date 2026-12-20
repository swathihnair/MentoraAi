"""Resume text extraction service for multiple file formats"""

import os
import logging
from pathlib import Path
from typing import Optional
import pypdf
from docx import Document

logger = logging.getLogger(__name__)


class TextExtractionService:
    """Service to extract text from various resume formats"""
    
    # Maximum file size: 10MB
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # Supported extensions
    SUPPORTED_FORMATS = {'.pdf', '.docx', '.doc', '.txt'}
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from resume file
        
        Args:
            file_path: Path to resume file
            
        Returns:
            Extracted text content
            
        Raises:
            ValueError: If file format not supported or extraction fails
            FileNotFoundError: If file doesn't exist
        """
        path = Path(file_path)
        
        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        
        # Validate file size
        file_size_mb = path.stat().st_size / (1024 * 1024)
        if file_size_mb > 10:
            raise ValueError(f"File size {file_size_mb:.1f}MB exceeds 10MB limit")
        
        # Validate file format
        suffix = path.suffix.lower()
        if suffix not in TextExtractionService.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {suffix}. Supported: {list(TextExtractionService.SUPPORTED_FORMATS)}")
        
        try:
            if suffix == '.pdf':
                return TextExtractionService._extract_pdf(file_path)
            elif suffix in ['.docx', '.doc']:
                return TextExtractionService._extract_docx(file_path)
            elif suffix == '.txt':
                return TextExtractionService._extract_txt(file_path)
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise ValueError(f"Failed to extract text: {str(e)}")
    
    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = pypdf.PdfReader(f)
                
                if len(reader.pages) == 0:
                    raise ValueError("PDF has no pages")
                
                for page_num, page in enumerate(reader.pages):
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
                    else:
                        logger.warning(f"Page {page_num} in PDF produced no text")
            
            if not text.strip():
                raise ValueError("PDF extraction produced no text content")
            
            # Clean extracted text
            text = TextExtractionService._clean_text(text)
            return text
        except Exception as e:
            logger.error(f"PDF extraction failed: {str(e)}")
            raise
    
    @staticmethod
    def _extract_docx(file_path: str) -> str:
        """Extract text from DOCX/DOC file"""
        text = ""
        try:
            doc = Document(file_path)
            
            # Extract from paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
            
            # Extract from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text)
                    if row_text:
                        text += " | ".join(row_text) + "\n"
            
            if not text.strip():
                raise ValueError("DOCX extraction produced no text content")
            
            # Clean extracted text
            text = TextExtractionService._clean_text(text)
            return text
        except Exception as e:
            logger.error(f"DOCX extraction failed: {str(e)}")
            raise
    
    @staticmethod
    def _extract_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            except UnicodeDecodeError:
                # Try with different encoding
                with open(file_path, 'r', encoding='latin-1') as f:
                    text = f.read()
            
            if not text.strip():
                raise ValueError("TXT file is empty")
            
            return TextExtractionService._clean_text(text)
        except Exception as e:
            logger.error(f"TXT extraction failed: {str(e)}")
            raise
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean extracted text without removing important content"""
        # Normalize newlines
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove control characters but keep valid whitespace
        text = ''.join(char if ord(char) >= 32 or char in '\n\t' else '' for char in text)
        
        # Normalize multiple spaces within lines (but preserve line breaks)
        lines = text.split('\n')
        lines = [' '.join(line.split()) for line in lines]
        text = '\n'.join(lines)
        
        # Remove excessive blank lines (keep max 1 blank line between sections)
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')
        
        return text.strip()
    
    @staticmethod
    def validate_resume_text(text: str, min_length: int = 100) -> bool:
        """
        Validate that extracted text is sufficient
        
        Args:
            text: Extracted text
            min_length: Minimum acceptable length
            
        Returns:
            True if text is valid
        """
        if not text or len(text.strip()) < min_length:
            return False
        
        # Check for minimum number of lines (indicates real content)
        lines = [l for l in text.split('\n') if l.strip()]
        if len(lines) < 5:
            return False
        
        return True
