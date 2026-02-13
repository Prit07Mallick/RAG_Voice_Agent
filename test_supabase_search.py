from core.vector_store import VectorStoreManager

print("🔧 Creating VectorStoreManager...")
vs = VectorStoreManager()

print("\n🔍 Running test search...")
results = vs.search_documents(
    query="password reset policy",
    top_k=3
)

print("\n📄 Search Results:")
for i, doc in enumerate(results, 1):
    print(f"\nResult {i}")
    print("Content:", doc.get("content"))
    print("Similarity:", doc.get("similarity"))
