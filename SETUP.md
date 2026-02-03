# Quick Setup Guide

## Step-by-Step Setup

### 1. Install Backend Dependencies

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```powershell
# Copy the example env file
copy .env.example .env

# Open .env in a text editor and add your OpenAI API key
notepad .env
```

Add your OpenAI API key to the `.env` file:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Run the Backend

```powershell
# Make sure you're in the backend directory and venv is activated
python main.py
```

You should see:
```
✅ Application started successfully
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. Run the Frontend

Open a new terminal window:

```powershell
cd frontend
python -m http.server 3000
```

Or use VS Code Live Server:
- Right-click on `frontend/index.html`
- Select "Open with Live Server"

### 5. Access the Application

Open your browser and go to:
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs

## Testing the Application

1. **Register a new account**
   - Click "Register" link
   - Enter username, email, and password
   - Click Register

2. **Upload a PDF**
   - Click "Choose PDF File"
   - Select a PDF from your computer
   - Click "Upload & Process"
   - Wait for processing (may take 30-60 seconds)

3. **Chat with your PDF**
   - Click on the uploaded document in the sidebar
   - Type a question in the input box
   - Press Enter or click Send
   - Watch the AI stream its response!

## Common Issues

### Issue: "OPENAI_API_KEY not found"
**Solution**: Make sure you created the `.env` file and added your API key

### Issue: Import errors
**Solution**: Make sure virtual environment is activated:
```powershell
venv\Scripts\activate
```

### Issue: Can't access frontend
**Solution**: Make sure you're serving the frontend on a local server, not opening the HTML file directly

### Issue: CORS errors
**Solution**: Backend should be running on port 8000, frontend on port 3000

## Need Help?

Check the full README.md for more detailed information and troubleshooting.
