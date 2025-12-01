#  Gemini Memory & Personality Engine

A small companion-AI system that:

- Extracts **long-term user memory** from chat messages  
- Stores it in a **structured, append-only JSON memory store**  
- Uses that memory to generate responses in different **personality styles**  
- Lets you **paste your own 30 messages** and watch memory update live

Built with **Streamlit + Google Gemini**.

---
Live demo:** [https://YOUR-STREAMLIT-APP-URL ](https://gemini-memory-persona-dvqgdws3m5d2ybmqi4pmt5.streamlit.app/) 

---

## What This Project Demonstrates

This project was built to match a “companion AI” style assignment:

1. **Memory Extraction Module**
   - Ingests ~30 user messages (or any text block)  
   - Extracts:
     - Preferences (likes/dislikes, habits, hobbies)
     - Emotions (stressors, mood patterns)
     - Beliefs, facts, goals, relationships, health hints  
   - Uses **Gemini JSON mode** to return a structured object

2. **Dynamic Memory Store**
   - Memory is **append-only**:
     - New observations are **added**, never deleted
     - Contradictions are preserved  
       - Example:  
         - First: “I hate indecisive people”  
         - Later: “Actually I love indecisive people”  
       - Both end up in memory, giving a realistic history
   - Stored in `st.session_state` as:

   ```json
   {
     "preferences": {},
     "emotions": {},
     "beliefs": {},
     "facts": {},
     "goals": {},
     "relationships": {},
     "health": {}
   }

## 🎭 Personality Engine

The **same user message** produces **different tones** based on the selected persona:

- **Neutral**
- **Calm Mentor**
- **Witty Friend**
- **Therapist**

Personas are implemented via **Gemini system instructions** that receive:

-  The full **memory JSON**
-  The current **user query**
-  A **tone description** per persona

This ensures that:
- The *content logic* remains consistent
- The *delivery style* changes dynamically

---

##  Interactive UI

###  Left Sidebar
- Paste your own messages (e.g., 30 past chat messages)
- Click **“Extract / Update Memory”**
- Watch the **current memory JSON update live**

### 🔹 Main Area
- Choose a **persona**
- Type a **chat message**
- See how the **response changes with the same memory**

---

##  Architecture Overview

###  Tech Stack
- **Frontend:** Streamlit  
- **LLM:** Google Gemini (e.g., `gemini-1.5-pro`)  
- **Config:** `.env` locally, `st.secrets` on Streamlit Cloud  

---

###  High-Level Flow

1. **User pastes 30 messages** in the sidebar text area.
2. On clicking **“Extract / Update Memory”**:
   - App sends:
     - Existing memory JSON
     - New messages
   - To Gemini with:  
     `response_mime_type="application/json"`
3. **Gemini replies with only the NEW information** in structured JSON.
4. The app **merges this into existing memory**:
   -  Append-only
   -  No deletion
   - Contradictions preserved
5. User sends a new chat message and selects a **persona**.
6. The app calls Gemini again with:
   - A `system_instruction` describing the persona
   - The **entire memory JSON**
   - The **user’s new message**
7. Gemini generates a response that:
   -  Respects the persona
   -  Uses relevant memory (e.g., stressors, likes, allergies)

---

##  Project Structure

```text
.
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env                # Local API key (not committed to Git)
└── .gitignore          # Excludes .env, venv, cache, etc.

