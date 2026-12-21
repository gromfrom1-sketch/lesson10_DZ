"""Крок 6. Одне питання тричі: без фільтра, з правильним і з неправильним джерелом."""

from search import search, show

# схожі чанки є у двох джерелах: стаття про скасування замовлення і скасування передзамовлення в FAQ
QUESTION = "Як скасувати замовлення і повернути гроші?"

show(f"{QUESTION} [без фільтра]", search(QUESTION))
for source in ["publisher_rules.md", "Dlia_avtoriv.md"]:   # відповідь є / відповіді немає
    show(f"{QUESTION} [source = {source}]", search(QUESTION, where={"source": source}))
