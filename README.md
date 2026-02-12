# Simple Chatbot

A simple chatbot built with FastAPI backend, Streamlit frontend, and OpenRouter API integration.

## Features

- FastAPI backend with OpenRouter API integration
- Streamlit frontend with chat interface
- Support for multiple AI models
- Free model included: `arcee-ai/trinity-large-preview:free`

## Prerequisites

- Python 3.9 or higher
- OpenRouter API key (get one at [openrouter.ai](https://openrouter.ai))
- UV package manager (recommended)

## Setup

### 1. Clone or Download the Project

```bash
git clone <your-repo-url>
cd simple-chatbot
```

Or download and extract the project files.

### 2. Install UV (if not already installed)

**Linux/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Install Dependencies

```bash
uv sync
```

### 4. Configure Environment Variables

Copy the example environment file:

**Linux/macOS:**
```bash
cp .env.example .env
```

**Windows:**
```cmd
copy .env.example .env
```

Edit `.env` and add your OpenRouter API key:
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

Get your API key at: https://openrouter.ai/keys

## Running the Application

You need to run both the backend and frontend simultaneously.

### Terminal 1: Start the Backend

```bash
uv run python backend.py
```

The backend will start on `http://localhost:8000`

### Terminal 2: Start the Frontend

```bash
uv run streamlit run frontend.py
```

The frontend will open automatically in your browser at `http://localhost:8501`

## Usage

1. Open your browser and go to `http://localhost:8501`
2. The default model is set to `arcee-ai/trinity-large-preview:free` (no cost!)
3. Click "Refresh Models" to see all available models
4. Type your message in the chat input and press Enter
5. Use "Clear Chat" to start a new conversation

## Project Structure

```
simple-chatbot/
├── backend.py          # FastAPI backend
├── frontend.py         # Streamlit frontend
├── pyproject.toml      # UV project configuration
├── .env.example        # Example environment variables
└── .env                # Your environment variables (not committed)
```

## Troubleshooting

### Backend not starting
- Check that port 8000 is not in use
- Verify your OpenRouter API key is correct

### Frontend can't connect
- Make sure the backend is running on port 8000
- Check that the `BACKEND_URL` in `frontend.py` is correct

### Model errors
- Some models require credits on OpenRouter
- The free model (`arcee-ai/trinity-large-preview:free`) should always work with a valid API key

## API Endpoints

- `POST /chat` - Send a chat message
- `GET /health` - Health check
- `GET /models` - Get available models

## License

MIT
