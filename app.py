import streamlit as st
import json
import google.generativeai as genai
import os
from dotenv import load_dotenv

# -------------------------------------------------------
# LOAD API KEY
# -------------------------------------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except:
        api_key = None

# -------------------------------------------------------
# STREAMLIT CONFIG
# -------------------------------------------------------
st.set_page_config(
    page_title="Dynamic AI Memory & Persona Engine",
    layout="wide",
    page_icon=""
)

# -------------------------------------------------------
# SESSION STATE (DYNAMIC MEMORY)
# -------------------------------------------------------
if "memory" not in st.session_state:
    st.session_state.memory = {
        "preferences": {},
        "emotions": {},
        "beliefs": {},
        "facts": {},
        "goals": {},
        "relationships": {},
        "health": {}
    }

# -------------------------------------------------------
# MEMORY EXTRACTION (DYNAMIC + APPEND)
# -------------------------------------------------------
def extract_and_update_memory(new_chat, existing_memory):
    try:
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(
            "gemini-2.5-flash",
            generation_config={"response_mime_type": "application/json"}
        )

        prompt = f"""
You are a long-term memory extraction engine for a companion AI.

Extract ONLY what is NEW from the chat below.

Return ONLY JSON with this exact structure:

{{
  "preferences": {{}},
  "emotions": {{}},
  "beliefs": {{}},
  "facts": {{}},
  "goals": {{}},
  "relationships": {{}},
  "health": {{}}
}}

Rules:
- Each key must map to a list of strings
- If a new statement contradicts an old one, DO NOT remove the old one
- Always APPEND new values
- If nothing new exists for a category, leave it empty

EXISTING MEMORY (DO NOT DELETE FROM IT):
{json.dumps(existing_memory, indent=2)}

USER CHAT:
{new_chat}
"""

        response = model.generate_content(prompt)
        new_data = json.loads(response.text)

        #  MERGE MEMORY (APPEND MODE)
        for category in existing_memory:
            new_category_data = new_data.get(category, {})

            if isinstance(new_category_data, list):
                if "general" not in existing_memory[category]:
                     existing_memory[category]["general"] = []
                existing_memory[category]["general"].extend(new_category_data)

            # If Gemini returned the correct DICT format
            elif isinstance(new_category_data, dict):
                for key, values in new_category_data.items():
                    if not isinstance(values, list):
                        values = [values]

                    if key not in existing_memory[category]:
                        existing_memory[category][key] = []

                    existing_memory[category][key].extend(values)
                

                   

        return existing_memory

    except Exception as e:
        st.error(f"Gemini Error: {e}")
        return existing_memory

# -------------------------------------------------------
# PERSONA RESPONSE
# -------------------------------------------------------
def persona_response(user_input, memory, persona):
    try:
        genai.configure(api_key=api_key)

        personas = {
            "Neutral": "You are a helpful neutral assistant.",
            "Calm Mentor": "You are calm, wise, emotionally grounding.",
            "Witty Friend": "You are funny, playful, and sarcastic.",
            "Therapist": "You validate emotions and ask reflective questions."
        }

        system_instruction = f"""
{personas[persona]}

[USER MEMORY]
{json.dumps(memory, indent=2)}

Rules:
- Use memory when relevant
- Maintain persona strictly
"""

        model = genai.GenerativeModel(
            "gemini-2.5-flash",
            system_instruction=system_instruction
        )

        response = model.generate_content(user_input)
        return response.text

    except Exception as e:
        return f"Error: {e}"

# -------------------------------------------------------
# SIDEBAR: ENTER YOUR OWN 30 MESSAGES
# -------------------------------------------------------
with st.sidebar:
    st.header("1️ Enter Your Messages")

    user_chat_input = st.text_area(
        "Paste your 30 messages here:",
        height=300,
        placeholder="Example:\nI hate indecisive people\nI love sushi\nI'm stressed at work"
    )

    if st.button(" Extract / Update Memory"):
        if not api_key:
            st.error("API Key missing. Check your .env file.")
        else:
            with st.spinner("Updating memory..."):
                st.session_state.memory = extract_and_update_memory(
                    user_chat_input,
                    st.session_state.memory
                )
                st.success(" Memory Updated Dynamically!")

    st.subheader(" Current Memory")
    st.json(st.session_state.memory)

# -------------------------------------------------------
# MAIN CHAT UI
# -------------------------------------------------------
st.title(" Dynamic AI Memory + Persona Engine")

persona = st.radio(
    "Choose Persona",
    ["Neutral", "Calm Mentor", "Witty Friend", "Therapist"]
)

user_message = st.text_input("Talk to AI:")

if st.button("Generate Response"):
    with st.spinner("Thinking..."):
        reply = persona_response(
            user_message,
            st.session_state.memory,
            persona
        )

    st.markdown("###  You")
    st.write(user_message)

    st.markdown(f"###  {persona}")
    st.success(reply)
