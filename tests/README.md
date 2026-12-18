# Testing

## Requirements

Install project dependencies:

```bash
pip install -r requirements.txt
```

## Running Tests

From the project root, run:

```bash
python -m pytest -v
```

Pytest automatically discovers test files and functions following its naming conventions.

## Test Database

Tests use an isolated SQLite database rather than the development MySQL database.

The application and database are initialized through reusable pytest fixtures in `conftest.py`. Database tables are created before each test and cleaned up afterward.