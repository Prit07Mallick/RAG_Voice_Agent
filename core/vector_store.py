# core/vector_store.py - SIMPLER VERSION
from typing import List, Dict
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from supabase import create_client, Client
from config.settings import settings


class VectorStoreManager:
    """Manages Supabase vector database operations - Simplified for reliability"""
    
    def __init__(self):
        print("🔧 Initializing VectorStoreManager...")
        
        # Initialize Gemini embeddings
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=settings.embedding_model,
            google_api_key=settings.google_api_key
        )
        
        # Initialize Supabase client with service role key
        self.supabase: Client = create_client(
            settings.supabase_url,
            settings.supabase_service_role_key
        )
        
        # Test connection
        try:
            result = self.supabase.table(settings.supabase_table_name)\
                .select("*", count="exact")\
                .limit(1)\
                .execute()
            print(f"✅ Connected to Supabase table '{settings.supabase_table_name}' with {result.count} documents")
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            raise
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar documents using vector similarity.
        SIMPLIFIED: Less filtering, more permissive
        
        Args:
            query: Search query text
            top_k: Number of results to return
            
        Returns:
            List of documents with content, metadata, and similarity score
        """
        try:
            print(f"\n🔍 Searching: '{query}'")
            
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Call the match function in Supabase
            # Get more results than needed to have buffer
            response = self.supabase.rpc(
                settings.supabase_match_function,
                {
                    'query_embedding': query_embedding,
                    'match_count': top_k * 2,  # Get 2x more for filtering
                    'filter': {}
                }
            ).execute()
            
            results = response.data or []
            
            # Log results for debugging
            if results:
                print(f"📊 Found {len(results)} documents")
                
                # Show top 3 for debugging
                for i, doc in enumerate(results[:3]):
                    similarity = doc.get('similarity', 0)
                    content_preview = doc.get('content', '')[:100].replace('\n', ' ')
                    print(f"  [{i+1}] Similarity: {similarity:.3f} | {content_preview}...")
            else:
                print("⚠️ No documents found!")
            
            # Return top_k results (no strict filtering)
            return results[:top_k]
            
        except Exception as e:
            print(f"❌ Vector search failed: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def create_index(self, documents: List) -> str:
        """
        Store documents in Supabase with embeddings.
        
        Args:
            documents: List of documents to store
            
        Returns:
            Status message
        """
        print(f"📤 Storing {len(documents)} documents in Supabase...")
        
        success_count = 0
        
        for i, doc in enumerate(documents):
            try:
                # Extract text
                if hasattr(doc, 'text'):
                    text = doc.text
                elif hasattr(doc, 'page_content'):
                    text = doc.page_content
                else:
                    text = str(doc)
                
                # Limit text length to avoid embedding errors
                text = text[:8000]
                
                # Skip empty documents
                if not text.strip():
                    print(f"  ⚠️ Skipping empty document {i+1}")
                    continue
                
                # Generate embedding
                embedding = self.embeddings.embed_query(text)
                
                # Extract metadata
                metadata = {}
                if hasattr(doc, 'metadata'):
                    metadata = doc.metadata
                
                # Insert into Supabase
                self.supabase.table(settings.supabase_table_name).insert({
                    "content": text,
                    "metadata": metadata,
                    "embedding": embedding
                }).execute()
                
                success_count += 1
                
                # Progress update
                if (i + 1) % 5 == 0:
                    print(f"  Progress: {i+1}/{len(documents)} documents uploaded")
                    
            except Exception as e:
                print(f"  ⚠️ Failed to upload document {i+1}: {str(e)[:100]}")
        
        result = f"✅ Successfully uploaded {success_count}/{len(documents)} documents"
        print(result)
        return result
