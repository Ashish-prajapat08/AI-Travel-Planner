# AI Travel Planning System with LangGraph

Multi-agent travel planner with a FastAPI backend, React frontend, PostgreSQL memory, and external flight/web-search integrations.

## Architecture

React (`frontend/`) → FastAPI (`api.py`) → LangGraph workflow (`main.py`) → Groq, Tavily, AviationStack, and PostgreSQL.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a PostgreSQL database and a local `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/langgraph_memory_demo
```

Never commit `.env` or API keys.

## Run locally

Start the backend from the project root:

```bash
source .venv/bin/activate
uvicorn api:api --reload --port 8000
```

In a second terminal, start the React app:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, usually `http://localhost:5173`.

The original Streamlit interface is retained as `frontend.py` for reference. It is not required for the React version.

## Project structure

```text
main.py                 # LangGraph agents and reusable planner function
api.py                  # FastAPI endpoints and CORS configuration
frontend/               # React/Vite client
tools/                  # AviationStack and Tavily integrations
frontend.py             # Legacy Streamlit client
```

## API

- `GET /health` checks that the backend is running.
- `POST /plan-trip` accepts `{ "query": "...", "thread_id": "optional-id" }`.

## Limitations

This is a learning/demo project. Prices, availability, and generated recommendations may be incomplete or outdated. Verify details with official providers before booking. The application does not process bookings or payments.

## License and attribution

No license file was included with the source archive. Before publishing a public fork or presenting this code as your own, check the original repository’s license and follow its attribution and redistribution requirements. If no license is available, ask the original author for permission or keep the repository private.
