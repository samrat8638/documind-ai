from rag.vector_store import collection

collection.delete(
    where={"file_name": "test.txt"}
)

print("Remaining documents:", collection.count())