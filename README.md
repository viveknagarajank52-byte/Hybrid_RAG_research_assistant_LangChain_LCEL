# NovaTech Analyst Hub

## Problem

Business research often requires combining current public information with
internal company policies and reference documents. Reviewing these sources
separately makes it harder to find agreements, gaps, and contradictions.

## Solution

NovaTech Analyst Hub is a Flask web application that uses LangChain to search
the web and retrieve relevant company documents in parallel. A Gemini model
then synthesizes both sources into a business analysis with citations and
practical recommendations.

## System Overview

- Search the web with Tavily for current external information.
- Retrieve relevant internal documents from a Pinecone vector index.
- Cross-reference internal and external evidence in a Gemini-generated answer.
- View the web results and retrieved document context alongside the answer.

## Prerequisites

- **Python 3.12** is recommended. The project is intended for this version; newer Python releases may cause dependency or compatibility errors.
- Access to the project's Git repository and Git installed to clone it.
- API keys for Google Gemini, Tavily, and Pinecone (see
  [Get Your API Keys](#get-your-api-keys) below).
- A Pinecone account. This project stores its
  sample company policy and FAQ document vectors in the `rag-demo1` index,
  which is the default index configured in `rag_pipeline.py`.
- The Pinecone index must use vectors compatible with the configured embedding
  model. The default model is `all-MiniLM-L6-v2`.
- **Demo data and customization:** The application is named "NovaTech Analyst
  Hub" for this sample project. The related company documents and vectors in
  `rag-demo1` are dummy data used only for development and demonstration; they
  are not real company records. Before using the project for your business,
  change the application name in `templates/index.html` and populate your own
  Pinecone index with the company documents relevant to your use case. This app
  retrieves from an existing index; document ingestion/upload must be handled
  separately. Set `PINECONE_INDEX_NAME` in `.env` to your index. Alternatively,
  change the default index in `rag_pipeline.py`.

### Get Your API Keys

1. **Google Gemini API Key**
   - Visit [Google AI Studio API keys](https://aistudio.google.com/app/apikey).
   - Sign in and create an API key.
   - Copy it securely and set it as `GEMINI_API_KEY` in your `.env` file.

2. **Tavily API Key**
   - Visit [Tavily](https://app.tavily.com/) and create or sign in to your account.
   - Create an API key from your Tavily dashboard.
   - Copy it securely and set it as `TAVILY_API_KEY` in your `.env` file.

3. **Pinecone API Key**
   - Visit [Pinecone](https://app.pinecone.io/) and create or sign in to your account.
   - Create an API key in your Pinecone project.
   - Copy it securely and set it as `PINECONE_API_KEY` in your `.env` file.

## Setup

### 1. Clone the repository

Replace the placeholders with the repository URL and folder name after they are available:

```shell
git clone https://github.com/viveknagarajank52-byte/LinkedIn-Content-Manager---CrewAI.git
cd <YOUR-REPOSITORY>
```

Run the `cd` command from the directory where you want the project folder created.

### 1. Open a terminal in the project directory

Use the directory containing `requirements.txt` and `app.py`.

### 2. Create and activate a virtual environment

Create the environment with Python 3.12:

```powershell
py -3.12 -m venv .venv
```

Verify that the virtual environment uses Python 3.12:

```powershell
.\.venv\Scripts\python.exe --version
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or activate it in Windows Command Prompt:

```bat
.venv\Scripts\activate.bat
```

On macOS or Linux, create and activate the environment with Python 3.12:

```shell
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

With the virtual environment activated, install the packages:

```shell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file to `.env`:

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bat
:: Windows Command Prompt
copy .env.example .env
```

```shell
# macOS or Linux
cp .env.example .env
```

Edit `.env` and set `GEMINI_API_KEY`, `PINECONE_API_KEY`, and
`TAVILY_API_KEY`. `PINECONE_INDEX_NAME`. For your own test data, set
`PINECONE_INDEX_NAME` to the name of your populated index. Ensure its vectors
are compatible with the configured embedding model. 

## Run the application

From the project directory, with the virtual environment activated, run:

```shell
python main.py
```

Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in a browser. Enter a
business question and select **Analyze**. The first request initializes the
embedding model and connects to the configured services; the model may need to
download the first time it is used.

The application also exposes `POST /analyze`, which accepts JSON in this form:

```json
{
  "query": "What does company policy say about accidental damage?"
}
```

## Project structure

- `main.py` — application launcher
- `app.py` — Flask application and HTTP routes
- `rag_pipeline.py` — LangChain web search, document retrieval, and analysis
- `templates/index.html` — web interface
- `.env.example` — environment variable template
- `requirements.txt` — Python dependencies

## Sample output

A saved browser snapshot is available at
[Sample_Output/SampleOutput.pdf](Sample_Output/SampleOutput.pdf).


## Limitations & Future Improvements

- **External service access:** Analysis requires valid Gemini, Tavily, and
  Pinecone credentials, network access, and an available Pinecone index.
- **Index contents:** Results depend on the documents already stored in the
  configured index and on the embedding model used to create their vectors.
- **Model output:** Generated analysis can be incomplete or incorrect. Verify
  important conclusions against the cited source material.
- **Local development server:** Flask's built-in server is intended for local
  development, not production deployment.
- **Production improvements:** Add authentication, rate limiting, robust
  request timeouts, and a production WSGI server before exposing the app to
  other users.
