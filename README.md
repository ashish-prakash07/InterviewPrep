# Resume Interview Prep — Setup & Run Instructions

This guide shows how to create and activate a virtual environment on Windows PowerShell, install dependencies from `requirements.txt`, and run the app using Streamlit.

Prerequisites
- Python 3.8+ installed and available on `PATH`.

1) Create a virtual environment

Open PowerShell in the project root and run:

```
python -m venv prep
```

2) Allow script execution for this session

PowerShell blocks running scripts by default. For the current PowerShell process only, run:

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

3) Activate the virtual environment

- PowerShell (recommended):

```
.\.venv\Scripts\Activate.ps1
```

- Command Prompt (cmd.exe):

```
.\.venv\Scripts\activate
```

If this repository already contains a virtual environment folder named `prep`, you can activate that instead:

```
.\prep\Scripts\Activate.ps1
```

4) Install dependencies

With the venv active, install the requirements:

```
pip install -r requirements.txt
```

If Streamlit isn't included in `requirements.txt`, install it explicitly:

```
pip install streamlit
```

5) Run the app

Start Streamlit with:

```
python -m streamlit run .\app.py
```

The app will start a development server, typically available at http://localhost:8501. Stop it with `Ctrl+C` in the terminal.

6) Deactivate the virtual environment

```
deactivate
```

What each step does
- `python -m venv .venv`: creates an isolated Python environment so project packages don't interfere with global packages.
- `Set-ExecutionPolicy ... Bypass`: allows running the activation script in this PowerShell session only (safe because it is temporary).
- Activating the venv: updates `PATH` and environment variables so `python` and `pip` map to the venv's interpreter.
- `pip install -r requirements.txt`: installs the packages the project depends on.
- `python -m streamlit run .\app.py`: starts Streamlit, which serves `app.py` as a web app.

Troubleshooting
- If `python` points to the wrong version, use the full path to the desired Python executable.
- If activation fails due to policy, re-run the `Set-ExecutionPolicy` command before activating.
- To capture the current environment packages into `requirements.txt`:

```
pip freeze > requirements.txt
```

Questions or changes
- Want this written for macOS/Linux shells as well? Reply and I'll add the equivalent commands.

Detailed `app.py` explanation (very detailed, step-by-step)
-------------------------------------------------------

This section describes every part of the Streamlit application implemented in `app.py` and explains exactly what the app is doing at runtime, why each piece exists, and where you can change behavior.

- File reference: the code file is located at [app.py](app.py#L1-L100).

1) Top-level imports and environment

```
import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
```

- `os`: used to read environment variables (for the API key). 
- `streamlit as st`: the web UI framework — all UI components (title, buttons, file uploader, spinners, output) come from `streamlit`.
- `PdfReader` from `pypdf`: used to parse the uploaded PDF and extract textual content from its pages.
- `load_dotenv` from `python-dotenv`: loads `.env` file values into `os.environ` for local development convenience.
- `ChatGoogleGenerativeAI`: a wrapper client that integrates with Google's Gemini models (from `langchain_google_genai`). It handles sending prompts and receiving responses.

2) Loading the API key

```
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
```

- `load_dotenv()` reads environment variables from a `.env` file in the project root (if present). This is optional but convenient for local testing.
- `GOOGLE_API_KEY` is read from the environment; it must be set for `ChatGoogleGenerativeAI` to successfully call Gemini. If `GOOGLE_API_KEY` is `None`, the LLM call will fail at runtime.

How to set the key:
- Add a `.env` file with `GOOGLE_API_KEY=your_api_key_here`, or set the variable in your OS environment.

3) Streamlit UI: title and description

```
st.title("💼 Simple Interview Prep Coach")
st.write("Upload a resume to get 3 targeted interview questions.")
```

- Displays the app title and a short instruction line.

4) File uploader widget and control flow

```
uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

if uploaded_file is not None:
	if st.button("Generate Questions"):
		...
```

- `st.file_uploader(...)` renders a file input restricted to PDF files. When a user selects a file, `uploaded_file` becomes a file-like object (an in-memory buffer) that Streamlit provides.
- The nested `if st.button(...)` ensures that the heavy work (reading, API calls) only runs after the user explicitly clicks the button. This prevents accidental runs while uploading.

5) PDF reading and text extraction

```
with st.spinner("Reading resume..."):
	reader = PdfReader(uploaded_file)
	resume_text = ""
	for page in reader.pages:
		resume_text += page.extract_text() + "\n"
```

