from search import search, show

QUESTION = "Як скасувати замовлення і повернути гроші?"

show(f"{QUESTION} [без фільтра]", search(QUESTION))
for source in ["publisher_rules.md", "Dlia_avtoriv.md"]:
    show(f"{QUESTION} [source = {source}]", search(QUESTION, where={"source": source}))
