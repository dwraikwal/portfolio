# Contributing Guidelines

Thank you for your interest in contributing to the Portfolio Management System! We welcome contributions from the community.

## How to Contribute

### 1. Reporting Issues

If you find a bug or have a feature request:

1. Check if the issue already exists
2. Create a detailed issue with:
   - Clear title and description
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)

### 2. Submitting Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/portfolio.git
   cd portfolio
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov black flake8 mypy
   ```

4. **Make your changes**
   - Follow PEP 8 style guidelines
   - Add docstrings to functions
   - Write tests for new features
   - Ensure existing tests still pass

5. **Run quality checks**
   ```bash
   # Format code
   black .
   
   # Lint code
   flake8 . --max-line-length=100
   
   # Type check
   mypy . --ignore-missing-imports
   
   # Run tests
   pytest tests/ -v --cov
   ```

6. **Commit your changes**
   ```bash
   git commit -m "feat: brief description of your change"
   ```

   Use conventional commit messages:
   - `feat: ` - New feature
   - `fix: ` - Bug fix
   - `docs: ` - Documentation changes
   - `test: ` - Test additions/modifications
   - `refactor: ` - Code refactoring
   - `perf: ` - Performance improvements

7. **Push and create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

### 3. Code Style Guidelines

- **Python**: PEP 8 compliant
- **Line Length**: Max 100 characters
- **Imports**: Organized and sorted
- **Documentation**: Docstrings for all public functions
- **Type Hints**: Use type annotations where possible

Example:
```python
def calculate_return(
    current_value: float,
    initial_value: float
) -> float:
    """
    Calculate percentage return.
    
    Args:
        current_value: Current portfolio value
        initial_value: Initial portfolio value
    
    Returns:
        Percentage return (0-1)
    """
    return (current_value - initial_value) / initial_value
```

### 4. Testing Requirements

- Write tests for all new features
- Maintain or improve code coverage
- Run full test suite before submitting PR

```bash
# Run tests with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test
pytest tests/test_portfolio.py::test_add_holding -v
```

### 5. Documentation

- Update README.md if adding new features
- Add/update docstrings in code
- Update relevant docs/ files

## Development Workflow

1. **Create Development Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Make Changes**
   - Keep commits small and focused
   - One feature per branch
   - Test changes locally

3. **Submit for Review**
   - Create pull request with clear description
   - Reference related issues
   - Be responsive to review comments

## Code Review Process

- At least one maintainer review required
- Discussions on design decisions welcome
- Constructive feedback appreciated
- Must pass CI/CD checks

## Release Process

- Semantic versioning (MAJOR.MINOR.PATCH)
- Updates tagged and released on schedule
- Each release has changelog

## Community Guidelines

- Be respectful and inclusive
- No harassment or discrimination
- Constructive criticism only
- Report serious issues privately

## Getting Help

- Check existing documentation
- Search closed issues
- Ask in discussions/issues
- Contact maintainers

---

**Thank you for contributing!** 🎉

Your contributions help make this project better for everyone.
