from modules.groq_client import chat

def answer_question(question, context, language="English"):
    prompt = f"""You are an academic assistant. Answer ONLY from the context below. Respond in {language}.

Context:
{context}

Question:
{question}"""
    return chat(prompt, system=f"You are a helpful academic assistant. Always respond in {language}.")
