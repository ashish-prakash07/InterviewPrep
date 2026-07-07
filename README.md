# Resume Interview Prep Coach

This repository contains a simple Streamlit application that helps users prepare for interviews by uploading a PDF resume and generating targeted interview questions using Google Gemini.

## What this app does

The app in `app.py` allows you to:

- upload a PDF file
- extract the text from every page
- send the resume content to a Gemini model with a custom prompt
- generate exactly 9 interview questions divided into 3 categories
- display the generated questions in the Streamlit UI

## Key files

- `app.py` - main Streamlit app
- `requirements.txt` - Python dependencies
- `.env` (not included) - environment file containing `GOOGLE_API_KEY`

## How the app works end-to-end

1. The app loads `GOOGLE_API_KEY` from `.env` using `python-dotenv`.
2. The Streamlit UI displays a title and a file uploader for PDF resumes.
3. When a user uploads a PDF and clicks the button:
   - the PDF text is extracted with `pypdf`
   - the extracted text is combined into a single resume text block
   - the app builds a prompt asking Gemini to create 9 interview questions
   - the prompt is sent to `ChatGoogleGenerativeAI`
   - the generated questions are shown on the page

## Dependencies

The app requires the following Python packages:

- streamlit
- langchain-google-genai
- google-generativeai
- pypdf
- python-dotenv

These are already listed in `requirements.txt`.

## Setup and run instructions

### 1) Create a virtual environment

From the repository root:

```powershell
python -m venv prep
```

This creates a virtual environment folder named `prep`.

### 2) Allow script execution for this session

PowerShell blocks running scripts by default. For the current PowerShell process only, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 3) Activate the virtual environment

- PowerShell (recommended):

```powershell
.\prep\Scripts\Activate.ps1
```

- Command Prompt (cmd.exe):

```cmd
.\prep\Scripts\activate
```

### 4) Install dependencies

With the virtual environment active, install the requirements:

```powershell
pip install -r requirements.txt
```

### 5) Create the `.env` file

Create a `.env` file in the repository root and add your Google API key:

```text
GOOGLE_API_KEY=your_google_api_key_here
```

### 6) Run the app

Start the Streamlit app with:

```powershell
python -m streamlit run .\app.py
```

Then open the local URL shown in the terminal.

## Notes

- The app will stop with an error if `GOOGLE_API_KEY` is missing.
- This version uses a direct prompt-based workflow to generate questions from the resume text.
- It is suitable for showcasing AI + Python + Streamlit + LLM integration in campus placements.

## Example usage

1. Upload a PDF resume.
2. Click the `Generate Questions` button.
3. Read the generated technical, behavioral, and resume-specific questions.

## Troubleshooting

- If the app fails to run, confirm the virtual environment is activated.
- Make sure `requirements.txt` is installed successfully.
- Verify `.env` contains a valid `GOOGLE_API_KEY`.
- If the PDF upload returns no text, the PDF may use scanned images or unsupported encoding.
