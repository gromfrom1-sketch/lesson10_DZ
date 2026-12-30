import uuid

from chunks import chunks
from config import embed, get_db

NAME = "kb_test_random_ids"
db = get_db()
texts = [c["text"] for c in chunks]
vectors = embed(texts, "RETRIEVAL_DOCUMENT")

col = db.get_or_create_collection(name=NAME, configuration={"hnsw": {"space": "cosine"}})
for run in (1, 2):
    col.upsert(ids=[str(uuid.uuid4()) for _ in chunks], documents=texts, embeddings=vectors)
    print(f"Випадкові ID, індексація {run}: {col.count()}")

db.delete_collection(NAME)
print("Тестову колекцію видалено. Лишились:", [c.name for c in db.list_collections()])
