
import streamlit as st
from google import genai

st.title("AgriSmart Gemini Test")

try:
    api_key = st.secrets["GEMINI_API_KEY"]

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="ಕರ್ನಾಟಕದಲ್ಲಿ ಕಡಿಮೆ ಮಳೆಯ ಪ್ರದೇಶಕ್ಕೆ ಸೂಕ್ತವಾದ ಬೆಳೆಗಳು ಯಾವುವು? ಸರಳ ಕನ್ನಡದಲ್ಲಿ ಉತ್ತರಿಸಿ."
    )

    st.success("Gemini connection successful!")

    st.write(response.text)

except Exception as e:
    st.error(f"Gemini error: {e}")
