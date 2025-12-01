"""
Build RAG Index Script
Builds the initial Chroma DB index from MongoDB device data.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.sankalp_assistant import sankalp_assistant


async def main():
    print("=" * 60)
    print("SankalpAI RAG Index Builder")
    print("=" * 60)
    print()
    
    print("Building RAG index from MongoDB device data...")
    print("This may take a few moments...")
    print()
    
    try:
        result = await sankalp_assistant.build_index_from_db(force_rebuild=True)
        
        print("=" * 60)
        print("RESULT:")
        print("=" * 60)
        print(f"Status: {result.get('status')}")
        print(f"Message: {result.get('message')}")
        print(f"Indexed Count: {result.get('indexed_count', 0)}")
        print(f"Timestamp: {result.get('timestamp', 'N/A')}")
        print("=" * 60)
        
        if result.get('status') == 'success':
            print("\n✅ RAG index built successfully!")
            print(f"✅ Indexed {result.get('indexed_count', 0)} devices")
            print("\nYou can now use the chatbot with RAG-powered responses!")
        else:
            print(f"\n⚠️ Index build completed with status: {result.get('status')}")
            print(f"Message: {result.get('message')}")
    
    except Exception as e:
        print("=" * 60)
        print("ERROR:")
        print("=" * 60)
        print(f"Failed to build RAG index: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
