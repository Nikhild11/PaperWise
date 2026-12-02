# Paperwise | PDF Assistant — Chat with Your PDF

Paperwise is a Streamlit RAG app for asking questions about PDF documents. 
It extracts PDF text, splits it into chunks, creates embeddings with Gemini Embedding 2, and stores them in a local FAISS index. 
For each question, it retrieves relevant chunks and uses Gemini 3.1 Flash Lite to generate an answer based on the document.

## Features

- Upload and process a PDF on demand
- Search document text using embeddings and FAISS
- Ask questions in a chat interface
- Save the FAISS index locally and reload it when the app starts
- Show the name of the indexed PDF

## Tech Stack

- Python
- Streamlit
- PyPDF2
- LangChain
- Google Gemini API
- FAISS

## Project Structure

- `app.py` — PDF processing, embeddings, FAISS storage, and Gemini answers
- `ui.py` — Streamlit layout, PDF upload, and chat interface
- `requirements.txt` — Python dependencies
- `FAISS_index/` — Locally saved FAISS index and PDF metadata, created by the app

## Run Locally

1. Clone the repository and enter the project directory:

   ```bash
   git clone <repository-url>
   cd <repository-name>

2. Create and activate a virtual environment:
   python -m venv .venv
   Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   macOS or Linux:
   source .venv/bin/activate
   
4. Install dependencies:
   pip install -r requirements.txt
   
6. Create a .env file in the project directory:
   GOOGLE_API_KEY=your_google_api_key
   Get an API key from Google AI Studio.
   
8. Start the app:
   streamlit run app.py
   
Use the App 🈸
<img width="1600" height="848" alt="paperwise1" src="https://github.com/user-attachments/assets/cfcc7246-72b6-45aa-a408-df1f190784f0" />
<img width="1600" height="851" alt="paperwise2" src="https://github.com/user-attachments/assets/52749fba-f58f-48bd-93be-628ad90eb99c" />
<img width="1596" height="811" alt="paperwise3" src="https://github.com/user-attachments/assets/9f0579dd-c062-481b-a647-c8861f282f0a" />

1. Upload a PDF in the sidebar.
2. Select Process PDF and wait for indexing to finish.
3. Ask questions in the chat area.
The app saves the FAISS index and PDF metadata in FAISS_index/. On the next local app start, it attempts to reload that saved index. Keep this folder to retain the index. If you change the embedding model, process the PDF again to rebuild the index.
Deployment and Data Notes
- Set GOOGLE_API_KEY using your hosting provider’s secrets settings. Never commit .env or API keys to Git.
- Gemini API quotas are tied to the Google project. Users of a public app will share its available quota.
- Google’s Gemini API free tier may use submitted content to improve its products. Avoid uploading sensitive or confidential PDFs when using the free tier.
- The app extracts selectable text. Scanned or image-only PDFs require OCR, and images or diagrams are not embedded by the current text-only ingestion pipeline.
- FAISS_index/ is local storage. Some hosting platforms may clear local files when an app restarts; use persistent storage if the index must survive hosted restarts.

License

Add a license before redistributing this project.
