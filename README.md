# AWS S3 Pricing RAG Application

This project implements a Retrieval-Augmented Generation (RAG) system for AWS S3 pricing information. It helps users query and understand AWS S3 pricing details through an intelligent question-answering system that combines vector search with natural language processing.

🔗 **Live Demo**: [AWS S3 Pricing Assistant](https://aws-s3-pricing-rag.streamlit.app)

Try out the hosted version of this application to instantly query AWS S3 pricing information without any setup!

## Features

- Vector-based search for AWS S3 pricing information
- Natural language query processing
- Data persistence using Chroma vector store
- Support for multiple data sources (JSON, Markdown, Text, PDF)

## Prerequisites

Before running this project, ensure you have:

- Python 3.8 or higher
- uv (Modern Python package installer)
- Git

## Installation

1. Clone the repository:
```bash
git clone https://github.com/K4R-R/AWS-S3-Pricing-RAG-Application.git
cd AWS-S3-Pricing-RAG-Application
```

2. Install the required dependencies using uv:
```bash
uv sync
```

## Project Structure

```
├── app.py                 # Main application entry point
├── data/                  # Data directory
│   ├── json/              # JSON format pricing data
│   ├── markdown/          # Markdown documentation
│   ├── pdfs/              # PDF documents
│   ├── text_files/        # Text format data
│   └── vector_store/      # Chroma vector store data
├── notebook/              # Jupyter notebooks for development and testing
└── src/                   # Source code
    ├── data_loader.py     # Data loading utilities
    ├── embedding.py       # Text embedding functions
    ├── search.py          # Search functionality
    └── vector_store.py    # Vector store operations
```

## Usage

1. First-time setup: Initialize the vector store with embeddings (only needed once). This will process the AWS S3 pricing documents and create embeddings in your vector store.

2. Regular usage: Start the application:
```bash
streamlit run app.py
```

3. The application will load the existing embeddings from the vector store.

4. You can now query AWS S3 pricing information using natural language questions. The system will retrieve relevant information using the pre-computed embeddings.

## Development

To experiment with the code or test new features:

1. Navigate to the `notebook` directory to access Jupyter notebooks:
   - `document.ipynb`: Main development notebook
   - `pdf_loader.ipynb`: PDF processing experiments

2. Run the notebooks to explore the functionality or make modifications.
