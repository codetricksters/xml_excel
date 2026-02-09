"""
Setup script for XML to Excel Converter

This is a setuptools configuration for installation and distribution.

Installation:
    pip install .
    
Development installation:
    pip install -e .
    
With extras:
    pip install .[dev]
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="xml-excel-converter",
    version="1.0.0",
    description="Convert multiple XML files to Excel with automatic schema grouping",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Leonardo Alves",
    license="MIT",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: Web Environment",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    package_data={
        "xml_excel": [
            "templates/*.html",
            "static/*.css",
            "static/*.js",
        ],
    },
    install_requires=[
        "flask>=3.0.0,<4.0.0",
        "werkzeug>=3.0.0,<4.0.0",
        "pandas>=2.0.0,<3.0.0",
        "numpy>=1.24.0,<2.0.0",
        "xmltodict>=0.13.0,<1.0.0",
        "openpyxl>=3.1.0,<4.0.0",
    ],
    extras_require={
        "dev": [
            "pyinstaller>=6.0.0,<7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "pytest>=7.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "xml-excel=xml_excel.__main__:main",
        ],
    },
    project_urls={
        "Homepage": "https://github.com/yourusername/xml-excel-converter",
        "Source": "https://github.com/yourusername/xml-excel-converter",
        "Issues": "https://github.com/yourusername/xml-excel-converter/issues",
    },
)
