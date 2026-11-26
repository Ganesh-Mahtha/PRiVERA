import os
from dotenv import load_dotenv

load_dotenv()


def generate_answer(query, disclosed_facts):
    if not disclosed_facts:
        return "I don't have sufficient permitted information to answer this question."

    api_key = os.getenv("OPENAI_API_KEY")

    # Safe fallback if no API key is configured
    if not api_key:
        return "Based on the permitted information: " + " ".join(
            fact["content"] for fact in disclosed_facts
        )

    from openai import OpenAI

    client = OpenAI(api_key=api_key)

    context = "\n".join(
        f"- {fact['content']}" for fact in disclosed_facts
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer the user's question concisely using ONLY the "
                    "provided permitted facts. Do not infer, invent, or "
                    "request additional personal information. If the facts "
                    "are insufficient, say so."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {query}\n\nPermitted facts:\n{context}",
            },
        ],
        temperature=0,
    )

    return response.choices[0].message.content
