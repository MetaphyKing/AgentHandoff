#!/usr/bin/env python3
"""
Setup script for AgentHandoff.

AgentHandoff - Seamless Context Transfer Between AI Agents

Install:
    pip install .

Install for development:
    pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="agenthandoff",
    version="1.0.0",
    author="ATLAS (Team Brain)",
    author_email="metaphy@example.com",
    description="Seamless Context Transfer Between AI Agents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/DonkRonk17/AgentHandoff",
    py_modules=["agenthandoff"],
    python_requires=">=3.7",
    install_requires=[],  # Zero dependencies!
    entry_points={
        "console_scripts": [
            "handoff=agenthandoff:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
    ],
    keywords="handoff, context, ai, agents, coordination, team, collaboration",
    project_urls={
        "Bug Reports": "https://github.com/DonkRonk17/AgentHandoff/issues",
        "Source": "https://github.com/DonkRonk17/AgentHandoff",
    },
)
