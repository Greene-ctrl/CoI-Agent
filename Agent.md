# Operational Checklist & Coding Standards

## First Operational Checklist
- [ ] Initialize environment: Ensure `requirements.txt` is installed and `config.yaml` is populated.
- [ ] Verify LLM Access: Run a simple test script to ensure `MAIN_LLM_MODEL` and `CHEAP_LLM_MODEL` are accessible.
- [ ] Search Engine Check: Verify Semantic Scholar API key or OpenAlex connectivity.
- [ ] Start Grobid: Ensure Grobid is running for PDF parsing (if using PDF inputs).
- [ ] Backend Initialization: Start the FastAPI server using `python server.py`.

## Coding Conventions
- **Asynchronous Execution**: Always use `asyncio` for LLM and Search API calls. Use `nest_asyncio` if running in environments that already have an event loop.
- **Error Handling**: Use the `retry` logic from `LLM.py` (via `tenacity`) for all external API interactions.
- **Modularity**: Keep agent logic in `agents.py` and infrastructure (API, reporting) in separate modules.
- **Verification**: Always read back modified files and run relevant tests after changes.

## Running the Application
### Backend Server
```bash
python server.py
```
The API will be available at `http://localhost:8000`.

### CLI Entrypoint
```bash
python main.py --topic "Your research topic"
```

## Testing
Run all tests using pytest:
```bash
pytest .
```
