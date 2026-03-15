# Toronto Traffic Collision Analytics Tool

## Project Overview

The **Toronto Traffic Collision Analytics Tool** is a modular data analytics application designed to explore and analyze traffic collision patterns in Toronto. The project applies Agile development practices across two sprints to build reusable analytics functions and an interactive dashboard that helps identify key traffic safety insights.

Using Python-based data analysis and a lightweight Streamlit interface, the tool allows users to explore collision trends such as high-risk locations, time-based patterns, and vulnerable road user involvement.

The goal of the project is to demonstrate the integration of **Agile software development practices, modular analytics design, and data-driven insights** in a collaborative team environment.

---

## Key Features

The analytics tool provides insights into several aspects of traffic collisions:

- **Collisions by Hour of Day**
  Identify peak periods when collisions are most frequent.

- **High-Risk Neighbourhood Identification**
  Detect areas with the highest number of reported collisions.

- **Collision Severity Analysis**
  Explore patterns related to injury and fatality occurrences.

- **Pedestrian Involvement Analysis**
  Assess how often pedestrians are involved in collisions.

- **Cyclist Involvement Analysis**
  Examine collision risks affecting cyclists.

- **Interactive Dashboard**
  Visualize analytics through an interactive Streamlit interface.

---

## Technologies Used

The project uses the following technologies:

**Programming Language**
- Python

**Data Processing**
- Pandas
- NumPy

**Visualization**
- Matplotlib
- Seaborn

**Testing & Quality Assurance**
- pytest (Unit testing)
- pytest-cov (Coverage reporting)
- flake8 (Linting)
- black (Code formatting)
- isort (Import sorting)
- mypy (Type checking)
- bandit (Security scanning)
- safety (Vulnerability checking)

**CI/CD & Automation**
- GitHub Actions (CI/CD pipeline)
- pre-commit (Code quality hooks)
- Makefile (Build automation)

---

## 🚀 Quick Start

### Initial Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd toronto-traffic-collision-analytics-tool
   ```

2. **Run automated setup**
   ```bash
   python scripts/setup.py
   ```
   This will install all dependencies, set up pre-commit hooks, and run initial tests.

### Development Workflow

1. **Activate virtual environment** (if not using the setup script)
   ```bash
   # On Windows
   .venv\Scripts\activate

   # On macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

4. **Run the interactive dashboard**
   ```bash
   streamlit run dashboard.py
   ```
   This will start the Streamlit dashboard at `http://localhost:8501`

---

## 📊 Interactive Dashboard

The project includes a modular Streamlit dashboard for visualizing collision analytics with a professional, configuration-driven architecture:

### Dashboard Features

- **Key Metrics Overview**: Total collisions, injury/fatality rates, peak hours
- **Time Pattern Analysis**: Hourly and monthly collision trends
- **Location Analysis**: Neighbourhood and district-level insights
- **Severity Analysis**: Injury and fatality collision patterns
- **Interactive Charts**: Dynamic visualizations with filtering capabilities
- **Data Quality Monitoring**: Real-time data validation and quality metrics
- **Advanced Filtering**: Date range, severity, and location-based filtering

### Dashboard Architecture

The dashboard follows a modular, configuration-driven design for maximum reusability and maintainability:

```
dashboard/
├── __init__.py                    # Dashboard package with public API
├── dashboard.py                   # Main dashboard entry point
├── config.py                      # Centralized configuration settings
├── constants.py                   # Constants and enumerations
├── utils.py                       # Utility functions for data processing
├── layouts.py                     # Reusable UI layout components
├── components/                    # Modular dashboard components
│   ├── __init__.py               # Component exports
│   ├── data_loader.py            # Data loading and filtering utilities
│   ├── metrics.py                # Key metrics display components
│   └── charts.py                 # Chart generation and visualization
└── pages/                        # Additional dashboard pages (extensible)
    └── __init__.py
```

### Key Architectural Benefits

- **Configuration-Driven**: All settings centralized in `config.py` for easy customization
- **Modular Components**: Reusable components that can be imported independently
- **Error Handling**: Comprehensive error handling and logging throughout
- **Type Safety**: Full type hints and enumerations for better code quality
- **Testing Ready**: Each component designed for easy unit testing
- **Extensible**: Easy to add new analysis types and visualizations

### Dashboard Development

The dashboard is designed with modularity in mind:
- **Components**: Reusable UI components in `dashboard/components/`
- **Layouts**: Standardized layout patterns in `dashboard/layouts.py`
- **Configuration**: Centralized settings in `dashboard/config.py`
- **Utilities**: Common functions in `dashboard/utils.py`
- **Data Integration**: Easy integration with analytics functions from `src/` and `data_pipeline/`

### Using Dashboard Components

