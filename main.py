from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import shutil
import os
from Database import collection
from loader import create_vector_store, get_context_string, load_pptx_as_documents, create_pdf_docs
from model import ask_with_prompt_template, test_streaming_response
import uuid

app = FastAPI()

UPLOAD_DIR_PDF = "uploaded_files"
os.makedirs(UPLOAD_DIR_PDF, exist_ok=True)

@app.get("/")
def read_root():
    # collection.insert_one({"message": "Hello, World!"})
    return {"Hello": "World"}

@app.post("/upload-pdf/")
async def upload_file(file: UploadFile = File(...)):
    file_id = os.path.splitext(file.filename)[0]
    persist_dir = os.path.join("chroma_dbs", file_id)
    my_id = uuid.uuid4() 
    os.makedirs("chroma_dbs", exist_ok=True)
    if file.filename.endswith('.pdf'):
        file_path = os.path.join(UPLOAD_DIR_PDF, file.filename)

        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
            
        docs = create_pdf_docs(file_path)    
        num_chunks = create_vector_store(docs,persist_dir)
        collection.insert_one({
            "filename": file.filename,
            "chunks_stored": num_chunks,
            'persistent_dir': persist_dir,
            'uuid': str(my_id),
        })
        return {
            "filename": file.filename,
            "status": "Uploaded & embedded successfully!",
            "chunks_stored": num_chunks,
        }

    elif file.filename.endswith('.pptx'):
        file_path = os.path.join(UPLOAD_DIR_PDF, file.filename)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        docs = load_pptx_as_documents(file_path)
        num_chunks = create_vector_store(docs,persist_dir)
        return {
            "filename": file.filename,
            "status": "PPTX uploaded & embedded successfully!",
            "slides_loaded": docs,
        }

    else:
        return JSONResponse(status_code=400, content={"error": "Only .pdf and .pptx files are supported."})




@app.get("/ask/")
async def ask_question(q: str,id: str):
    context = get_context_string(q,id)
    result = ask_with_prompt_template(context, q)
    # await test_streaming_response(context, q)
    return {
        "query": q,
        "context": context,
        "answer": result
    }
    
