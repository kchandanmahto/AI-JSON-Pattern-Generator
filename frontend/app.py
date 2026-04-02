from datetime import date

import requests
import streamlit as st
import json

# ---------- CONFIG ----------
st.set_page_config(page_title="AI JSON Generator", layout="wide")

# BACKEND_URL = "http://127.0.0.1:8000/api/generate"
BACKEND_URL = "http://127.0.0.1:8000/generate"

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
}
.stTextArea textarea {
    background-color: #1e293b;
    color: white;
}
.stButton>button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ---------- TOP BAR ----------
top1, top2 = st.columns([8,1])

with top1:
    search = st.text_input("🔍 Search")

with top2:
    st.markdown("### 👤")

st.title("⚡ AI JSON Pattern Generator")

# ---------- SIDEBAR ----------
st.sidebar.title("⚙️ Settings")

llm = st.sidebar.selectbox("Select LLM", ["Groq", "OpenAI", "Gemini"])
count = st.sidebar.selectbox("Number of Questions", [1, 5, 10, 20])
difficulty = st.sidebar.selectbox("Difficulty", ["easy", "medium", "hard"])

questions_type = st.sidebar.selectbox(
    "Question Type",
    ["mcq", "descriptive", "true_false", "fill_in_the_blanks", "coding"]
)

subject = st.sidebar.text_input("Subject")
topic = st.sidebar.text_input("Topic")
instructions = st.sidebar.text_area("Instructions (Prompt)")
language = st.sidebar.selectbox("Language", ["English", "Hindi"])

# ---------- MAIN ----------
col1, col2, col3 = st.columns([2,2,1])

# ---------- INPUT ----------
with col1:
    st.subheader("📥 JSON Input")

    uploaded_file = st.file_uploader("Upload JSON", type=["json"])
    json_input = st.text_area("Paste JSON", height=200)

    if uploaded_file:
        json_input = uploaded_file.read().decode("utf-8")
        st.success("JSON Loaded ✅")

# ---------- SETTINGS VIEW ----------
with col2:
    st.subheader("⚙️ Settings Preview")
    st.write("LLM:", llm)
    st.write("Type:", questions_type)
    st.write("Topic:", topic)
    st.write("Difficulty:", difficulty)

# ---------- ANALYTICS ----------
with col3:
    st.subheader("📊 Analytics")
    st.metric("Questions", count)
    st.metric("LLM", llm)
    st.metric("Type", questions_type)

# ---------- OUTPUT ----------
st.subheader("📤 Output")

output_box = st.empty()
generated_list = []

# ---------- GENERATE ----------
if st.button("🚀 Generate Questions"):

    try:
        template = json.loads(json_input)

        payload = {
    "template": template,
    "count": count,
    "settings": {
        "topic": str(topic),
        "difficulty": str(difficulty),
        "questions_type": str(questions_type),
        "instructions": str(instructions)
    }
}

        with st.spinner("Generating with AI..."):
            res = requests.post(BACKEND_URL, json=payload)

        if res.status_code != 200:
            st.error("Backend Error ❌")
        else:
            data = res.json()

            if data.get("status") == "success":
                generated_list = data["data"]
                output_box.json(generated_list)
                st.success("AI Generated Successfully 🚀")
            else:
                st.error(data.get("message", "Unknown error"))

    except json.JSONDecodeError:
        st.error("Invalid JSON ❌")

    except Exception as e:
        st.error(f"Error: {e}")

# ---------- ACTION ----------
if generated_list:
    json_str = json.dumps(generated_list, indent=2)

    colA, colB = st.columns(2)

    with colA:
        st.download_button("⬇️ Download JSON", json_str, file_name="output.json")

    with colB:
        st.code(json_str, language="json")

# ---------- LIST ----------
st.subheader("📋 Generated Questions")

if generated_list:
    for q in generated_list:
        st.write("•", q.get("question", "No question"))