from io import BytesIO
from typing import List, Dict
import PyPDF2
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import settings

class PDFService:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )
    
    def extract_text_from_pdf(self, pdf_content: bytes, filename: str) -> List[Dict[str, any]]:
        """
        Extract text from PDF and split into chunks with metadata
        
        Args:
            pdf_content: PDF file content as bytes
            filename: Name of the PDF file
            
        Returns:
            List of dictionaries with text chunks and metadata
        """
        try:
            pdf_file = BytesIO(pdf_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            full_text = ""
            page_texts = {}
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                page_texts[page_num + 1] = text
                full_text += f"\n--- Page {page_num + 1} ---\n{text}"
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(full_text)
            
            # Add metadata to chunks
            chunk_data = []
            for i, chunk in enumerate(chunks):
                # Try to determine which page this chunk belongs to
                page_num = self._find_page_number(chunk, page_texts)
                
                chunk_data.append({
                    "text": chunk,
                    "chunk_id": i,
                    "filename": filename,
                    "page": page_num,
                    "total_chunks": len(chunks)
                })
            
            return chunk_data
            
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def _find_page_number(self, chunk: str, page_texts: Dict[int, str]) -> int:
        """
        Find which page a chunk belongs to by matching text
        
        Args:
            chunk: Text chunk to match
            page_texts: Dictionary mapping page numbers to text
            
        Returns:
            Page number (best guess)
        """
        # Remove page markers from chunk
        clean_chunk = chunk.replace("--- Page", "").strip()
        
        # Try to find the page number in the chunk text
        for page_num, page_text in page_texts.items():
            if clean_chunk[:100] in page_text or page_text[:100] in clean_chunk:
                return page_num
        
        # If we can't determine, try to extract from the chunk itself
        lines = chunk.split('\n')
        for line in lines:
            if '--- Page' in line:
                try:
                    page_num = int(line.split('Page')[1].split('---')[0].strip())
                    return page_num
                except:
                    pass
        
        return 1  # Default to page 1 if we can't determine
