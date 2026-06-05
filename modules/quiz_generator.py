import json
from modules.groq_client import chat

def generate_mcq(text, language="English"):
    prompt = f"""Generate 10 multiple-choice questions from the following notes.
Respond in {language}.
Return ONLY valid JSON, no markdown, no explanation.

Format:
[
  {{
    "question": "Question text",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "Correct Option"
  }}
]

Notes:
{text[:20000]}"""

    try:
        result = chat(prompt, system=f"You are a quiz generator. Respond only in valid JSON. Language: {language}.", temperature=0.2)
        result = result.replace("```json", "").replace("```", "").strip()
        # Extract JSON array
        start = result.find("[")
        end = result.rfind("]") + 1
        return json.loads(result[start:end])
    except Exception as e:
        return [{"question": f"Error generating quiz: {str(e)}", "options": ["Retry", "Check API key", "Check internet", "All of above"], "answer": "Retry"}]
