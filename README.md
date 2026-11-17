# AI Engineering

A hands-on AI Engineering project built with Python. This repository contains practical implementations of Python utilities, configuration validation, CLI tools, and AI engineering concepts.

## Project Structure

```text
AI-Engineering/
├── src/
│   └── config_utils/
│       ├── __init__.py
│       ├── models.py
│       ├── parser.py
│       └── cli.py
├── tests/
│   └── test_parser.py
├── examples/
│   ├── sample.txt
│   ├── malformed.txt
│   └── empty.txt
├── pyproject.toml
└── README.md
```

## Day 3: Configuration CLI

### Overview

A command-line application that reads a configuration file, validates its contents, and generates a JSON output file.

### Features

- Reads configuration from a local text file.
- Validates configuration syntax and values.
- Reuses the configuration validation logic.
- Generates formatted JSON output.
- Provides structured JSON logging.
- Handles missing, empty, and malformed input files.
- Returns meaningful process exit codes.

### Requirements

- Python 3.12 or later
- Virtual environment
- Project dependencies installed

### Installation

Clone the repository and navigate to its directory.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the project:

```powershell
pip install -e .
```

### Input Format

The CLI expects a text file containing key-value pairs in `key=value` format.

Example: `examples/sample.txt`

```text
provider=google_genai
model_name=gemini-3.1-flash-lite
temperature=0.7
```

### Usage

Run the CLI using:

```powershell
python -m config_utils.cli --input examples/sample.txt
```

### JSON Output

After successful validation, the application generates `output.json` in the project root.

Example:

```json
{
    "provider": "google_genai",
    "model_name": "gemini-3.1-flash-lite",
    "temperature": 0.7
}
```

### Logging

The application uses Python's logging module with a custom JSON formatter.

Each log entry includes:

- `timestamp`: Time of the event.
- `level`: Logging severity.
- `logger`: Logger name.
- `message`: Event description.

### Error Handling

The CLI handles:

- Missing input files.
- Empty input files.
- Malformed configuration lines.
- Missing configuration values.
- Invalid temperature values.

### Exit Codes

| Exit Code | Description |
|---|---|
| 0 | Successful execution |
| 1 | Input or configuration processing failure |
| 2 | Invalid command-line arguments |

### Running Tests

Run the test suite:

```powershell
python -m pytest -v
```

Check code quality:

```powershell
ruff check .
ruff format --check .
```

## Development Progress

- Day 1: Python project setup and development tools.
- Day 2: Typed Python, dataclasses, configuration validation, and unit tests.
- Day 3: CLI development, structured logging, error handling, and exit codes.