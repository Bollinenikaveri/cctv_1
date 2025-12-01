"""Mongo helper serialization."""


def serialize_doc(doc: dict) -> dict:
    if not doc:
        return doc
    # Convert ObjectId to string when present; otherwise leave doc unchanged
    if "_id" in doc:
        try:
            doc["_id"] = str(doc["_id"])
        except Exception:
            # If conversion fails, leave original value
            pass
    return doc


# Alias for compatibility
serialize_one = serialize_doc


def serialize_many(docs: list[dict]) -> list[dict]:
    return [serialize_doc(doc) for doc in docs]


