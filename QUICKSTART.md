# 🚀 Quick Start - Chat with PDF

## What You've Got

A complete, production-ready chat application with:
- ✅ PDF upload and processing
- ✅ RAG (Retrieval Augmented Generation) implementation
- ✅ Vector store with FAISS (persistent)
- ✅ Document citations with page numbers
- ✅ Streaming responses
- ✅ User authentication (JWT)
- ✅ Multi-user support
- ✅ Chat history
- ✅ Beautiful, modern UI

## 🎯 3-Minute Setup

### 1️⃣ Get an OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create a new secret key
3. Copy it (starts with `sk-...`)

### 2️⃣ Setup Backend
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env  # Add your OpenAI API key
```

### 3️⃣ Run Backend
```powershell
python main.py
```

### 4️⃣ Run Frontend
Open a new terminal:
```powershell
cd frontend
python -m http.server 3000
```

### 5️⃣ Open Browser
Go to: http://localhost:3000

## 🎮 How to Use

1. **Register** - Create an account (email + password)
2. **Upload** - Choose a PDF file and click "Upload & Process"
3. **Wait** - Processing takes 10-30 seconds depending on PDF size
4. **Chat** - Ask questions about your document!

## 📝 Example Questions to Try

After uploading a document, try asking:
- "What is this document about?"
- "Summarize the main points"
- "What does it say about [specific topic]?"
- "List the key findings"
- "Explain [concept] from the document"

## 🏗️ Project Structure

```
chatwithpdf/
├── backend/              # FastAPI server
│   ├── main.py          # API endpoints
│   ├── services/        # PDF, Vector, Chat services
│   ├── config.py        # Configuration
│   └── requirements.txt # Dependencies
│
├── frontend/            # Vanilla JS app
│   ├── index.html      # UI
│   └── app.js          # Logic
│
├── README.md           # Full documentation
├── SETUP.md           # Detailed setup guide
├── FEATURES.md        # Feature list & architecture
└── TROUBLESHOOTING.md # Debug guide
```

## 🔑 Key Files

- `backend/.env` - Your API key and config
- `backend/main.py` - API server
- `backend/services/chat_service.py` - RAG implementation
- `frontend/index.html` - UI
- `frontend/app.js` - Frontend logic

## ⚙️ Configuration

Edit `backend/.env` to customize:

```env
# Required
OPENAI_API_KEY=sk-your-key-here

# Optional - Adjust for better results
CHUNK_SIZE=1000          # Size of text chunks
CHUNK_OVERLAP=200        # Overlap between chunks
MAX_TOKENS=500          # Max response length
TEMPERATURE=0.7         # Creativity (0=factual, 1=creative)
MODEL_NAME=gpt-3.5-turbo  # Use gpt-4 for better quality
```

## 💡 Pro Tips

1. **Start Small** - Test with a small PDF (5-10 pages) first
2. **Clear Questions** - Ask specific questions for better answers
3. **Check Citations** - Use the citations to verify information
4. **Adjust Settings** - Tune CHUNK_SIZE and TEMPERATURE for your needs
5. **Cost Control** - Use gpt-3.5-turbo for lower costs

## 🐛 Common Issues

**"OPENAI_API_KEY not found"**
→ Make sure you created `.env` file from `.env.example` and added your key

**"Module not found"**
→ Activate virtual environment: `venv\Scripts\activate`

**Frontend can't connect**
→ Make sure backend is running on port 8000

**PDF upload fails**
→ Try a text-based PDF (not scanned image)

See TROUBLESHOOTING.md for more solutions.

## 📊 What Happens When You Upload a PDF

1. **Extract Text** - Reads all pages from PDF
2. **Chunk Text** - Splits into 1000-character chunks with overlap
3. **Generate Embeddings** - Sends chunks to OpenAI for vectorization
4. **Create Index** - Builds FAISS vector store
5. **Save to Disk** - Persists vector store for reuse

## 💬 What Happens When You Ask a Question

1. **Embed Query** - Converts your question to a vector
2. **Search** - Finds top 4 most similar chunks
3. **Build Context** - Combines relevant chunks
4. **Generate Answer** - GPT-3.5 creates response
5. **Stream Response** - Sends answer token by token
6. **Save History** - Stores in database

## 🎨 UI Features

- **Gradient Design** - Beautiful purple gradient background
- **Sidebar** - Document list and upload
- **Chat Area** - Messages with streaming
- **Citations** - Source references for each answer
- **Authentication** - Secure login/register
- **Responsive** - Works on different screen sizes

## 📈 Next Steps

Once you're comfortable with the basics:

1. **Try Different Models** - Switch to GPT-4 in `.env`
2. **Adjust Chunking** - Experiment with CHUNK_SIZE
3. **Upload Multiple PDFs** - Test with different documents
4. **Review Code** - Check out the services/ folder
5. **Customize UI** - Edit index.html and app.js
6. **Add Features** - See FEATURES.md for ideas

## 📚 Documentation

- **README.md** - Complete documentation
- **SETUP.md** - Detailed setup instructions
- **FEATURES.md** - All features and architecture
- **TROUBLESHOOTING.md** - Debug guide
- **This file** - Quick reference

## 🔗 Important URLs

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs (Interactive!)
- OpenAI API Keys: https://platform.openai.com/api-keys

## 💰 Cost Estimate

With OpenAI's pricing (as of 2024):
- **Embeddings**: ~$0.10 per 1M tokens
- **GPT-3.5-turbo**: ~$0.50 per 1M tokens

A typical 10-page PDF:
- Upload: ~$0.01 (one-time)
- Each question: ~$0.001

Very affordable for personal use!

## 🎓 Learning Resources

To understand how this works:
1. **RAG Basics** - https://www.promptingguide.ai/techniques/rag
2. **FAISS** - https://github.com/facebookresearch/faiss
3. **OpenAI Embeddings** - https://platform.openai.com/docs/guides/embeddings
4. **FastAPI** - https://fastapi.tiangolo.com

## 🤝 Contributing Ideas

Ways to improve this project:
- Support for more file types (DOCX, TXT)
- Multiple document queries
- Better citation display
- Export chat to PDF
- Dark mode
- Mobile optimization
- Voice input/output

## ⚠️ Important Notes

1. **API Costs** - You'll be charged for OpenAI API usage
2. **Data Privacy** - Content is sent to OpenAI for processing
3. **Production Use** - Change SECRET_KEY in .env for production
4. **Backups** - Back up your .db file and vector_stores/ folder

## 🎉 You're Ready!

Everything is set up and ready to go. Just:
1. Add your OpenAI API key to `.env`
2. Run the backend and frontend
3. Start chatting with your PDFs!

**Have fun and happy chatting! 🚀**

---

Need help? Check TROUBLESHOOTING.md or the full README.md
