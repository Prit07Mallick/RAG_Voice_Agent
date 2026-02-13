import os
from typing import List
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document
from config.settings import settings


class DocumentProcessor:
    """Handles document loading and chunking."""
    
    def __init__(self):
        self.text_splitter = SentenceSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
    
    def load_documents(self, data_dir: str = "./data") -> List[Document]:
        """Load documents from directory."""
        if not os.path.exists(data_dir):
            raise FileNotFoundError(f"Directory '{data_dir}' not found")
        
        reader = SimpleDirectoryReader(data_dir, recursive=True)
        documents = reader.load_data()
        print(f"📄 Loaded {len(documents)} documents")
        return documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks."""
        chunks = self.text_splitter.get_nodes_from_documents(documents)
        print(f"✂️  Split into {len(chunks)} chunks")
        return chunks
    
    def process_directory(self, data_dir: str = "./data") -> List[Document]:
        """Complete processing pipeline."""
        documents = self.load_documents(data_dir)
        chunks = self.chunk_documents(documents)
        return chunks