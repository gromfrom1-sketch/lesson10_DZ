import re
from pathlib import Path

from knowledge_base import KNOWLEDGE_BASE

RULES = ["publisher_rules.md", "pravyla_pryiomu_rukopysiv.md"]
DOCS_DIR = Path(__file__).parent / "docs"


def split_articles(text):
    parts = re.split(r"^(?=## Стаття \d+)", text, flags=re.M)
    return [p.strip().removeprefix("## ") for p in parts if p.startswith("## Стаття")]


records = [(c["meta"]["source"], c["meta"]["section"], c["text"]) for c in KNOWLEDGE_BASE]
records += [(name, article.splitlines()[0], article)
            for name in RULES
            for article in split_articles((DOCS_DIR / name).read_text(encoding="utf-8"))]

chunks, counters = [], {}
for source, section, text in records:
    i = counters.get(source, 0)
    counters[source] = i + 1
    chunks.append({
        "id": f"{Path(source).stem}#{i:03d}",
        "text": text, "source": source, "chunk_index": i, "section": section,
    })


if __name__ == "__main__":
    print(f"Чанків: {len(chunks)}, джерел: {len(counters)}")
    for c in chunks:
        print(f"{c['id']:<30} {len(c['text']):>5} симв. | {c['section']}")
