import os
from fastapi import UploadFile
from app import config
from PyPDF2 import PdfReader
import tempfile

# Save uploaded file permanently
async def save_upload(file: UploadFile):
    file_path = os.path.join(config.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    return file_path

# Save temp file for processing
def save_temp_file(filename: str, content: bytes):
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, filename)
    with open(file_path, "wb") as f:
        f.write(content)
    return file_path

# Extract text + page count from PDF
def extract_text_from_pdf(file_path: str, return_pages=False):
    reader = PdfReader(file_path)
    num_pages = len(reader.pages)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    if return_pages:
        return text, num_pages
    return text
