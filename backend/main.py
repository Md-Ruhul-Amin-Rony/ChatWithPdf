from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
from datetime import datetime

from database import get_db, init_db
from auth import get_current_user, create_access_token, verify_password, get_password_hash
from models import User, Document, ChatHistory
from schemas import UserCreate, UserLogin, ChatRequest, ChatResponse, DocumentResponse
from services.pdf_service import PDFService
from services.vector_service import VectorStoreService
from services.chat_service import ChatService
from config import settings

app = FastAPI(title="Chat with PDF", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
pdf_service = PDFService()
vector_service = VectorStoreService()
chat_service = ChatService(vector_service)

@app.on_event("startup")
async def startup_event():
    """Initialize database and load vector stores"""
    init_db()
    vector_service.load_all_stores()
    print("✅ Application started successfully")

@app.get("/")
async def root():
    return {"message": "Chat with PDF API is running", "version": "1.0.0"}

# Authentication endpoints
@app.post("/auth/register")
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Generate token
    access_token = create_access_token(data={"sub": db_user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"email": db_user.email, "username": db_user.username}
    }

@app.post("/auth/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": db_user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"email": db_user.email, "username": db_user.username}
    }

# Document endpoints
@app.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and process a PDF document"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Read PDF content
        content = await file.read()
        
        # Extract text from PDF
        text_chunks = pdf_service.extract_text_from_pdf(content, file.filename)
        
        # Create document record
        document = Document(
            filename=file.filename,
            user_id=current_user.id,
            chunk_count=len(text_chunks),
            upload_date=datetime.utcnow()
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Create and persist vector store
        vector_service.create_vector_store(document.id, text_chunks, file.filename)
        
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            upload_date=document.upload_date,
            chunk_count=document.chunk_count
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.get("/documents", response_model=List[DocumentResponse])
async def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all documents for current user"""
    documents = db.query(Document).filter(Document.user_id == current_user.id).all()
    return [
        DocumentResponse(
            id=doc.id,
            filename=doc.filename,
            upload_date=doc.upload_date,
            chunk_count=doc.chunk_count
        )
        for doc in documents
    ]

@app.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a document"""
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete vector store
    vector_service.delete_vector_store(document_id)
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}

# Chat endpoints
@app.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with PDF document (non-streaming)"""
    # Verify document ownership
    document = db.query(Document).filter(
        Document.id == request.document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    try:
        # Get response with citations
        response = chat_service.get_answer(
            request.document_id,
            request.question
        )
        
        # Save to chat history
        chat_history = ChatHistory(
            document_id=request.document_id,
            user_id=current_user.id,
            question=request.question,
            answer=response["answer"],
            timestamp=datetime.utcnow()
        )
        db.add(chat_history)
        db.commit()
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@app.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with PDF document (streaming)"""
    # Verify document ownership
    document = db.query(Document).filter(
        Document.id == request.document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    async def generate():
        full_answer = ""
        citations = None
        
        async for chunk in chat_service.stream_answer(request.document_id, request.question):
            if isinstance(chunk, dict) and "citations" in chunk:
                citations = chunk["citations"]
            else:
                full_answer += chunk
                yield chunk
        
        # Save to chat history after streaming completes
        chat_history = ChatHistory(
            document_id=request.document_id,
            user_id=current_user.id,
            question=request.question,
            answer=full_answer,
            timestamp=datetime.utcnow()
        )
        db.add(chat_history)
        db.commit()
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.get("/chat/history/{document_id}")
async def get_chat_history(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get chat history for a document"""
    # Verify document ownership
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    history = db.query(ChatHistory).filter(
        ChatHistory.document_id == document_id
    ).order_by(ChatHistory.timestamp.desc()).limit(50).all()
    
    return [
        {
            "question": h.question,
            "answer": h.answer,
            "timestamp": h.timestamp
        }
        for h in history
    ]

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