- `st.spinner(...)`: shows a small loading indicator during the PDF-reading operation.
- `PdfReader(uploaded_file)`: constructs a PDF reader from the uploaded bytes. `reader.pages` is an iterable of page objects.
- `page.extract_text()` extracts the visible text from each PDF page; the app concatenates page text into `resume_text` separated by newlines.

Notes and edge cases:
- Some PDFs (scanned images) do not contain extractable text; `extract_text()` will return `None` or empty strings for such pages. If you expect image PDFs, you would need OCR (e.g., Tesseract via `pytesseract`).
- Very large resumes will produce a long `resume_text`; sending very large prompts to an LLM can be slow or expensive.

6) Initializing the Gemini LLM client

```
llm = ChatGoogleGenerativeAI(
	model="gemini-2.5-flash",
	google_api_key=GOOGLE_API_KEY
)
```

- This creates an instance of `ChatGoogleGenerativeAI` configured to use the `gemini-2.5-flash` model and the API key loaded earlier.
- If `GOOGLE_API_KEY` is missing, this step may still construct the object but the actual network call will fail when invoked.

Change points:
- To use a different Gemini model, change the `model` argument.
- If you prefer a different client or provider, replace this block with your provider's client.

7) Prompt construction and LLM call

```
prompt = f"""Based on the following resume text, generate exactly 9 interview questions divided into 3 categories:
1. TECHNICAL QUESTIONS (3 questions testing specific skills, tools, or projects mentioned).
2. BEHAVIORAL QUESTIONS (3 questions using the STAR method format based on their experience).
3. RESUME-SPECIFIC QUESTIONS (3 questions probing deep into their specific achievements, gaps, or transitions).

Format the output beautifully using Markdown headers (###) for the categories and ordered lists for the questions.

Resume Text:
{resume_text}"""

response = llm.invoke(prompt)
```

- The code builds a multi-line prompt that:
  - Instructs the LLM to generate exactly 9 questions and how to categorize them.
  - Requests Markdown headers and ordered lists for clean formatting.
  - Embeds the full `resume_text` content inline.
- `llm.invoke(prompt)` sends the prompt to Gemini and returns a `response` object; `response.content` contains the generated text.

Best practices / improvements:
- For very long resumes consider truncating the `resume_text`, splitting into chunks, or retrieving only the most relevant chunks (via embeddings + vector search) to keep prompt size reasonable.
- You may want to add a short system instruction describing persona, tone, or expected difficulty of the questions.

8) Displaying the results

```
st.subheader("Generated Questions:")
st.write(response.content)
```

- Shows a subheader and writes the LLM's `response.content` to the Streamlit page.
- Because the prompt requested Markdown, `st.write` will render the Markdown output (Streamlit will usually render it as text/html). If desired, you can use `st.markdown(response.content, unsafe_allow_html=False)` to render Markdown explicitly.

9) Errors and handling

- The current app does not include explicit error handling; any exception during PDF reading, LLM initialization, or network calls will surface as a Traceback in the Streamlit app or the terminal that started it.

Suggested additions:
- Wrap the LLM call in a `try/except` to show a friendly `st.error(...)` message on failure.
- Validate that `resume_text` is non-empty and show a helpful message if extraction failed.

10) Security and privacy

- The app sends resume text to a third-party LLM provider (Google Gemini) when `Generate Questions` is clicked. If the resume contains personal or sensitive data, that data will be transmitted to the provider.
- If privacy is a concern, run models locally (local embeddings and LLMs) or remove PII from the text before sending.

11) Where to extend the app (recommended next steps)
- Add embeddings + a vector store (FAISS/Chroma/Pinecone) to do retrieval-augmented generation: retrieve the most relevant resume passages and include only those in the prompt.
- Add OCR fallback for scanned PDF resumes using `pytesseract`.
- Add logging and metrics (response latency, token counts) to monitor usage and cost.
- Add a small results page showing which parts of the resume contributed to each generated question (explainability).

12) How to run (short recap)

From the project root, with `README` steps followed (venv created and activated), run:

```
python -m streamlit run .\app.py
```

This launches the Streamlit app and opens a page (usually at http://localhost:8501) where you can upload a PDF and generate questions.

If you want, I can now: (A) implement local embeddings + retrieval into `app.py`, or (B) add error handling and clearer messages, or (C) keep the README content as-is and add macOS/Linux setup snippets. Tell me which and I'll update the repository accordingly.
