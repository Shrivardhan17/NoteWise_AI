import json
from modules.groq_client import chat

def generate_flashcards(text, language="English"):
    prompt = f"""Create 10 study flashcards from the following notes.
Respond in {language}.
Return ONLY a valid JSON array, no markdown.

Format:
[
  {{"front": "Term or Question", "back": "Definition or Answer"}}
]

Notes:
{text[:20000]}"""

    try:
        result = chat(prompt, system=f"You are a flashcard creator. Respond only in valid JSON. Language: {language}.", temperature=0.3)
        result = result.replace("```json", "").replace("```", "").strip()
        start = result.find("[")
        end = result.rfind("]") + 1
        return json.loads(result[start:end])
    except Exception as e:
        return [{"front": f"Error: {str(e)}", "back": "Please try again."}]
