"""
Setup script for py-thesaurus package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="py-thesaurus",
    version="2.0.0",
    author="Thesaurus Developer",
    author_email="developer@example.com",
    description="A comprehensive thesaurus library with persistence, fuzzy matching, and advanced features",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/py-thesaurus",
    py_modules=["thesaurus", "cli"],
    python_requires=">=3.7",
    install_requires=[
        # No external dependencies for core functionality
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "mypy>=0.990",
            "flake8>=5.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "thesaurus=cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Education",
        "Topic :: Text Processing :: Linguistic",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    keywords="thesaurus synonyms antonyms nlp linguistics words vocabulary",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/py-thesaurus/issues",
        "Source": "https://github.com/yourusername/py-thesaurus",
        "Documentation": "https://github.com/yourusername/py-thesaurus/blob/main/README.md",
    },
)
