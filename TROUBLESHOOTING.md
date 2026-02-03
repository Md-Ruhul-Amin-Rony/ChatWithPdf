# Troubleshooting Guide

## Common Issues and Solutions

### Installation Issues

#### Issue: `pip install` fails with "error: Microsoft Visual C++ 14.0 is required"
**Solution**: 
- Install Microsoft C++ Build Tools from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Or use pre-built wheels: `pip install --only-binary :all: faiss-cpu`

#### Issue: `No module named 'pydantic_settings'`
**Solution**:
```bash
pip install --upgrade pydantic pydantic-settings
```

#### Issue: Virtual environment activation fails
**Solution for Windows PowerShell**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Runtime Issues

#### Issue: "OPENAI_API_KEY not found in environment"
**Solutions**:
1. Check if `.env` file exists in backend directory
2. Verify `.env` contains: `OPENAI_API_KEY=sk-...`
3. Make sure there are no spaces around the `=` sign
4. Restart the backend server after editing `.env`

#### Issue: "Failed to connect to database"
**Solution**:
- The database is created automatically
- Ensure you have write permissions in the backend directory
- Check if `chatwithpdf.db` file can be created

#### Issue: "Vector store not found"
**Solution**:
- Upload the PDF again
- Check if `vector_stores` directory exists
- Ensure write permissions for the directory

#### Issue: Frontend can't connect to backend
**Checklist**:
1. Backend running on http://localhost:8000? Check terminal
2. Frontend served on http://localhost:3000?
3. Check browser console for CORS errors
4. Verify API_URL in `app.js` is set to `http://localhost:8000`

#### Issue: PDF upload fails with "Error processing PDF"
**Possible causes**:
1. **Corrupted PDF**: Try a different PDF
2. **Scanned PDF**: Text extraction doesn't work on images (need OCR)
3. **Protected PDF**: Remove password protection first
4. **Large PDF**: May timeout - try smaller PDFs first

#### Issue: Streaming doesn't work
**Solutions**:
1. Use `/chat` endpoint instead of `/chat/stream` for non-streaming
2. Check browser compatibility (modern browsers required)
3. Ensure backend logs show streaming is working

### OpenAI API Issues

#### Issue: "Rate limit exceeded"
**Solutions**:
1. Wait a few seconds between requests
2. Upgrade your OpenAI API plan
3. Reduce the number of chunks retrieved (lower K value)

#### Issue: "Invalid API key"
**Solutions**:
1. Verify your API key at https://platform.openai.com/api-keys
2. Generate a new key if needed
3. Ensure key has access to required models
4. Check for extra spaces in `.env` file

#### Issue: "Model not found"
**Solution**:
Change MODEL_NAME in `.env` to a model you have access to:
```env
MODEL_NAME=gpt-3.5-turbo  # Most common
# or
MODEL_NAME=gpt-4  # If you have access
```

### Performance Issues

#### Issue: PDF processing is very slow
**Tips**:
1. Use smaller PDFs for testing (< 50 pages)
2. Reduce CHUNK_SIZE in `.env` (but may affect quality)
3. Check your internet connection (API calls to OpenAI)

#### Issue: Chat responses are slow
**Tips**:
1. Reduce MAX_TOKENS in `.env`
2. Lower the K value in vector search (retrieve fewer chunks)
3. Use gpt-3.5-turbo instead of gpt-4

#### Issue: High OpenAI API costs
**Cost reduction strategies**:
1. Use gpt-3.5-turbo instead of gpt-4
2. Reduce MAX_TOKENS for shorter responses
3. Lower K value to retrieve fewer chunks
4. Implement response caching for repeated questions

### Frontend Issues

#### Issue: Login/Register doesn't work
**Checklist**:
1. Check browser console for errors
2. Verify backend is running
3. Check if email format is valid
4. Ensure password meets requirements (if any)

#### Issue: Can't see uploaded documents
**Solutions**:
1. Refresh the page
2. Check if upload completed successfully
3. Verify token is valid (try logging out and back in)

#### Issue: Chat messages don't appear
**Solutions**:
1. Check if document is selected (highlighted in sidebar)
2. Verify messageInput is enabled
3. Check browser console for JavaScript errors

