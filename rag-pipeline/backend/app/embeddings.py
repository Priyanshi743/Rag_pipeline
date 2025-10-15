import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from app import config
from app import utils
from PyPDF2 import PdfReader

VECTOR_DB_PATH = os.path.join(config.BASE_DIR, "vector_store")


class EmbeddingHandler:
    def __init__(self):
        self.embedding_model = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
        self.vector_db_path = VECTOR_DB_PATH

    def process_documents(self, file_data: list[tuple]):
        """
        file_data: list of tuples (filename, file bytes)
        Returns list of dicts with filename, chunks, pages
        """
        uploaded_info = []
        all_chunks = []

        for filename, content in file_data:
            # Save temp file
            temp_path = utils.save_temp_file(filename, content)

            # Extract text and page count
            text, pages = utils.extract_text_from_pdf(temp_path, return_pages=True)

            if pages > 1000:
                raise ValueError(f"File '{filename}' exceeds 1000 pages (found {pages})")

            # Split text into chunks
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
            documents = [{"page_content": text, "metadata": {"filename": filename}}]
            chunks = splitter.split_documents(documents)
            all_chunks.extend(chunks)

            uploaded_info.append({"filename": filename, "chunks": len(chunks), "pages": pages})

        # Create or update FAISS vector store
        if not os.path.exists(self.vector_db_path):
            db = FAISS.from_documents(all_chunks, self.embedding_model)
        else:
            db = FAISS.load_local(self.vector_db_path, self.embedding_model)
            db.add_documents(all_chunks)
        db.save_local(self.vector_db_path)

        return uploaded_info
