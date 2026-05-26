import os
from groq import Groq
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, "..", "..", "project.env")
load_dotenv(dotenv_path=ENV_PATH)

api_key = os.getenv("OPENAI_API_KEY")
client = Groq(api_key=api_key)

def call_llm(context: str, question: str, history: list) -> str:
    if not api_key:
        return "Error: API key not set in project.env"
    try:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful customer support assistant. "
                    "Answer ONLY based on the provided context. "
                    "If the context does not contain enough information, "
                    "say: 'I do not have enough information to answer that.' "
                    "Do not make up information."
                )
            }
        ]
        for pair in history[-5:]:
            messages.append({"role": "user", "content": pair["user"]})
            messages.append({"role": "assistant", "content": pair["assistant"]})

        messages.append({
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}"
        })

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.2,
            max_tokens=500
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"Error calling LLM: {str(e)}"