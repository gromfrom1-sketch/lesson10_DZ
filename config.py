"""Спільні налаштування: моделі, база Chroma, поріг і функція embed()."""

from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")

MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 768

COLLECTION = "kb_gemini001_768"
DB_PATH = str(HERE / "chroma_db")

TOP_K = 3
THRESHOLD = 0.65

gclient = genai.Client()


def embed(texts, task_type):
    """RETRIEVAL_DOCUMENT — для чанків, RETRIEVAL_QUERY — для питання."""
    resp = gclient.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=EMBED_DIM),
    )
    return [e.values for e in resp.embeddings]


def get_db():
    return chromadb.PersistentClient(path=DB_PATH)
