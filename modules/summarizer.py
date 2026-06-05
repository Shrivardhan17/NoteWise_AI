from modules.groq_client import chat

def summarize_notes(text, mode="short", language="English"):

    prompts = {
        "short": f"Summarize these academic notes in 200 words. Respond in {language}.\n\nNotes:\n{text}",
        "detailed": f"Create a detailed academic summary with sections and headings. Respond in {language}.\n\nNotes:\n{text}",
        "keypoints": f"Extract the most important key points as a bullet list. Respond in {language}.\n\nNotes:\n{text}"
    }

    return chat(prompts[mode], system=f"You are an expert academic summarizer. Always respond in {language}.")
