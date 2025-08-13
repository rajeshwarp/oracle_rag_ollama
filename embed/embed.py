
import json
from sentence_transformers import SentenceTransformer
import chromadb
import os
import numpy as np
import time

# Use persistent storage for ChromaDB
CHROMA_DB_PATH = "chroma_db"
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

with open("chunk_gatewayv2.json",'r',encoding='utf-8') as file:
    gateway = json.load(file)
with open("chunk_jmeter.json",'r',encoding='utf-8') as file:
    jmeter = json.load(file)

all_chunks = gateway + jmeter
all_chunk_texts = [chunk["chunk_content"] for chunk in all_chunks]


# Timing: Embedding generation
start = time.time()
EMBED_CACHE_PATH = "chunk_embeddings.npy"
model = SentenceTransformer("multi-qa-MiniLM-L6-cos-v1")
if os.path.exists(EMBED_CACHE_PATH):
    embeddings = np.load(EMBED_CACHE_PATH)
    print(f"Loaded cached embeddings from {EMBED_CACHE_PATH}")
else:
    embeddings = model.encode(all_chunk_texts, batch_size=32, convert_to_numpy=True, show_progress_bar=True)
    np.save(EMBED_CACHE_PATH, embeddings)
    print(f"Generated and cached {len(embeddings)} embeddings to {EMBED_CACHE_PATH}")
print(f"Each vector has {embeddings[0].shape[0]} dimensions")
print("Embedding time:", time.time() - start, "seconds")


# Efficient vector store usage: check if collection exists and only add if needed
collection_name = "doc_collection"
if collection_name in [c.name for c in chroma_client.list_collections()]:
    collection = chroma_client.get_collection(collection_name)
    print(f"Using existing collection: {collection_name}")
else:
    collection = chroma_client.create_collection(name=collection_name)
    collection.add(
        documents=all_chunk_texts,
        ids=[f"chunk_{i}" for i in range(len(all_chunks))],
        embeddings=embeddings.tolist()
    )
    print(f"Created and populated new collection: {collection_name}")


# Timing: Query embedding and vector search
start = time.time()
queries = ["what is jmeter? What is worker node and controller node?"]
query_embeddings = model.encode(queries, batch_size=8, convert_to_numpy=True)
results = collection.query(
    query_embeddings=query_embeddings[0],
    n_results=2,  # Only return the top 2 chunks
)
print("ChromaDB query time:", time.time() - start, "seconds")


# Concatenate the top returned chunks and include their source URLs
top_chunk_indices = results["ids"][0]  # These are the chunk IDs returned by ChromaDB
id_to_chunk = {f"chunk_{i}": chunk for i, chunk in enumerate(all_chunks)}


# Limit context length sent to LLM (max 1024 characters)
answer_with_sources = []
total_length = 0
max_context_length = 1024
for idx, chunk_id in enumerate(top_chunk_indices):
    chunk = id_to_chunk.get(chunk_id)
    if chunk:
        content = chunk["chunk_content"]
        url = chunk.get("url", "[no url]")
        entry = f"[{idx+1}] {content}\nSource: {url}\n"
        if total_length + len(entry) <= max_context_length:
            answer_with_sources.append(entry)
            total_length += len(entry)
        else:
            break
concatenated_answer = "\n".join(answer_with_sources)




# Summarization using local Ollama LLM (llama3.2:3b)
import requests
def summarize(text, question=None):
    prompt = (
        "Answer the following question using the provided context. "
        "For each fact, mention the source URL in your answer. "
        f"\n\nContext:\n{text}\n\nQuestion: {question if question else ''}\nAnswer:"
    )
    start = time.time()
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False
        }
    )
    result = response.json()
    print("LLM call time:", time.time() - start, "seconds")
    return result.get("response", "").strip()



# Use the user's query as the question for the LLM
user_question = queries[0] if queries and queries[0].strip() else None
if not user_question:
    print("Error: No question provided. Please provide a valid question.")
else:
    final_answer = summarize(concatenated_answer, question=user_question)
    print("\nConcatenated and summarized answer with sources:\n")
    print(final_answer)