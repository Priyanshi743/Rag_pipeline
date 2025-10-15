from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from app.rag_pipeline import RAGPipeline
from app.db import DocumentMetadataDB

router = APIRouter(prefix="/api")

# Initialize pipeline and metadata DB
rag_pipeline = RAGPipeline()
metadata_db = DocumentMetadataDB()

# ------------------------
# Upload Documents
# ------------------------
@router.post("/upload")
async def upload_documents(files: list[UploadFile] = File(...)):
    """
    Accepts multiple files (up to 20), extracts text, chunks, stores embeddings, and saves metadata.
    """
    try:
        # Read all uploaded files
        file_data = [(f.filename, await f.read()) for f in files]

        # Ingest files in RAG pipeline
        uploaded_info = rag_pipeline.ingest_documents(file_data)

        # Save metadata to DB
        for info in uploaded_info:
            metadata_db.add_document(info["filename"], info["chunks"], info["pages"])

        return {"message": "Documents uploaded and processed", "files": uploaded_info}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# ------------------------
# Query Documents
# ------------------------
@router.post("/query")
async def query_documents(question: str = Form(...)):
    """
    Accepts a question, retrieves context from uploaded documents, and returns an answer.
    """
    answer, context = rag_pipeline.query(question)
    # Optional: return context as simple text
    context_text = "\n".join([doc.page_content for doc in context]) if context else ""
    return {"question": question, "answer": answer, "context": context_text}

# ------------------------
# View Document Metadata
# ------------------------
@router.get("/metadata")
def get_metadata():
    """
    Returns all uploaded document metadata from the database.
    """
    data = metadata_db.get_all_metadata()
    return JSONResponse(content=data)