```python
# Import specific components
from dashboard.config import DASHBOARD_CONFIG
from dashboard.components.metrics import display_key_metrics
from dashboard.components.charts import display_collision_charts
from dashboard.layouts import render_header

# Or import the entire package
import dashboard
```

### Running the Dashboard

```bash
# From project root
streamlit run dashboard.py
```

The dashboard will automatically:
- Load sample collision data (placeholder for real data integration)
- Display key performance metrics
- Generate interactive charts for different analysis types
- Provide filtering and exploration capabilities
- Show data quality metrics and validation status

---

## 🧪 Testing & Quality Assurance

### Automated Testing Framework

This project includes a comprehensive automated testing framework with:

- **Unit Tests**: Individual function testing with pytest
- **Integration Tests**: Multi-function workflow testing
- **Performance Tests**: Large dataset handling validation
- **Edge Case Tests**: Boundary condition and error handling
- **Code Quality**: Automated linting, formatting, and type checking
- **Security Scanning**: Automated vulnerability detection
- **CI/CD Pipeline**: Automated testing on every push/PR

### Running Tests

#### Using Python Script (Cross-platform)
```bash
# Run all tests
python scripts/dev.py test

# Run tests with coverage
python scripts/dev.py test-cov

# Run fast tests only (skip slow tests)
python scripts/dev.py test-fast

# Run comprehensive quality checks
python scripts/dev.py quality

# Run CI pipeline locally
python scripts/dev.py ci
```

#### Using Make (Linux/macOS/Windows with Make)
```bash
# Run all tests
make test

# Run tests with coverage
make test-cov

# Run comprehensive quality checks
make quality

# Run CI pipeline locally
make ci
```

#### Using pytest Directly
```bash
# Run all tests
pytest test/

# Run with coverage
pytest test/ --cov=src --cov=data_pipeline --cov-report=html

# Run specific test file
pytest test/test_analytics_core.py

# Run specific test class
pytest test/test_analytics_core.py::TestLoadData

# Run specific test function
pytest test/test_analytics_core.py::TestLoadData::test_load_data_valid_file
```

### Code Quality Tools

#### Automated Code Formatting
```bash
# Format code with black and sort imports
python scripts/dev.py format
# or
make format
```

#### Linting and Type Checking
```bash
# Run all quality checks
python scripts/dev.py quality
# or
make quality

# Individual checks
python scripts/dev.py lint          # Code style
python scripts/dev.py type-check    # Type hints
python scripts/dev.py security      # Security issues
```

#### Pre-commit Hooks
Pre-commit hooks run automatically on every commit:

```bash
# Install hooks (done automatically by setup.py)
pre-commit install

# Run on all files manually
pre-commit run --all-files

# Or use make
make pre-commit-all
```

### Test Coverage

- **Target Coverage**: 85%+
- **Critical Functions**: 100% coverage
- **Coverage Reports**: HTML reports generated in `htmlcov/`

View coverage report:
```bash
python scripts/dev.py test-cov
# Open htmlcov/index.html in browser
```

### CI/CD Pipeline

The project uses GitHub Actions for automated testing:

- **Triggers**: Push to main/develop, Pull Requests
- **Python Versions**: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Checks**:
  - Code formatting and linting
  - Type checking
  - Security scanning
  - Unit and integration tests
  - Coverage reporting
  - Package building (on main branch)

**Pipeline Status**: Check the Actions tab in GitHub

---

## 📁 Project Structure

```
toronto-traffic-collision-analytics-tool/
├── .github/
│   └── workflows/
│       └── ci-cd.yml                 # GitHub Actions CI/CD pipeline
├── scripts/
│   ├── dev.py                       # Development automation script
│   └── setup.py                     # Project setup script
├── src/
│   └── collision_analysis.py        # Collision analysis functions
├── data_pipeline/
│   ├── analytics_core.py            # Core analytics utilities
│   └── __init__.py
├── dashboard/
│   ├── __init__.py                  # Dashboard package
│   ├── dashboard.py                 # Main dashboard entry point
│   ├── components/                  # Modular dashboard components
│   │   ├── __init__.py
│   │   ├── data_loader.py          # Data loading utilities
│   │   ├── metrics.py              # Key metrics display
│   │   └── charts.py               # Chart generation
│   └── pages/                      # Additional dashboard pages
│       └── __init__.py
├── test/
│   ├── test_analytics_core.py       # Tests for analytics_core.py
│   ├── test_collision_analysis.py   # Tests for collision_analysis.py
│   ├── test_dashboard_components.py # Tests for dashboard components
│   ├── conftest.py                  # Shared test fixtures
│   └── TESTING_GUIDE.md             # Testing documentation
├── data/                            # Data files (not in repo)
├── reports/                         # Generated reports
├── docs/                            # Documentation
├── main.py                          # Main application entry point
├── requirements.txt                 # Main dependencies
├── requirements-dev.txt             # Development dependencies
├── pytest.ini                       # Pytest configuration
├── .pre-commit-config.yaml          # Pre-commit hooks
├── Makefile                         # Build automation
├── .gitignore                       # Git ignore patterns
└── README.md                        # This file
```

