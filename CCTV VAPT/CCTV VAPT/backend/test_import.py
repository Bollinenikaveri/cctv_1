import traceback
import sys

try:
    import app
    print("✅ App imported successfully!")
except Exception as e:
    with open("full_error.txt", "w", encoding="utf-8") as f:
        f.write("❌ Error importing app:\n\n")
        f.write(traceback.format_exc())
    print("Error written to full_error.txt")
    sys.exit(1)
