import os
from langchain_community.llms import OpenAI
from app.embeddings import EmbeddingHandler
from app import config
from langchain_community.vectorstores import FAISS

VECTOR_DB_PATH = os.path.join(config.BASE_DIR, "vector_store")


class RAGPipeline:
    def __init__(self):
        self.embedding_handler = EmbeddingHandler()
        self.vector_db_path = VECTOR_DB_PATH
        self.db = self._load_vector_db()

    def _load_vector_db(self):
        if os.path.exists(self.vector_db_path):
            return FAISS.load_local(self.vector_db_path, self.embedding_handler.embedding_model)
        return None

    def ingest_documents(self, file_data: list[tuple]):
        """
        file_data: list of tuples (filename, bytes)
        """
        uploaded_info = self.embedding_handler.process_documents(file_data)
        # Reload FAISS DB after adding documents
        self.db = FAISS.load_local(self.vector_db_path, self.embedding_handler.embedding_model)
        return uploaded_info

    def query(self, question: str):
        """
        Returns answer and context documents
        """
        if self.db is None:
            raise ValueError("No documents have been ingested yet.")

        # Retrieve top 3 relevant chunks
        docs = self.db.similarity_search(question, k=3)
        context_text = "\n".join([doc.page_content for doc in docs])

        # Generate answer using LLM
        prompt = f"Use the following context to answer:\n\n{context_text}\n\nQuestion: {question}"
        llm = OpenAI(model="gpt-3.5-turbo", temperature=0.3)
        answer = llm(prompt)

        return answer, docs
