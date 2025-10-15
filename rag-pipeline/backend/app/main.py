from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.rag_pipeline import RAGPipeline
from app.db import DocumentMetadataDB

app = FastAPI(title="RAG Pipeline Backend")

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline and DB
rag_pipeline = RAGPipeline()
metadata_db = DocumentMetadataDB()

@app.get("/")
def root():
    return {"message": "RAG Pipeline Backend is running"}

@app.post("/api/upload")
async def upload_documents(files: list[UploadFile] = File(...)):
    """
    Accepts multiple PDF files, extracts text, chunks, stores embeddings, and saves metadata.
    """
    try:
        if len(files) > 20:
            raise HTTPException(status_code=400, detail="Maximum 20 files allowed per upload.")

        # Read all uploaded files
        file_data = [(f.filename, await f.read()) for f in files]

        # Process documents using RAG pipeline
        uploaded_info = rag_pipeline.ingest_documents(file_data)

        # Save metadata in DB
        for info in uploaded_info:
            metadata_db.add_document(info["filename"], info["chunks"], info["pages"])

        return {"message": "Documents uploaded and processed", "files": uploaded_info}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/query")
async def query_system(question: str = Form(...)):
    """
    Accepts a question, retrieves context from uploaded documents, and returns an answer.
    """
    try:
        answer, context = rag_pipeline.query(question)
        context_text = "\n".join([doc.page_content for doc in context]) if context else ""
        return {"answer": answer, "context": context_text}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/metadata")
async def get_metadata():
    """
    Returns metadata of all uploaded documents.
    """
    return metadata_db.get_all_metadata()
