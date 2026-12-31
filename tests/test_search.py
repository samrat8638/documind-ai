from rag.embeddings import generate_embeddings
from rag.vector_store import search_documents

query = "What are the next development steps for the AI Document Scanner project?"

query_embedding = generate_embeddings([query])[0]

results = search_documents(query_embedding=query_embedding,n_results=3)

print("retrived documnets:")

for document , metadata , distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):
    print("\nDocument:", document)
    print("Metadata:", metadata)
    print("Distance:", distance)

