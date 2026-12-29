# Calculator

A Python calculator project with comprehensive unit tests and strict type checking.

## Development Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install development dependencies:
   ```bash
   pip install -e .[dev]
   ```

3. Run tests:
   ```bash
   pytest
   ```

4. Run type checking:
   ```bash
   mypy src tests
   ```
