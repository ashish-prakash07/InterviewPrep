import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# 1. Load API Key
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

st.title("💼 Simple Interview Prep Coach")
st.write("Upload a resume to get 3 targeted interview questions.")

# 2. File Uploader Component
uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

if uploaded_file is not None:
    if st.button("Generate Questions"):
        
        # 3. Read the text from the uploaded PDF
        with st.spinner("Reading resume..."):
            reader = PdfReader(uploaded_file)
            resume_text = ""
            for page in reader.pages:
                resume_text += page.extract_text() + "\n"

        # 4. Initialize the Gemini LLM
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=GOOGLE_API_KEY
        )

        # 5. Ask Gemini to analyze the text
        with st.spinner("Analyzing with Gemini..."):
            prompt = f"""Based on the following resume text, generate exactly 9 interview questions divided into 3 categories:
1. TECHNICAL QUESTIONS (3 questions testing specific skills, tools, or projects mentioned).
2. BEHAVIORAL QUESTIONS (3 questions using the STAR method format based on their experience).
3. RESUME-SPECIFIC QUESTIONS (3 questions probing deep into their specific achievements, gaps, or transitions).

Format the output beautifully using Markdown headers (###) for the categories and ordered lists for the questions.

Resume Text:
{resume_text}"""
            
            response = llm.invoke(prompt)

        # 6. Display the results on the screen
        st.subheader("Generated Questions:")
        st.write(response.content)