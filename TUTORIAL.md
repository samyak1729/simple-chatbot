# Building a Modern Chatbot: A Complete Tutorial Series

## Table of Contents
- [Part 1: Understanding the Architecture](#part-1-understanding-the-architecture)
- [Part 2: Setting Up the Backend with FastAPI](#part-2-setting-up-the-backend-with-fastapi)
- [Part 3: Integrating OpenRouter API](#part-3-integrating-openrouter-api)
- [Part 4: Building the Frontend with Streamlit](#part-4-building-the-frontend-with-streamlit)
- [Part 5: Project Management with UV](#part-5-project-management-with-uv)
- [Part 6: Deployment and Best Practices](#part-6-deployment-and-best-practices)

---

## Part 1: Understanding the Architecture

### What We're Building

Before diving into code, let's understand what we're creating:

```
┌─────────────────┐      HTTP/REST       ┌─────────────────┐      HTTPS      ┌──────────────┐
│   Streamlit     │  ═══════════════════►│    FastAPI      │  ════════════►  │  OpenRouter  │
│   Frontend      │                      │    Backend      │                 │     API      │
│  (Port 8501)    │◄═════════════════════│   (Port 8000)   │◄══════════════  │              │
└─────────────────┘                      └─────────────────┘                 └──────────────┘
      User Interface                           API Server                        AI Models
```

### Why This Architecture?

**1. Separation of Concerns**
- Backend handles API logic, authentication, and external calls
- Frontend focuses purely on user experience
- Easy to swap either component independently

**2. Technology Choices**
- **FastAPI**: Modern, fast, automatic API documentation
- **Streamlit**: Rapid prototyping, perfect for ML/AI demos
- **OpenRouter**: Access to multiple AI providers through one API
- **UV**: Modern Python package manager (faster than pip)

**3. Benefits**
- Backend can serve multiple frontend clients (web, mobile, CLI)
- Frontend is stateless and simple
- Easy to test components independently
- Clean API contract between layers

---

## Part 2: Setting Up the Backend with FastAPI

### Step 1: Create the Project Structure

Create a new directory for your project:

```bash
mkdir simple-chatbot
cd simple-chatbot
```

### Step 2: Understanding FastAPI Basics

FastAPI is a modern web framework for building APIs with Python. Here's a minimal example:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}
```

Key concepts:
- **Decorators** (`@app.get`): Define routes and HTTP methods
- **Async functions**: Allow handling multiple requests efficiently
- **Type hints**: FastAPI uses them for automatic validation
- **Automatic docs**: Visit `/docs` to see interactive API documentation

### Step 3: Building Our Backend

Create `backend.py`:

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create FastAPI application instance
app = FastAPI()

# Configure CORS (Cross-Origin Resource Sharing)
# This allows our frontend (on different port) to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get API key from environment variables
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
```

**Key Components Explained:**

1. **Pydantic Models**: Define data structures with validation
```python
class Message(BaseModel):
    role: str      # "user" or "assistant"
    content: str   # The actual message text
```

2. **Request Model**: Defines what the frontend sends
```python
class ChatRequest(BaseModel):
    messages: List[Message]
    model: Optional[str] = "arcee-ai/trinity-large-preview:free"
```

3. **CORS Middleware**: Essential for web apps
   - Browser security prevents requests to different origins
   - Our frontend (localhost:8501) needs to call backend (localhost:8000)
   - CORS headers tell the browser this is allowed

### Step 4: Creating API Endpoints

**Health Check Endpoint**:
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```
Purpose: Simple check to verify server is running. Useful for monitoring.

**Chat Endpoint**:
```python
@app.post("/chat")
async def chat(request: ChatRequest):
    if not OPENROUTER_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    # Prepare headers and payload for OpenRouter
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": request.model,
        "messages": [{"role": m.role, "content": m.content} for m in request.messages]
    }
    
    # Make async HTTP request to OpenRouter
    async with httpx.AsyncClient() as client:
        response = await client.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60.0
        )
        response.raise_for_status()
        return response.json()
```

**Why `httpx.AsyncClient`?**
- Non-blocking I/O: Server can handle other requests while waiting for OpenRouter
- Modern replacement for `requests` with async support
- Better performance under load

---

## Part 3: Integrating OpenRouter API

### What is OpenRouter?

OpenRouter is a unified API for accessing multiple AI models (OpenAI, Anthropic, Google, etc.) through a single interface. Benefits:
- One API key for many models
- Standardized response format
- Built-in fallback mechanisms
- Cost optimization

### Understanding the OpenRouter Request Format

```json
{
  "model": "arcee-ai/trinity-large-preview:free",
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"}
  ]
}
```

**Message Roles:**
- `system`: Sets the AI's behavior/personality (optional)
- `user`: Messages from the human
- `assistant`: Previous AI responses

**Why we need message history:**
AI models are stateless - they don't remember previous messages. We must send the entire conversation each time.

### The Free Model Strategy

We're using `arcee-ai/trinity-large-preview:free` because:
- No cost to use
- Good performance for testing
- Rate limits are reasonable for development
- Easy to upgrade to paid models later

### Error Handling

```python
try:
    response = await client.post(...)
    response.raise_for_status()  # Raises exception for 4xx/5xx status codes
    return response.json()
except httpx.HTTPError as e:
    raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
```

**Best practices:**
- Always handle network errors
- Never expose internal error details to users in production
- Log errors for debugging
- Implement retry logic for production apps

---

## Part 4: Building the Frontend with Streamlit

### What is Streamlit?

Streamlit is a Python library for creating web apps without HTML/CSS/JavaScript. Perfect for:
- Data science demos
- ML model interfaces
- Internal tools
- Rapid prototyping

### Creating the Frontend

Create `frontend.py`:

```python
import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"
```

**Page Configuration:**
```python
st.set_page_config(page_title="Chatbot", page_icon="💬")
st.title("💬 Chatbot")
st.markdown("Powered by OpenRouter")
```

### Managing State with Session State

Streamlit reruns the entire script on every interaction. We need `st.session_state` to persist data:

```python
if "messages" not in st.session_state:
    st.session_state.messages = []
```

This dictionary persists across reruns, storing:
- Chat history
- User preferences
- UI state

### Building the Chat Interface

**Displaying Messages:**
```python
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
```

**The Chat Input:**
```python
if prompt := st.chat_input("Type your message..."):
    # Add user message to state
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(st.session_state.messages, selected_model)
            st.markdown(response)
    
    # Add AI response to state
    st.session_state.messages.append({"role": "assistant", "content": response})
```

**How it works:**
1. User types message, presses Enter
2. Script reruns from top
3. New message added to session state
4. Message displayed
5. Backend API called
6. Response displayed
7. Both messages now in history for next turn

### Sidebar Controls

```python
with st.sidebar:
    st.header("Settings")
    
    # Model selection
    if st.session_state.available_models:
        selected_model = st.selectbox("Select Model", st.session_state.available_models)
    
    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
```

**Sidebar benefits:**
- Keeps main area clean for chat
- Collapsible on mobile
- Intuitive UI pattern

---

## Part 5: Project Management with UV

### Why UV Instead of pip?

UV is a modern Python package manager written in Rust. Advantages:
- **Speed**: 10-100x faster than pip
- **Lock files**: Reproducible builds
- **Unified interface**: Replaces pip, pip-tools, pipx, virtualenv, etc.
- **Modern standards**: Native pyproject.toml support

### Understanding pyproject.toml

Replace `requirements.txt` with `pyproject.toml`:

```toml
[project]
name = "simple-chatbot"
version = "0.1.0"
description = "A simple chatbot using OpenRouter API"
requires-python = ">=3.9"
dependencies = [
    "fastapi>=0.109.0",
    "uvicorn>=0.27.0",
    "httpx>=0.26.0",
    "streamlit>=1.31.0",
    "python-dotenv>=1.0.0",
    "pydantic>=2.6.0",
]

[project.optional-dependencies]
dev = [
    "ruff",
    "pytest",
]
```

**Key sections:**
- `[project]`: Package metadata and dependencies
- `[project.optional-dependencies]`: Extra packages for development
- `[tool.uv]`: UV-specific configuration

### UV Commands

**Initialize project:**
```bash
uv sync
```
- Creates virtual environment if needed
- Installs all dependencies
- Generates `uv.lock` file (like package-lock.json)

**Run commands:**
```bash
uv run python backend.py
uv run streamlit run frontend.py
```
- Automatically activates virtual environment
- No need to manually source `.venv/bin/activate`

**Add dependencies:**
```bash
uv add package-name
```

### Lock Files Explained

`uv.lock` ensures reproducibility:
- Records exact versions of all packages
- Including transitive dependencies
- Everyone gets the same environment
- Commit this file to version control

---

## Part 6: Deployment and Best Practices

### Environment Variables

**Why .env files?**
- Keep secrets out of code
- Different configs for dev/staging/prod
- Easy to change without code changes

**.env.example** (safe to commit):
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

**.env** (never commit):
```
OPENROUTER_API_KEY=sk-or-v1-actual-key-here
```

### Security Checklist

✅ **Never commit secrets**
- Add `.env` to `.gitignore`
- Use `.env.example` as template
- Rotate keys if accidentally exposed

✅ **Input validation**
- FastAPI/Pydantic validates automatically
- Add custom validators for business logic

✅ **Rate limiting**
- Implement on backend to prevent abuse
- Consider API rate limits from OpenRouter

✅ **Error handling**
- Don't expose internal details
- Log errors securely
- Return user-friendly messages

### Production Deployment Options

**Backend (FastAPI):**
- Docker container with Uvicorn
- Cloud platforms: Railway, Render, Fly.io, AWS
- Use Gunicorn with Uvicorn workers for production

**Frontend (Streamlit):**
- Streamlit Cloud (free)
- Docker container
- AWS EC2, Google Cloud Run

**Update BACKEND_URL:**
```python
# Development
BACKEND_URL = "http://localhost:8000"

# Production
BACKEND_URL = "https://your-backend-url.com"
```

### Scaling Considerations

**Current architecture limitations:**
- Single backend instance
- No database (state in memory)
- No authentication
- No message persistence

**Production improvements:**
- Add PostgreSQL for conversation history
- Implement user authentication (OAuth, JWT)
- Use Redis for caching
- Deploy with Kubernetes for auto-scaling
- Add WebSocket support for real-time updates

### Testing Strategy

**Backend tests:**
```python
from fastapi.testclient import TestClient

def test_chat_endpoint():
    client = TestClient(app)
    response = client.post("/chat", json={
        "messages": [{"role": "user", "content": "Hello"}]
    })
    assert response.status_code == 200
```

**Mock external APIs:**
- Use `responses` library or `pytest-httpx`
- Don't hit OpenRouter in unit tests

### Monitoring and Logging

Add structured logging:
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/chat")
async def chat(request: ChatRequest):
    logger.info(f"Chat request: {len(request.messages)} messages")
    # ... rest of code
```

**Tools to consider:**
- Sentry for error tracking
- Prometheus + Grafana for metrics
- Datadog or New Relic for APM

---

## Conclusion

You've built a production-ready chatbot foundation! From here, you can:

1. **Add features**: File uploads, voice input, markdown rendering
2. **Improve UI**: Custom CSS, themes, responsive design
3. **Enhance backend**: Caching, database, user accounts
4. **Deploy**: Docker, cloud platforms, CI/CD pipelines

The modular architecture means you can swap components easily:
- Replace Streamlit with React/Vue
- Switch from OpenRouter to direct OpenAI/Anthropic APIs
- Add more sophisticated backends with FastAPI

### Key Takeaways

1. **Separation of concerns** makes code maintainable
2. **Type hints** enable better tooling and fewer bugs
3. **Async/await** improves performance
4. **Environment variables** keep secrets safe
5. **Modern tools** (UV, FastAPI, Pydantic) boost productivity

Happy coding! 🚀

---

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenRouter Documentation](https://openrouter.ai/docs)
- [UV Documentation](https://docs.astral.sh/uv/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## Project Repository

The complete code is available at: [Your Repository URL]

## License

This tutorial is released under the MIT License. Feel free to use, modify, and distribute!
