"""Кроки 4 і 7. Пошук: лише підключення до готової колекції, без індексації."""

from config import COLLECTION, THRESHOLD, TOP_K, embed, get_db

# 6 питань з ДЗ 9; на останні два відповіді в базі немає
QUESTIONS = [
    "Скільки днів іде доставка паперової книжки?",
    "Чи можна повернути електронну книжку?",
    "Купив роман, прочитав пару сторінок — не моє. Можна здати назад?",
    "Як швидко я зможу почати читати, якщо куплю книжку на телефон?",
    "Який зараз курс долара?",
    "Хто виграв чемпіонат світу з футболу?",
]

col = get_db().get_collection(COLLECTION)


def search(question, k=TOP_K, where=None):
    q = embed([question], "RETRIEVAL_QUERY")[0]
    # query_embeddings, а не query_texts: інакше Chroma візьме свою модель, несумісну з нашою
    res = col.query(query_embeddings=[q], n_results=k, where=where,
                    include=["documents", "metadatas", "distances"])
    return [{"id": id_, "section": meta["section"], "source": meta["source"], "text": doc,
             "distance": round(dist, 3), "similarity": round(1 - dist, 3),
             "passed": (1 - dist) >= THRESHOLD}
            for id_, doc, meta, dist in zip(res["ids"][0], res["documents"][0],
                                            res["metadatas"][0], res["distances"][0])]


def show(title, results):
    print(f"\n? {title}")
    for n, r in enumerate(results, 1):
        print(f"  {n}) id={r['id']:<30} distance={r['distance']:.3f}  similarity={r['similarity']:.3f}  "
              f"поріг: {'так' if r['passed'] else 'ні':<3} | {r['section']}")


if __name__ == "__main__":
    print(f"Записів у колекції: {col.count()}, поріг: {THRESHOLD}")
    for question in QUESTIONS:
        show(question, search(question))
