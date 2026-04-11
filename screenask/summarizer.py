from __future__ import annotations

from openai import OpenAI


def generate_meeting_notes(
    client: OpenAI,
    transcript: str,
    system_prompt: str,
    model: str,
) -> str:
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    "Ниже полная транскрипция встречи. "
                    "Сформируй структурированный markdown по инструкции.\n\n"
                    f"{transcript}"
                ),
            },
        ],
    )
    content = (response.choices[0].message.content or "").strip()
    if not content:
        raise ValueError("GPT вернул пустой конспект.")
    return content

