import asyncio
import sys
from pathlib import Path

# Ensure project root on sys.path when run directly
proj_root = Path(__file__).resolve().parents[2]
if str(proj_root) not in sys.path:
    sys.path.insert(0, str(proj_root))


async def main():
    try:
        try:
            # try package import when run as module
            from backend.core import db
        except Exception:
            from core import db

        seed_file = Path(__file__).resolve().parents[1] / "data" / "ml_history_seed.json"
        if not seed_file.exists():
            print(f"Seed file not found: {seed_file}")
            return

        import json
        with open(seed_file, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        # upsert document with fixed _id so subsequent runs overwrite
        doc = {"_id": "ml_history_seed", **data}
        res = await db.database.ml_history.replace_one({"_id": "ml_history_seed"}, doc, upsert=True)
        print("Upsert result:", res.raw_result)

        # read back
        read = await db.database.ml_history.find_one({"_id": "ml_history_seed"})
        if read:
            read.pop("_id", None)
            print("Document in DB:")
            import json
            print(json.dumps(read, indent=2, default=str))
        else:
            print("Failed to read back ml_history_seed from DB")

    except Exception as e:
        print("Error while seeding ml_history:", e)


if __name__ == "__main__":
    asyncio.run(main())
