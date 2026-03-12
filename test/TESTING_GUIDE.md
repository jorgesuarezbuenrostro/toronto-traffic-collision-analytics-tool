# Testing Architecture & Best Practices Guide

## Overview
This document outlines the testing structure for the Toronto Traffic Collision Analytics Tool.

## Test Directory Structure

```
test/
├── test_analytics_core.py      # Tests for data_pipeline/analytics_core.py
├── test_collision_analysis.py  # Tests for src/collision_analysis.py
├── conftest.py                 # (Optional) Shared fixtures and configuration
└── fixtures/                   # (Optional) Test data files
```

## Test Organization

### 1. **Test Fixtures**
Fixtures are reusable test data that reduce duplication:

```python
@pytest.fixture
def sample_data():
    """Fixture description."""
    return test_data
```

**Benefits:**
- Reusable test data across multiple tests
- Easy maintenance of test data
- Clear test dependencies

### 2. **Test Classes**
Tests are organized by function using classes:

```python
class TestFunctionName:
    """Test cases for function_name() function."""
    
    def test_scenario_one(self):
        """Test specific scenario."""
        pass
    
    def test_scenario_two(self):
        """Test another scenario."""
        pass
```

**Benefits:**
- Logical grouping of related tests
- Better test discovery and reporting
- Easier to navigate large test files

### 3. **Test Categories**

#### Unit Tests
Test individual functions in isolation:
```python
def test_function_basic_behavior(self, sample_data):
    """Test core functionality."""
    result = function(sample_data)
    assert result is not None
```

#### Integration Tests
Test multiple functions working together:
```python
def test_full_pipeline(self, raw_data):
    """Test load → clean → filter → aggregate pipeline."""
    df = clean_data(raw_data)
    filtered = apply_filters(df, filters)
    result = aggregate_metrics(filtered, group_cols=['col'])
    assert len(result) > 0
```

#### Edge Case Tests
Test boundary conditions and error handling:
```python
def test_empty_dataframe(self):
    """Test function with empty DataFrame."""
    result = function(pd.DataFrame())
    assert isinstance(result, pd.DataFrame)
```

### 4. **Naming Conventions**

- **Test files:** `test_<module>.py` (e.g., `test_analytics_core.py`)
- **Test classes:** `Test<FunctionName>` (e.g., `TestLoadData`)
- **Test methods:** `test_<scenario>` (e.g., `test_load_data_valid_file`)

Example: `test_analytics_core.py::TestLoadData::test_load_data_valid_file`

## Running Tests

### Run all tests:
```bash
pytest test/
```

### Run specific test file:
```bash
pytest test/test_analytics_core.py
```

### Run specific test class:
```bash
pytest test/test_analytics_core.py::TestLoadData
```

### Run specific test function:
```bash
pytest test/test_analytics_core.py::TestLoadData::test_load_data_valid_file
```

### Run with verbose output:
```bash
pytest test/ -v
```

### Run with coverage report:
```bash
pip install pytest-cov
pytest test/ --cov=src --cov=data_pipeline --cov-report=html
```

## Test Guidelines

### 1. **Arrange-Act-Assert Pattern**
```python
def test_function(self):
    # Arrange: Set up test data
    input_data = create_test_data()
    
    # Act: Execute function
    result = function(input_data)
    
    # Assert: Verify results
    assert result == expected_output
```

### 2. **One Assertion Per Test (Preferred)**
Each test should focus on one specific behavior:
```python
def test_pedestrian_filter(self):
    result = apply_filters(data, {'PEDESTRIAN': True})
    assert all(result['PEDESTRIAN'] == True)
```

### 3. **Descriptive Test Names**
Test names should clearly describe what is being tested:
```python
# Good
def test_aggregate_metrics_single_group(self):
    pass

# Bad
def test_agg(self):
    pass
```

### 4. **Use Fixtures for Reusable Data**
```python
@pytest.fixture
def sample_data():
    return pd.DataFrame({...})

def test_function_one(self, sample_data):
    # Uses sample_data
    pass

def test_function_two(self, sample_data):
    # Reuses same sample_data
    pass
```

### 5. **Test Edge Cases**
Always include tests for:
- Empty data
- Single row/column
- Null/missing values
- Invalid inputs
- Boundary conditions

### 6. **Use Assertions Effectively**
```python
# For DataFrames
pd.testing.assert_frame_equal(result, expected)
pd.testing.assert_series_equal(result, expected)

# For comparisons
assert len(result) == expected_length
assert all(result['col'] == value)
assert isinstance(result, pd.DataFrame)

# For exceptions
with pytest.raises(ValueError):
    function_that_raises()
```

## Fixture Best Practices

### Scope Types:
```python
@pytest.fixture(scope="function")  # Default: created for each test
def temp_data():
    pass

@pytest.fixture(scope="module")    # Created once per module
def shared_data():
    pass

@pytest.fixture(scope="session")   # Created once per session
def config():
    pass
```

### Fixture Cleanup:
```python
@pytest.fixture
def resource():
    resource = create_resource()
    yield resource  # Test runs here
    cleanup(resource)  # Cleanup after test
```

## Common Testing Patterns

### 1. **Testing DataFrame Operations**
```python
def test_filtering(self, sample_data):
    result = apply_filters(sample_data, {'col': 'value'})
    expected = sample_data[sample_data['col'] == 'value']
    pd.testing.assert_frame_equal(result, expected)
```

### 2. **Testing with Temporary Files**
```python
def test_load_csv(self, tmp_path):
    csv_file = tmp_path / "test.csv"
    test_data.to_csv(csv_file, index=False)
    result = load_data(str(csv_file))
    assert len(result) == len(test_data)
```

### 3. **Testing Exception Handling**
```python
def test_invalid_input(self):
    with pytest.raises(ValueError, match="Invalid"):
        function("invalid input")
```

### 4. **Testing with Multiple Inputs (Parametrization)**
```python
@pytest.mark.parametrize("input,expected", [
    ([1, 2, 3], 6),
    ([0], 0),
    ([-1, 1], 0),
])
def test_sum_values(self, input, expected):
    assert sum_values(input) == expected
```

## Test Coverage Goals

- **Minimum coverage:** 70%
- **Target coverage:** 85%+
- **Critical functions:** 100% coverage

View coverage report:
```bash
pytest test/ --cov=src --cov=data_pipeline --cov-report=html
# Open htmlcov/index.html in browser
```

## Continuous Integration

Tests should be run:
- Before committing code
- In CI/CD pipeline on every push
- Before merging pull requests

## Future Test Infrastructure

Consider adding:
- `pytest-cov` for coverage reports
- `pytest-timeout` for test timeouts
- `pytest-xdist` for parallel test execution
- `pytest-mock` for advanced mocking
- `faker` for realistic test data generation

Install with:
```bash
pip install pytest-cov pytest-timeout pytest-xdist pytest-mock faker
```

## Troubleshooting

### Tests not being discovered:
- Ensure files are named `test_*.py`
- Ensure test classes start with `Test`
- Ensure test methods start with `test_`

### Import errors:
- Add `__init__.py` to test directories if needed
- Ensure Python path includes project root

### Fixture errors:
- Check fixture scope and dependencies
- Verify fixture names in test parameters

## References
- [Pytest Documentation](https://docs.pytest.org/)
- [Pandas Testing](https://pandas.pydata.org/docs/reference/testing.html)
- [Arrange-Act-Assert Pattern](https://www.freecodecamp.org/news/unit-testing-best-practices-v3-2-4b4b4e8a4#theimportanceofteststructure)
