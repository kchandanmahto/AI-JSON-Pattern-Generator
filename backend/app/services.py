# import os
# import json
# from click import prompt
# import requests
# from dotenv import load_dotenv
# from app.validator import validate_input, validate_output
# from app.utils import get_today

# load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# # ---------- GROQ CALL ----------
# def call_groq(prompt):

#     url = "https://api.groq.com/openai/v1/chat/completions"

#     headers = {
#         "Authorization": f"Bearer {GROQ_API_KEY}",
#         "Content-Type": "application/json"
#     }

#     data = {
#         "model": "llama3-70b-8192",
#         "messages": [
#             {"role": "system", "content": "You generate STRICT JSON only."},
#             {"role": "user", "content": prompt}
#         ],
#         "temperature": 0.7
#     }

#     try:
#         res = requests.post(url, headers=headers, json=data, timeout=10)

#         if res.status_code != 200:
#             return None

#         result = res.json()
#         return result["choices"][0]["message"]["content"]

#     except Exception as e:
#         print("Groq Error:", e)
#         return None


# # ---------- PROMPT ----------
# def build_prompt(template, settings):

#     return f"""
# You are an AI JSON generator.

# STRICT RULES:
# - Return ONLY valid JSON (no text, no explanation)
# - Keep EXACT same keys
# - ONLY update "question" and "date"

# SETTINGS:
# Topic: {settings.get("topic")}
# Difficulty: {settings.get("difficulty")}
# Type: {settings.get("questions_type")}
# Instructions: {settings.get("instructions")}

# INPUT JSON:
# {json.dumps(template, indent=2)}
# """


# # ---------- SAFE JSON PARSER ----------
# def safe_parse_json(text):

#     try:
#         return json.loads(text)
#     except:
#         # try to extract JSON manually
#         try:
#             start = text.find("{")
#             end = text.rfind("}") + 1
#             return json.loads(text[start:end])
#         except:
#             return None


# # ---------- PIPELINE ----------
# def run_pipeline(payload):

#     template = payload.get("template")
#     count = payload.get("count", 1)
#     settings = payload.get("settings", {})

#     # STEP 1: INPUT VALIDATION
#     if not validate_input(template):
#         return {"status": "error", "message": "Invalid input JSON"}

#     results = []

#     for _ in range(count):

#         # STEP 2: PROMPT
#         prompt = build_prompt(template, settings)

#         # STEP 3: LLM CALL
#         raw = call_groq(prompt)

#         if not raw:
#             return {"status": "error", "message": "LLM API failed"}

#         # STEP 4: PARSE
#         generated = safe_parse_json(raw)

#         if not generated:
#             return {"status": "error", "message": "Invalid AI response"}

#         # STEP 5: POST PROCESS
#         generated["date"] = get_today()

#         # STEP 6: OUTPUT VALIDATION
#         if not validate_output(generated, template):
#             return {"status": "error", "message": "Schema mismatch"}

#         results.append(generated)

#     return {
#         "status": "success",
#         "count": count,
#         "data": results
#     }


# print("API KEY:", GROQ_API_KEY)

# raw = call_groq(prompt)
# print("RAW RESPONSE:", raw)

# generated = safe_parse_json(raw)
# print("PARSED:", generated)


import os
import json
import requests
from dotenv import load_dotenv
from app.validator import validate_input, validate_output
from app.utils import get_today

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# ---------- GROQ CALL ----------
def call_groq(prompt):

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "llama3-70b-8192",
        "messages": [
            {"role": "system", "content": "You generate STRICT JSON only."},
            {"role": "user", "content": str(prompt)}
        ],
        "temperature": 0.7
    }

    try:
        print("SENDING TO GROQ:", data)  # DEBUG

        res = requests.post(url, headers=headers, json=data, timeout=10)

        print("STATUS CODE:", res.status_code)

        if res.status_code != 200:
            print("ERROR RESPONSE:", res.text)
            return None

        result = res.json()
        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("Groq Error:", e)
        return None


# ---------- PROMPT ----------
def build_prompt(template, settings):

    return f"""
You are an AI JSON generator.

STRICT RULES:
- Return ONLY valid JSON (no explanation)
- Keep EXACT same keys
- ONLY update "question" and "date"

SETTINGS:
Topic: {str(settings.get("topic", ""))}
Difficulty: {str(settings.get("difficulty", ""))}
Type: {str(settings.get("questions_type", ""))}
Instructions: {str(settings.get("instructions", ""))}

INPUT JSON:
{json.dumps(template, indent=2, default=str)}
"""


# ---------- SAFE JSON PARSER ----------
def safe_parse_json(text):

    try:
        return json.loads(text)
    except:
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            return json.loads(text[start:end])
        except:
            return None


# ---------- PIPELINE ----------
def run_pipeline(payload):

    template = payload.get("template")
    count = payload.get("count", 1)
    settings = payload.get("settings", {})

    print("PAYLOAD RECEIVED:", payload)

    # STEP 1: INPUT VALIDATION
    if not validate_input(template):
        return {"status": "error", "message": "Invalid input JSON"}

    results = []

    for _ in range(count):

        # STEP 2: PROMPT
        prompt = build_prompt(template, settings)

        # STEP 3: LLM CALL
        raw = call_groq(prompt)
        print("RAW RESPONSE:", raw)

        if not raw:
            return {"status": "error", "message": "LLM API failed"}

        # STEP 4: PARSE
        generated = safe_parse_json(raw)
        print("PARSED:", generated)

        if not generated:
            return {"status": "error", "message": "Invalid AI response"}

        # STEP 5: POST PROCESS
        generated["date"] = get_today()

        # STEP 6: OUTPUT VALIDATION
        if not validate_output(generated, template):
            return {"status": "error", "message": "Schema mismatch"}

        results.append(generated)

    return {
        "status": "success",
        "count": count,
        "data": results
    }


print("API KEY:", GROQ_API_KEY)