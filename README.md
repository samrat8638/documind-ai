# DocuMind AI -- AI Document Scanner

DocuMind AI is an AI-powered document assistant that lets users upload
documents, ask questions about their content, and analyze Excel data
using MCP (Model Context Protocol) tools.

## Key Features

-   **Multi-format document support:** PDF, Excel (`.xlsx`), CSV, Word
    (`.docx`), and TXT.
-   **Document Q&A with RAG:** Extracts and cleans document content,
    splits it into chunks, creates embeddings, stores them in ChromaDB,
    and retrieves relevant passages to answer questions.
-   **Source-aware answers:** Displays retrieved source passages and
    their page or sheet information when available.
-   **Excel analysis with MCP:** Uses Gemini tool calling with MCP tools
    to read Excel data, inspect columns, calculate sums and averages,
    and filter rows.
-   **Streamlit interface:** Provides document upload, question
    answering, document management, dashboard, and Excel tools.

## Technology Stack

  Area                  Technologies
  --------------------- ----------------------------------------
  Frontend              Streamlit
  LLM                   Google Gemini API (`google-genai`)
  RAG / embeddings      Sentence Transformers
  Vector database       ChromaDB
  Document processing   PyMuPDF, pandas, openpyxl, python-docx
  Tool integration      MCP (Model Context Protocol)
  Language              Python

## Project Structure

``` text
ai-document-scanner/
├── agent/
├── data/
├── database/
├── document_processing/
│   ├── cleaning.py
│   ├── csv_processor.py
│   ├── document_loader.py
│   ├── docx_processor.py
│   ├── excel_processor.py
│   ├── pdf_processor.py
│   └── txt_processor.py
├── frontend/
│   ├── appV1.py
│   └── appV2.py
├── mcp_server/
│   ├── client.py
│   ├── gemini_mcp_client.py
│   └── server.py
├── rag/
│   ├── chucking.py
│   ├── embeddings.py
│   ├── generation.py
│   ├── pipeline.py
│   └── vector_store.py
├── tests/
├── config.py
├── requirements.txt
└── .gitignore
```

## How It Works

### 1. Document ingestion and indexing

1.  The user uploads a supported document.
2.  The relevant document processor extracts its content.
3.  The content is cleaned and divided into smaller chunks.
4.  Sentence Transformer embeddings are generated for the chunks.
5.  The chunks, embeddings, and metadata are stored in ChromaDB.

### 2. Ask questions using RAG

1.  The user enters a question.
2.  The question is converted into an embedding.
3.  ChromaDB retrieves the most relevant document chunks.
4.  The retrieved context is sent to Gemini.
5.  Gemini generates an answer grounded in the retrieved context.
6.  The app displays the answer and available source information.

### 3. Excel analysis using MCP

1.  The user selects or refers to an Excel file and asks a data
    question.
2.  Gemini decides which available tool is relevant.
3.  The MCP client communicates with the MCP server.
4.  The server executes the selected Excel operation.
5.  The tool result is returned to Gemini to formulate the response.

Available MCP operations include: - Read Excel data - Get column names -
Calculate the sum of a column - Calculate the average of a column -
Filter rows using supported comparison operators (`>`, `<`, `==`)

## Installation and Local Setup

### Prerequisites

-   Python 3.12
-   A Google Gemini API key

### 1. Clone the repository

``` bash
git clone https://github.com/samrat8638/documind-ai.git
cd documind-ai
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

``` env
GEMINI_API_KEY=your_gemini_api_key_here
```

Do not commit or share your `.env` file or API key.

### 5. Run the application

From the project root, run:

``` bash
streamlit run frontend/appV2.py
```

Streamlit will display a local URL in the terminal. Open that URL in
your browser.

## Deployment

The application is configured for deployment on Streamlit Community
Cloud.

-   **Repository:** https://github.com/samrat8638/documind-ai
-   **Branch:** `main`
-   **Main file:** `frontend/appV2.py`
-   **Secret required:** `GEMINI_API_KEY`

In Streamlit Community Cloud, add the API key under the app's **Settings
→ Secrets**. Use:

``` toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

## Important Notes

-   The Gemini API key must be configured locally through `.env` or in
    Streamlit Cloud Secrets.
-   The local ChromaDB directory is excluded from Git. Documents may
    need to be uploaded and indexed again in a fresh deployment
    environment. Do not assume local vector-store data is permanently
    retained by Streamlit Cloud.
-   The PDF extraction workflow should be treated as text-based PDF
    extraction; scanned PDFs may require OCR support.
-   Keep private documents and API credentials out of the public
    repository.

## Author

**Samrat Dey**

GitHub: https://github.com/samrat8638