### Browser Compatibility

**Recommended Browsers**:
- Chrome 90+
- Firefox 88+
- Edge 90+
- Safari 14+

**Known Issues**:
- IE11: Not supported (use modern browser)
- Older browsers: Streaming may not work

## Debug Mode

### Enable Verbose Logging

Edit `main.py` and add:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Backend Logs

Look for:
- API key validation
- PDF processing steps
- Vector store operations
- Database queries
- OpenAI API calls

### Check Frontend Console

Open browser DevTools (F12) and look for:
- Network errors
- JavaScript errors
- API response status codes

## Testing Checklist

### Backend Health Check
```bash
# Test if backend is running
curl http://localhost:8000

# Test with browser
# Visit: http://localhost:8000/docs
```

### Frontend Health Check
```bash
# Should serve the HTML file
curl http://localhost:3000

# Or open in browser: http://localhost:3000
```

### API Testing

Use the interactive docs at http://localhost:8000/docs:
1. Register a user
2. Login to get token
3. Upload a document
4. Test chat endpoint

## Environment Variables Reference

```env
# Required
OPENAI_API_KEY=sk-...                    # Your OpenAI API key

# Database (optional)
DATABASE_URL=sqlite:///./chatwithpdf.db  # SQLite by default

# Security (optional)
SECRET_KEY=your-secret-key               # Change in production
ALGORITHM=HS256                           # JWT algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=10080        # 7 days

# Vector Store (optional)
VECTOR_STORE_PATH=./vector_stores        # Local directory
CHUNK_SIZE=1000                          # Characters per chunk
CHUNK_OVERLAP=200                        # Overlap between chunks

# LLM (optional)
MODEL_NAME=gpt-3.5-turbo                 # OpenAI model
EMBEDDING_MODEL=text-embedding-ada-002   # Embedding model
MAX_TOKENS=500                           # Max response length
TEMPERATURE=0.7                          # Response creativity (0-1)
```

## Logs Location

- **Backend logs**: Terminal where you run `python main.py`
- **Frontend logs**: Browser DevTools Console (F12)
- **Vector stores**: `backend/vector_stores/` directory
- **Database**: `backend/chatwithpdf.db` file

## Getting Help

### Before Asking for Help

1. Check this troubleshooting guide
2. Review the README.md
3. Check backend terminal for errors
4. Check browser console for errors
5. Verify all prerequisites are installed

### Include in Your Question

1. What you were trying to do
2. What happened instead
3. Error messages (full text)
4. Backend logs
5. Browser console logs
6. Your environment (OS, Python version)

## Useful Commands

```bash
# Check Python version
python --version

# List installed packages
pip list

# Update a package
pip install --upgrade package-name

# Test OpenAI API key
python -c "import openai; print(openai.OpenAI(api_key='your-key').models.list())"

# Check if port is in use
netstat -ano | findstr :8000

# Kill process on port (Windows)
taskkill /PID <process_id> /F

# Clear browser cache
Ctrl + Shift + Delete
```

## Reset Everything

If nothing works, try a complete reset:

```bash
# Backend
cd backend
deactivate  # if venv active
rmdir /s venv
rmdir /s vector_stores
del chatwithpdf.db
del .env

# Start fresh
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your API key
python main.py
```

## FAQ

**Q: Can I use this offline?**
A: No, it requires internet connection for OpenAI API calls.

**Q: Can I use local LLMs instead of OpenAI?**
A: Yes, but you'll need to modify the code to use Ollama or similar.

**Q: What PDF formats are supported?**
A: Text-based PDFs only. Scanned PDFs need OCR support (not included).

**Q: How many documents can I upload?**
A: No hard limit, but consider storage and performance.

**Q: Can I use this commercially?**
A: Check OpenAI's terms of service for commercial use.

**Q: Is my data private?**
A: Data is sent to OpenAI for processing. Review their privacy policy.

**Q: Can multiple people use the same account?**
A: Technically yes, but each user should have their own account.

---

Still having issues? Check the GitHub issues or create a new one with details.
