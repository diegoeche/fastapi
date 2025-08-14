# FastAPI Project Commands and Guidelines

## Core Commands
- Install dependencies: `uv sync`
- Run server: `uv run uvicorn main:app --reload`
- Run all tests: `uv run pytest -v`
- Run single test: `uv run pytest test_hello.py::test_read_root -v`
- Lint/format: Use ruff (installed via uv)

## Code Style Guidelines
- Python 3.11+ required
- Use FastAPI best practices
- Type hints encouraged but not required
- Follow standard Python naming conventions (snake_case for functions/variables, PascalCase for classes)
- Keep API endpoints simple and focused
- Use pytest for testing with TestClient
- Import only what's needed
- Error handling should be explicit when needed

## Testing
- Place tests in separate files prefixed with test_
- Use TestClient for API testing
- Each test should be independent
- Use assertions to validate responses

## Project Structure
- main.py: Main application entry point
- test_*.py: Test files
- pyproject.toml: Dependencies
- uv.lock: Locked dependencies

Built with uv package manager.