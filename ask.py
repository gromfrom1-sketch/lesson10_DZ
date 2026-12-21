"""Повний міні-RAG: пошук у Chroma → поріг → відповідь моделі з джерелами.

Запуск:  python ask.py "Яка знижка для бібліотек?"
"""

import sys

from google.genai import types

from config import MODEL, gclient
from search import search

NO_ANSWER = "У наданих документах немає інформації для відповіді."


def generate(question, hits):
    """Відповідь за чанками, що пройшли поріг. Повертає (текст, токени запиту, токени відповіді)."""
    if not hits:                          # нічого релевантного — модель не викликаємо, токени не витрачаємо
        return NO_ANSWER, 0, 0
    context = "\n\n---\n\n".join(f"[Джерело: {r['source']}, {r['section']}]\n{r['text']}" for r in hits)
    prompt = f"""Ти — асистент видавництва «Зоряний лист». Відповідай ВИКЛЮЧНО на основі блоку КОНТЕКСТ.
Якщо відповіді в контексті немає — напиши рівно: "{NO_ANSWER}"
Відповідай стисло, українською. У кінці вкажи джерела у форматі [Джерело: ...].

КОНТЕКСТ:
{context}

ПИТАННЯ: {question}"""
    response = gclient.models.generate_content(
        model=MODEL, contents=prompt, config=types.GenerateContentConfig(temperature=0))
    u = response.usage_metadata
    # «роздуми» моделі, якщо є, теж тарифікуються як відповідь
    tokens_out = (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)
    return response.text or NO_ANSWER, u.prompt_token_count or 0, tokens_out


def ask(question):
    return generate(question, [r for r in search(question) if r["passed"]])[0]


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or input("Питання: ")))
