import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

def split_text(text, chunk_size=1000):

    chunks = []

    for i in range(
        0,
        len(text),
        chunk_size
    ):
        chunks.append(
            text[i:i+chunk_size]
        )

    return chunks


def build_index(text):

    chunks = split_text(text)

    embeddings = model.encode(chunks)

    embeddings = np.array(
        embeddings
    ).astype("float32")

    index = faiss.IndexFlatL2(
        embeddings.shape[1]
    )

    index.add(embeddings)

    return index, chunks


def search_chunks(
    query,
    index,
    chunks,
    k=3
):

    q_embedding = model.encode(
        [query]
    )

    q_embedding = np.array(
        q_embedding
    ).astype("float32")

    distances, indices = index.search(
        q_embedding,
        k
    )

    results = []

    for idx in indices[0]:

        results.append(
            chunks[idx]
        )

    return "\n".join(results)