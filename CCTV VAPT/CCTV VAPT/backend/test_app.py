import sys
import traceback

print("Testing app import...")
print("=" * 80)

try:
    import app
    print("\n✅ SUCCESS!")
    print(f"App: {app.app}")
except Exception as e:
    print("\n❌ FAILED!")
    print("\nFull traceback:")
    traceback.print_exc()
    
    # Write to file for inspection
    with open("import_error.txt", "w") as f:
        traceback.print_exc(file=f)
    print("\nError saved to import_error.txt")
