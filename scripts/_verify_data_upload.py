from core.document_processor import DocumentProcessor
from core.vector_store import VectorStoreManager

if __name__ == "__main__":
    print("\n📄 Verifying upload of existing data files...\n")

    # Step 1: Read & chunk existing files from data/
    processor = DocumentProcessor()
    documents = processor.process_directory("./data")

    if not documents:
        print("❌ No documents found in ./data")
        exit(1)

    print(f"✅ Extracted {len(documents)} document chunks")

    # Step 2: Upload to Supabase
    vector_store = VectorStoreManager()
    result = vector_store.create_index(documents)

    print("\n✅ Upload verification completed")
    print(result)
