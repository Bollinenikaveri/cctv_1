#!/usr/bin/env python
"""Debug script to show full import error traceback."""
import sys
import traceback

print("=" * 80)
print("ATTEMPTING TO IMPORT APP MODULE")
print("=" * 80)

try:
    import app
    print("\n✅ SUCCESS: App module imported successfully!")
    print(f"App object: {app.app}")
except Exception as e:
    print("\n❌ ERROR: Failed to import app module\n")
    print("Full Traceback:")
    print("-" * 80)
    traceback.print_exc()
    print("-" * 80)
    print(f"\nError Type: {type(e).__name__}")
    print(f"Error Message: {str(e)}")
    sys.exit(1)
