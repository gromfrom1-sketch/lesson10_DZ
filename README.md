# ДЗ 10. Міні-RAG видавництва «Зоряний лист» у Chroma

База знань з ДЗ 9, розширена двома документами правил, зберігається у векторній базі Chroma на диску: 44 чанки з 9 джерел.

| Файл | Що це |
|---|---|
| `chunks.py` | крок 1: чанки з полями `id`, `text`, `source`, `chunk_index`; правила ріжуться по статтях |
| `knowledge_base.py`, `docs/` | дані: FAQ з ДЗ 9, правила видавництва (22 статті), правила прийому рукописів (10 статей) |
| `config.py` | моделі, поріг, `embed()`, підключення до бази |
| `index.py` | крок 2: індексація через `upsert` |
| `random_ids.py` | крок 3: експеримент із випадковими ID |
| `search.py` | кроки 4 і 7: пошук із distance, similarity і порогом |
| `compare.py` | крок 5: Chroma проти перебору з ДЗ 9 |
| `filter_test.py` | крок 6: фільтр за `source` |
| `ask.py` | повний RAG: пошук + відповідь моделі з джерелами |
| `web_chat.py` | веб-чат (Streamlit) з лічильником токенів і умовною вартістю в Claude Sonnet 5.5 |
| `report.md` | звіт |

## Запуск (Windows, PowerShell)

```powershell
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env                  # вписати свій GEMINI_API_KEY
.venv\Scripts\python index.py          # Записів у колекції: 44
.venv\Scripts\python search.py
.venv\Scripts\python ask.py "Яка знижка для бібліотек?"
.venv\Scripts\streamlit run web_chat.py   # веб-чат
```

Моделі: `gemini-embedding-001` (768 вимірів) для пошуку, `gemini-3.5-flash-lite` для відповідей.
