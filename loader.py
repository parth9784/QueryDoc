from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.schema import Document
from pptx import Presentation
from typing import List
from dotenv import load_dotenv
from Database import collection
load_dotenv()

COLLECTION_NAME = "my_collection"

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

def create_pdf_docs(pdf_path: str) -> List[Document]:
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    return docs

def load_pptx_as_documents(file_path: str) -> list[Document]:
    prs = Presentation(file_path)
    docs = []

    for i, slide in enumerate(prs.slides):
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slide_text.append(shape.text.strip())
        
        full_text = "\n".join(slide_text).strip()
        if full_text:
            docs.append(Document(page_content=full_text, metadata={"slide": i + 1}))
    
    return docs
    

def create_vector_store(docs:Document,persistant_dir:str) -> int:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persistant_dir,
        collection_name=COLLECTION_NAME,
    )
    return len(chunks)

def query_vector_store(query: str, uuid:str ,k: int = 2) -> List[Document]:
    record = collection.find_one({"uuid": uuid})
    db = Chroma(
        persist_directory=record['persistent_dir'],
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )
    return db.similarity_search(query, k=k)

def get_context_string(query: str, uuid:str ,k: int = 2) -> str:
    docs = query_vector_store(query, uuid ,k)
    context= "\n\n".join([doc.page_content for doc in docs])
    return context
    
