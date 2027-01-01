# QueryMindAI

Turn natural language questions into executable SQL against your local SQLite database. This project uses LangChain with local Ollama models and runs on the ultra-fast `uv` Python package manager.

## Features
- Automatic schema extraction from `data/amazon.db`
- Natural language to SQL using local LLM (Ollama)
- Deterministic SQL generation (`temperature=0`)
- Easily switch models (e.g. DeepSeek-R1 vs QwenCoder)
- FastAPI backend and Streamlit frontend
- Fast environment setup and dependency management via `uv`

## Tech Stack
- Python 3.11+
- SQLite (`data/amazon.db`)
- SQLAlchemy for schema introspection
- LangChain Core + Community + Ollama integration
- Ollama local models (recommend: `qwen2.5-coder:7b` for speed)
- `uv` for dependency resolution, syncing, and running

## Architecture
1. FastAPI extracts the SQLite schema using SQLAlchemy
2. The schema and question are sent to a local Ollama model
3. The generated read-only SQL is validated and executed against SQLite
4. The API returns the SQL and result rows
5. Streamlit displays the result through the API

```
main.py (Streamlit UI)
└─ FastAPI `/query` -> QueryService -> SQLGenerator + Database
```

## Prerequisites
- Install Ollama: https://ollama.com/download
- Pull a model (choose one):
  - Fast coder model:
    ```bash
    ollama pull qwen2.5-coder:7b
    ```
  - Reasoning model (slower):
    ```bash
    ollama pull deepseek-r1:8b
    ```
- The application database is `data/amazon.db`.
- To create a local sample database, run:
  ```bash
  uv run python tests/fixtures/create_database.py
  ```

## Setup (UV)
No need to manually create a virtual environment—`uv` handles it.

```bash
# Install uv if not present
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies from pyproject.toml
uv sync

# Start the API
uv run uvicorn src.api.app:app --reload

# In a second terminal, start the frontend
uv run streamlit run main.py
```

To add a new dependency:
```bash
uv add package_name
```

To upgrade dependencies:
```bash
uv lock --upgrade
uv sync
```

## Usage

Start the API and frontend using the commands above, then open the Streamlit URL
shown in the terminal. The API also exposes `/health`, `/models`, and `/query`.

### Switching Models
Select an installed model in the Streamlit UI, or pass `model_name` to the
`/query` endpoint. The default model is configured in `src/config.py`.
If you use DeepSeek-R1 models and see long delays, they generate hidden reasoning. Mitigations:
- Add: "Do not use <think> tags." to system prompt
- Strip with regex: `re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL)`
- Prefer a non-reasoning coder model for performance

### SQL Safety

The database layer rejects empty, non-`SELECT`, and non-`WITH` statements and
also opens SQLite in query-only mode before execution.

## Performance Tips
- Use smaller local models (`qwen2.5-coder:7b`) for snappy responses
- Keep `temperature=0` for deterministic output
- Cache schema: avoid recomputing `extract_schema` each call
- (Advanced) Stream model output and stop at first semicolon `;` if the model over-explains

## Troubleshooting
| Issue | Cause | Fix |
|-------|-------|-----|
| Long response time | Reasoning model generating chains | Switch to coder model |
| SQL errors (no such column) | Model hallucinated | Strengthen prompt, show schema clearly |
| Empty results | Query valid but data missing | Inspect `amazon.db` contents |
| Ollama connection error | Service not running | Run `ollama serve` or open app |

## Roadmap / Ideas
- Improve the Streamlit frontend
- Add SQL validation & sandboxing
- Implement caching layer for repeated queries
- Expand API, SQL validation, and integration tests
- Support multiple databases (Postgres, DuckDB)

## Security Notes
Executing arbitrary LLM-generated SQL can be risky. Restrict to read-only queries and sanitize user inputs if you later interpolate values.

## Contributing
1. Fork & branch
2. Make changes
3. Run `uv sync && uv run python -m py_compile main.py`
4. Submit PR

## License
MIT (adjust in `pyproject.toml` if you choose a different one)

---
Built with local AI + fast Python tooling.
