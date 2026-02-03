# Chat with PDF - RAG Application

A full-stack application that allows users to chat with PDF documents using Retrieval Augmented Generation (RAG). Built with FastAPI, OpenAI, FAISS vector store, and vanilla JavaScript.

## ✨ Features

- 🔐 **User Authentication**: JWT-based authentication with registration and login
- 📄 **PDF Upload**: Upload and process PDF documents
- 💬 **AI-Powered Chat**: Ask questions about your documents using GPT-3.5
- 🔍 **RAG Implementation**: Uses vector embeddings and semantic search
- 💾 **Vector Store Persistence**: FAISS vector stores are saved to disk
- 📚 **Document Citations**: Get references to source text with page numbers
- ⚡ **Streaming Responses**: Real-time streaming of AI responses
- 👥 **Multi-User Support**: Each user has their own documents
- 📝 **Chat History**: Persistent chat history per document

## 🏗️ Architecture

### Backend (FastAPI)
- **PDF Processing**: Extracts text from PDFs and chunks it intelligently
- **Vector Store**: Uses FAISS for efficient similarity search
- **Embeddings**: OpenAI's text-embedding-ada-002 model
- **LLM**: GPT-3.5-turbo for generating responses
- **Database**: SQLite for user, document, and chat history storage
- **Authentication**: JWT tokens with bcrypt password hashing

### Frontend (Vanilla JS)
- Clean, modern UI with gradient design
- Real-time chat interface with streaming support
- Document management (upload, select, delete)
- Responsive layout

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Modern web browser

## 🚀 Installation

### 1. Clone or Navigate to the Project

```bash
cd chatwithpdf
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env
# On macOS/Linux: cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your-api-key-here
```

### 3. Frontend Setup

The frontend is vanilla JavaScript and doesn't require installation. Just make sure you have a way to serve the HTML files.

## 🎯 Usage

### 1. Start the Backend Server

```bash
cd backend
python main.py
```

The backend will start on `http://localhost:8000`

### 2. Serve the Frontend

You can use any method to serve the frontend. Here are a few options:

**Option 1: Using Python's built-in server**
```bash
cd frontend
python -m http.server 3000
```

**Option 2: Using VS Code Live Server**
- Install the "Live Server" extension
- Right-click on `index.html` and select "Open with Live Server"

**Option 3: Using Node.js http-server**
```bash
cd frontend
npx http-server -p 3000
```

The frontend will be available at `http://localhost:3000`

### 3. Using the Application

1. **Register/Login**: Create an account or login with existing credentials
2. **Upload PDF**: Click "Choose PDF File" in the sidebar and upload a PDF
3. **Wait for Processing**: The system will extract text, create embeddings, and build the vector store
4. **Select Document**: Click on a document in the sidebar to select it
5. **Ask Questions**: Type your question in the input box and press Enter or click Send
6. **View Responses**: The AI will stream responses with citations from the document

## 🔧 Configuration

Edit `.env` file in the backend directory:

```env
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
MODEL_NAME=gpt-3.5-turbo
EMBEDDING_MODEL=text-embedding-ada-002

# Chunking Configuration
CHUNK_SIZE=1000           # Size of text chunks
CHUNK_OVERLAP=200         # Overlap between chunks

# LLM Configuration
MAX_TOKENS=500           # Max tokens in response
TEMPERATURE=0.7          # Response creativity (0-1)

# Security
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days
```

## 📁 Project Structure

```
chatwithpdf/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database connection and session
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Pydantic schemas
│   ├── auth.py                # Authentication utilities
│   ├── services/
│   │   ├── pdf_service.py     # PDF processing
│   │   ├── vector_service.py  # Vector store management
│   │   └── chat_service.py    # Chat/RAG implementation
│   ├── requirements.txt       # Python dependencies
│   └── .env.example          # Environment variables template
│
└── frontend/
    ├── index.html            # Main HTML file
    └── app.js                # JavaScript application
```

## 🔌 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user

### Documents
- `GET /documents` - List user's documents
- `POST /documents/upload` - Upload PDF
- `DELETE /documents/{id}` - Delete document

### Chat
- `POST /chat` - Get answer (non-streaming)
- `POST /chat/stream` - Get answer (streaming)
- `GET /chat/history/{document_id}` - Get chat history

## 🛠️ Advanced Features

### Adding Support for More File Types

Modify `services/pdf_service.py` to support additional file types (DOCX, TXT, etc.)

### Using Different Vector Stores

Replace FAISS with alternatives:
- **Pinecone**: Cloud-based vector database
- **Chroma**: Embedded vector database
- **Weaviate**: Open-source vector search engine

### Using Different LLMs

Update `config.py` to use different models:
- GPT-4 for better quality
- Claude via Anthropic API
- Open-source models via Ollama

### Adding Document Preprocessing

Enhance `pdf_service.py` with:
- Table extraction
- Image OCR
- Header/footer removal
- Metadata extraction

## 🐛 Troubleshooting

### "OPENAI_API_KEY not found"
Make sure you've created a `.env` file from `.env.example` and added your API key.

### "Module not found"
Ensure you've activated the virtual environment and installed all dependencies:
```bash
pip install -r requirements.txt
```

### CORS errors
The backend is configured to allow all origins. If you have issues, check the CORS middleware in `main.py`.

### Vector store not persisting
Check that the `vector_stores` directory exists and has write permissions.

## 📈 Performance Tips

1. **Chunk Size**: Adjust `CHUNK_SIZE` based on your documents (larger for technical docs, smaller for narrative text)
2. **K-Value**: Modify the `k` parameter in vector search (more chunks = more context but slower)
3. **Model Selection**: Use GPT-4 for better answers or GPT-3.5 for faster responses
4. **Caching**: Implement Redis for caching embeddings and responses

## 🔒 Security Considerations

- Change `SECRET_KEY` in production
- Use HTTPS in production
- Implement rate limiting
- Add input validation
- Sanitize user uploads
- Use environment-specific configurations

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

Built with ❤️ using FastAPI, OpenAI, and FAISS
