import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    try:
        import streamlit as st
        my_api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        pass

if not my_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables or Streamlit secrets.")

client = Groq(api_key=my_api_key)



