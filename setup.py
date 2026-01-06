"""
Setup script for CookieFlow-IPRotator.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip() for line in requirements_file.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="cookieflow-iprotator",
    version="1.0.0",
    description="Advanced undetectable automation for bypassing Google/YouTube anti-bot systems",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="CookieFlow Team",
    author_email="",
    url="https://github.com/yourusername/cookieflow-iprotator",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.11",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    entry_points={
        "console_scripts": [
            "cookieflow=orchestration.workflow_manager:main",
        ],
    },
)

