import pytest
import os
import sys

# Add parent directory to path to import streamlit_app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_app_file_exists():
    """Test that the main app file exists"""
    assert os.path.exists('streamlit_app/streamlit_app.py')


def test_requirements_exist():
    """Test that requirements.txt exists"""
    assert os.path.exists('streamlit_app/requirements.txt')


def test_requirements_content():
    """Test that requirements.txt contains necessary packages"""
    with open('streamlit_app/requirements.txt', 'r') as f:
        requirements = f.read()
    assert 'streamlit' in requirements
    assert 'snowflake-snowpark-python' in requirements


def test_app_imports():
    """Test that required modules can be imported"""
    try:
        import streamlit
        import datetime
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import required module: {e}")


def test_python_syntax():
    """Test that the app file has valid Python syntax"""
    import py_compile
    try:
        py_compile.compile('streamlit_app/streamlit_app.py', doraise=True)
    except py_compile.PyCompileError as e:
        pytest.fail(f"Syntax error in streamlit_app.py: {e}")
