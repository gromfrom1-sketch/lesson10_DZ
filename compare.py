"""Крок 5. Chroma (HNSW) проти перебору з ДЗ 9 (список Python + косинусна подібність)."""

import numpy as np

from chunks import chunks
from config import TOP_K, embed
from search import QUESTIONS, search


def normalize(v):
    v = np.array(v)
    return v / np.linalg.norm(v)         # після цього скалярний добуток = косинусна подібність


# як build_index() у ДЗ 9: вектори рахуються заново і живуть лише в пам'яті
index = [{**c, "vector": normalize(v)}
         for c, v in zip(chunks, embed([c["text"] for c in chunks], "RETRIEVAL_DOCUMENT"))]


def brute_force(question, k=TOP_K):
    q = normalize(embed([question], "RETRIEVAL_QUERY")[0])
    scored = sorted(((float(q @ c["vector"]), c["id"]) for c in index), reverse=True)
    return scored[:k]


for question in QUESTIONS:
    exact = brute_force(question)
    ann = [(r["similarity"], r["id"]) for r in search(question)]
    ids1, ids2 = [i for _, i in exact], [i for _, i in ann]
    common = len(set(ids1) & set(ids2))
    verdict = "повністю" if ids1 == ids2 else "ті самі, інший порядок" if common == TOP_K \
        else "частково" if common else "ні"
    sims = dict((i, s) for s, i in ann)
    same = all(abs(s - sims[i]) <= 0.01 for s, i in exact if i in sims) if common else False
    print(f"\n? {question}\n  top-3 збіглися: {verdict}; similarity збігаються: {'так' if same else 'ні'}")
    for (s1, i1), (s2, i2) in zip(exact, ann):
        print(f"  перебір {i1:<30} {s1:.3f} | chroma {i2:<30} {s2:.3f}")
