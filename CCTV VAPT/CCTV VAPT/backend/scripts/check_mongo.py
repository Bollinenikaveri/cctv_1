import asyncio
import sys
from pathlib import Path

# Ensure project root is on sys.path so we can import package modules when running
proj_root = Path(__file__).resolve().parents[2]

# Prefer importing via package name when script is executed as a module
try:
    from backend.core import db
except Exception:
    # fallback: ensure project root is on sys.path and import top-level package
    if str(proj_root) not in sys.path:
        sys.path.insert(0, str(proj_root))
    from core import db


async def ping_and_show():
    try:
        res = await db.client.admin.command('ping')
        print('Mongo ping ok:', res)
    except Exception as e:
        print('Mongo ping error:', e)
        return

    try:
        # show a sample document from ml_history (if exists)
        doc = await db.database.ml_history.find_one({})
        if doc:
            doc.pop('_id', None)
            print('\nFound ml_history document:')
            import json

            print(json.dumps(doc, indent=2, default=str))
        else:
            print('\nNo ml_history document found in database.')
    except Exception as e:
        print('Error reading ml_history:', e)


if __name__ == '__main__':
    asyncio.run(ping_and_show())
