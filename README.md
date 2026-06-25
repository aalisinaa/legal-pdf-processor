# Legal PDF Processor

Turn any PDF (any size) into one comprehensive, searchable markdown knowledge base
using Google Gemini — with a verification report proving every page was included.

## Try it in your browser (no install)

Live app: **https://aalisinaa.github.io/legal-pdf-processor/**

1. Get a free Gemini API key at https://aistudio.google.com/apikey
2. Open the link, paste your key, upload a PDF, click **Process document**.
3. Read the verification report, then download the combined markdown.

Your API key and your PDF stay in your browser and are sent directly to Google —
they never touch any third-party server.

## What it does

- Splits the PDF into chunks of 20 pages (configurable).
- Sends each chunk to Gemini with a detailed 30-section legal/financial extraction prompt.
- Combines every chunk into one markdown file.
- Produces a coverage table listing each chunk (pages, status, word count, included)
  so you can confirm nothing was skipped.

## Other ways to run it

This repo also includes two Python versions for power users:

- `legal_pdf_processor.py` — command-line tool.
  ```
  pip install pypdf google-genai
  python legal_pdf_processor.py contract.pdf --api-key YOUR_KEY
  ```
- `app.py` — a Streamlit web app you can host on a Python server.
  ```
  pip install -r requirements.txt
  streamlit run app.py
  ```

The browser app (`index.html`) needs no install and is what GitHub Pages serves.
