from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_answer(question, context):

    prompt = f"""
    You are an AI Document Assistant.

    Answer the user's question using ONLY the
    information provided in the document context.

    If the answer is not available in the context,
    clearly say that the information is not available.

    Document Context:
    {context}

    User Question:
    {question}

    Provide a clear and concise answer.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text