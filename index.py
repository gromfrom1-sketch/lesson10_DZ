from chunks import chunks
from config import COLLECTION, EMBED_MODEL, embed, get_db

col = get_db().get_or_create_collection(
    name=COLLECTION,
    configuration={"hnsw": {"space": "cosine"}},
)

texts = [c["text"] for c in chunks]
col.upsert(
    ids=[c["id"] for c in chunks],
    documents=texts,
    embeddings=embed(texts, "RETRIEVAL_DOCUMENT"),
    metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"],
                "section": c["section"], "emb_model": EMBED_MODEL} for c in chunks],
)
print("Записів у колекції:", col.count())
