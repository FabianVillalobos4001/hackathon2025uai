# app/services/document_processor.py
import os
import asyncio
from pathlib import Path
from typing import Optional
import PyPDF2
from docx import Document
from pptx import Presentation
import aiofiles

class DocumentProcessor:
    """Procesa diferentes tipos de documentos para extraer texto"""
    
    def __init__(self):
        self.supported_types = {
            'application/pdf': self._process_pdf,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._process_docx,
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': self._process_pptx,
            'text/plain': self._process_txt,
        }
    
    async def process_document(self, file_path: str, mimetype: str) -> str:
        """Procesa un documento y extrae su contenido de texto"""
        try:
            if mimetype not in self.supported_types:
                raise ValueError(f"Tipo de archivo no soportado: {mimetype}")
            
            processor = self.supported_types[mimetype]
            content = await processor(file_path)
            
            if not content or len(content.strip()) == 0:
                raise ValueError("No se pudo extraer contenido del documento")
            
            return content.strip()
            
        except Exception as e:
            print(f"Error procesando documento {file_path}: {e}")
            raise e
    
    async def _process_pdf(self, file_path: str) -> str:
        """Extrae texto de un archivo PDF"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error procesando PDF: {e}")
    
    async def _process_docx(self, file_path: str) -> str:
        """Extrae texto de un archivo DOCX"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error procesando DOCX: {e}")
    
    async def _process_pptx(self, file_path: str) -> str:
        """Extrae texto de un archivo PPTX"""
        try:
            prs = Presentation(file_path)
            text = ""
            
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
            
            return text
        except Exception as e:
            raise Exception(f"Error procesando PPTX: {e}")
    
    async def _process_txt(self, file_path: str) -> str:
        """Lee un archivo de texto plano"""
        try:
            async with aiofiles.open(file_path, mode='r', encoding='utf-8') as file:
                content = await file.read()
                return content
        except UnicodeDecodeError:
            # Intentar con latin-1 si utf-8 falla
            async with aiofiles.open(file_path, mode='r', encoding='latin-1') as file:
                content = await file.read()
                return content
        except Exception as e:
            raise Exception(f"Error procesando TXT: {e}")
    
    def is_supported(self, mimetype: str) -> bool:
        """Verifica si el tipo de archivo es soportado"""
        return mimetype in self.supported_types
    
    def get_supported_types(self) -> list:
        """Retorna la lista de tipos de archivo soportados"""
        return list(self.supported_types.keys())