---

## 🔧 Development Commands

### Using Python Scripts (Recommended)
```bash
# Setup and installation
python scripts/setup.py              # Initial project setup
python scripts/dev.py install        # Install main dependencies
python scripts/dev.py install-dev    # Install dev dependencies

# Testing
python scripts/dev.py test           # Run tests
python scripts/dev.py test-cov       # Run tests with coverage
python scripts/dev.py quality        # Run all quality checks

# Code quality
python scripts/dev.py format         # Format code
python scripts/dev.py lint           # Run linting
python scripts/dev.py type-check     # Type checking
python scripts/dev.py security       # Security checks

# Documentation
python scripts/dev.py docs           # Build docs

# Maintenance
python scripts/dev.py clean          # Clean build artifacts
python scripts/dev.py ci             # Run CI pipeline locally
```

### Using Make (Alternative)
```bash
# Setup
make setup                          # Initial setup

# Development workflow
make dev                            # Format, quality check, test

# Individual commands
make test                           # Run tests
make quality                        # Quality checks
make format                         # Format code
make docs                           # Build docs
make clean                          # Clean artifacts

# Release workflow
make release                        # Full release preparation
make build                          # Build package
make publish                        # Publish to PyPI
```

---

## 📊 Testing Strategy

### Test Organization
- **Unit Tests**: Test individual functions in isolation
- **Integration Tests**: Test function combinations and workflows
- **Edge Cases**: Test boundary conditions and error handling
- **Performance Tests**: Validate performance with large datasets

### Test Categories
- `test_analytics_core.py`: Core data processing functions
- `test_collision_analysis.py`: Collision analysis functions
- Shared fixtures in `conftest.py`

### Quality Gates
- ✅ All tests pass
- ✅ Code coverage ≥ 85%
- ✅ No linting errors
- ✅ Type checking passes
- ✅ Security scans pass
- ✅ Pre-commit hooks pass

### Test Data
- Realistic sample datasets
- Edge case scenarios
- Large datasets for performance testing
- Null/missing value handling

---

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make changes and run tests**
   ```bash
   python scripts/dev.py quality    # Run quality checks
   python scripts/dev.py test       # Run tests
   ```
4. **Commit changes** (pre-commit hooks will run automatically)
   ```bash
   git commit -m "Add your feature"
   ```
5. **Push and create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Message Guidelines
- Use present tense: "Add feature" not "Added feature"
- Start with capital letter
- Keep under 50 characters
- Reference issues: "Fix #123: Add validation"

---

## 📚 Documentation

### Building Documentation
```bash
python scripts/dev.py docs
# Open docs/_build/html/index.html
```

### Testing Guide
See `test/TESTING_GUIDE.md` for detailed testing instructions.

---

## 🔒 Security

- Automated security scanning with Bandit and Safety
- Dependency vulnerability checking
- Pre-commit security hooks
- CI/CD security validation

---

## 📈 Performance

- Optimized data processing with pandas
- Efficient memory usage for large datasets
- Performance tests included in test suite
- Benchmarking capabilities with pytest-benchmark

---

## 🐛 Troubleshooting

### Common Issues

**Tests failing?**
```bash
# Run with verbose output
pytest test/ -v

# Run specific failing test
pytest test/test_file.py::TestClass::test_method -s
```

**Pre-commit hooks failing?**
```bash
# Run manually to see issues
pre-commit run --all-files

# Fix formatting
python scripts/dev.py format
```

**Import errors?**
```bash
# Reinstall dependencies
pip install -r requirements.txt -r requirements-dev.txt
```

**Coverage low?**
```bash
# View coverage report
python scripts/dev.py test-cov
# Open htmlcov/index.html
```

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👥 Team

- **Project Lead**: [Your Name]
- **Development Team**: [Team Members]
- **Agile Coach**: [Coach Name]

---

## 🙏 Acknowledgments

- Toronto Open Data for collision dataset
- Streamlit for the web framework
- pytest and related tools for testing infrastructure
- The Python data science community

**Dashboard**
- Streamlit

**Testing**
- Pytest (Test-Driven Development)

**Collaboration**
- GitHub (version control and pull requests)
- Taiga (Agile sprint planning and backlog management)

**Team Members**
- Bruno Sassi
- Jorge Suarez
- Luis Negrete
- Tiago Ceolato

---

## Project Structure

The repository is organized using a modular structure to support maintainability and reuse.
