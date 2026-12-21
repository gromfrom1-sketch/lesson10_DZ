"""
Крок 1. Дані: FAQ з ДЗ 9 (12 чанків, 7 джерел) + документи з папки docs/:
правила видавництва (22 статті) і правила прийому рукописів (10 статей).

Правила ріжемо по статтях: одна стаття — одна закінчена тема — один чанк.
Перегляд без API:  python chunks.py
"""

import re
from pathlib import Path

from knowledge_base import KNOWLEDGE_BASE

RULES = ["publisher_rules.md", "pravyla_pryiomu_rukopysiv.md"]
DOCS_DIR = Path(__file__).parent / "docs"


def split_articles(text):
    """Ріже текст перед кожним заголовком «## Стаття N»; заголовок лишається в чанку,
    бо в ньому тема статті — це допомагає пошуку."""
    parts = re.split(r"^(?=## Стаття \d+)", text, flags=re.M)
    return [p.strip().removeprefix("## ") for p in parts if p.startswith("## Стаття")]


# (джерело, розділ, текст)
records = [(c["meta"]["source"], c["meta"]["section"], c["text"]) for c in KNOWLEDGE_BASE]
records += [(name, article.splitlines()[0], article)
            for name in RULES
            for article in split_articles((DOCS_DIR / name).read_text(encoding="utf-8"))]

chunks, counters = [], {}
for source, section, text in records:
    i = counters.get(source, 0)          # нумерація своя в кожному документі
    counters[source] = i + 1
    chunks.append({
        "id": f"{Path(source).stem}#{i:03d}",   # стабільний ID → upsert не створює дублікатів
        "text": text, "source": source, "chunk_index": i, "section": section,
    })


if __name__ == "__main__":
    print(f"Чанків: {len(chunks)}, джерел: {len(counters)}")
    for c in chunks:
        print(f"{c['id']:<30} {len(c['text']):>5} симв. | {c['section']}")
