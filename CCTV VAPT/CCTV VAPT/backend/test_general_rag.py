"""
Test RAG retrieval for general queries
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.sankalp_assistant import sankalp_assistant


async def main():
    print("=" * 60)
    print("Testing RAG Query: 'What devices are vulnerable?'")
    print("=" * 60)
    print()
    
    try:
        # Test query
        query = "What devices are vulnerable?"
        
        print(f"Query: {query}")
        print("\nRetrieving context from RAG index...")
        print("-" * 60)
        
        # Get RAG context
        rag_docs = sankalp_assistant.retrieve_context(query, k=5)
        
        print(f"\n✅ Retrieved {len(rag_docs)} documents")
        
        if rag_docs:
            print("\nRetrieved Documents:")
            for i, doc in enumerate(rag_docs, 1):
                print(f"\n{i}. Document:")
                print(f"   Metadata: {doc['metadata']}")
        else:
            print("\n⚠️ No documents retrieved from RAG index")
        
        print("\n" + "=" * 60)
        print("Testing full query_async...")
        print("=" * 60)
        
        # Test full query
        result = await sankalp_assistant.query_async(query)
        
        print(f"\nResponse:")
        print(result['response'])
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
