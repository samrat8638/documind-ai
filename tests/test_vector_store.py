from rag.vector_store import client,collection , store_documents
from rag.embeddings import generate_embeddings 

chunks = [
    "Python is a programming language.",
    "RAG retrieves relevant information from documents.",
    "ChromaDB stores vector embeddings."
]

metadatas = [
    {"file_name": "test.txt", "chunk": 1},
    {"file_name": "test.txt", "chunk": 2},
    {"file_name": "test.txt", "chunk": 3}
]

embeddings = generate_embeddings(chunks)

result = store_documents(chunks=chunks,embeddings=embeddings,metadatas=metadatas)

print(result)

print("Total stored documents:", collection.count())
print("Current count:", collection.count())