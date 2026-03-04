from typing import BinaryIO, List
import io
from pypdf import PdfReader
from docx import Document as DocxDocument
from app.core.logging import log
from app.utils.text_splitter import text_splitter


class DocumentProcessor:
    
    @staticmethod
    async def extract_text_from_pdf(file_data: bytes) -> str:
        try:
            pdf_file = io.BytesIO(file_data)
            reader = PdfReader(pdf_file)
            
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            log.error(f"Error extracting text from PDF: {e}")
            raise
    
    @staticmethod
    async def extract_text_from_docx(file_data: bytes) -> str:
        try:
            docx_file = io.BytesIO(file_data)
            doc = DocxDocument(docx_file)
            
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text.strip()
        except Exception as e:
            log.error(f"Error extracting text from DOCX: {e}")
            raise
    
    @staticmethod
    async def extract_text_from_txt(file_data: bytes) -> str:
        try:
            text = file_data.decode('utf-8')
            return text.strip()
        except UnicodeDecodeError:
            try:
                text = file_data.decode('latin-1')
                return text.strip()
            except Exception as e:
                log.error(f"Error extracting text from TXT: {e}")
                raise
    
    async def process_document(self, file_data: bytes, file_type: str) -> str:
        file_type = file_type.lower()
        
        if file_type == "pdf" or file_type == "application/pdf":
            return await self.extract_text_from_pdf(file_data)
        elif file_type == "docx" or file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            return await self.extract_text_from_docx(file_data)
        elif file_type == "txt" or file_type == "text/plain":
            return await self.extract_text_from_txt(file_data)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    async def process_and_chunk_document(
        self,
        file_data: bytes,
        file_type: str,
        metadata: dict = None
    ) -> List[dict]:
        text = await self.process_document(file_data, file_type)
        
        if not text:
            raise ValueError("No text extracted from document")
        
        chunks = text_splitter.split_text_with_metadata(text, metadata)
        
        log.info(f"Processed document into {len(chunks)} chunks")
        return chunks


document_processor = DocumentProcessor()
