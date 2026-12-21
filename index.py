"""Крок 2. Індексація: чанки → ембединги Gemini → Chroma на диску."""

from chunks import chunks
from config import COLLECTION, EMBED_MODEL, embed, get_db

# cosine задаємо явно: за замовчуванням у Chroma L2, і тоді 1 - distance не є подібністю
col = get_db().get_or_create_collection(
    name=COLLECTION,
    configuration={"hnsw": {"space": "cosine"}},
)

texts = [c["text"] for c in chunks]
col.upsert(                              # не add: наявні ID оновлюються, а не дублюються
    ids=[c["id"] for c in chunks],
    documents=texts,
    embeddings=embed(texts, "RETRIEVAL_DOCUMENT"),
    metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"],
                "section": c["section"], "emb_model": EMBED_MODEL} for c in chunks],
)
print("Записів у колекції:", col.count())
