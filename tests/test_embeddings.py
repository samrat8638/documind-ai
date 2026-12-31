from rag.embeddings import generate_embeddings

chunks = [
    "Python is a programming language.",
    "RAG retrieves relevant information from documents.",
    "ChromaDB stores vector embeddings."
]

embeddings = generate_embeddings(chunks)

print("Total embeddings:", len(embeddings))
print("Vector dimension:", len(embeddings[0]))
print("First embedding:", embeddings[0])