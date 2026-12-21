"""Повний міні-RAG: пошук у Chroma → поріг → відповідь моделі з джерелами.

Запуск:  python ask.py "Яка знижка для бібліотек?"
"""

import sys

from google.genai import types

from config import MODEL, gclient
from search import search

NO_ANSWER = "У наданих документах немає інформації для відповіді."


def ask(question):
    hits = [r for r in search(question) if r["passed"]]
    if not hits:                          # нічого релевантного — модель не викликаємо
        return NO_ANSWER
    context = "\n\n---\n\n".join(f"[Джерело: {r['source']}, {r['section']}]\n{r['text']}" for r in hits)
    prompt = f"""Ти — асистент видавництва «Зоряний лист». Відповідай ВИКЛЮЧНО на основі блоку КОНТЕКСТ.
Якщо відповіді в контексті немає — напиши рівно: "{NO_ANSWER}"
Відповідай стисло, українською. У кінці вкажи джерела у форматі [Джерело: ...].

КОНТЕКСТ:
{context}

ПИТАННЯ: {question}"""
    response = gclient.models.generate_content(
        model=MODEL, contents=prompt, config=types.GenerateContentConfig(temperature=0))
    return response.text


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or input("Питання: ")))
