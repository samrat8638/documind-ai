from rag.chucking import create_chunks

# text = """
# Python is a popular programming language.
# It is used for web development and artificial intelligence.
# Python also supports data analysis and automation.
# RAG helps AI retrieve relevant information from documents.
# ChromaDB stores document embeddings for similarity search.
# """

# chunks = create_chucks(
#     text=text,
#     chunk_size=50,
#     overlap=10
# )


# for index , chunk in enumerate(chunks,start=1):
#     print(f"\nChunk {index}")
#     print(chunk)
#     print("Characters",len(chunk))

# print("\nTotal Chunks",len(chunk)) 


text = "A" * 250
print(text)
chunks = create_chunks(
    text,
    chunk_size=100,
    overlap=20
)

for i, chunk in enumerate(chunks, start=1):
    print(f"Chunk {i}: {len(chunk)} characters")

print("Total chunks:", len(chunks))