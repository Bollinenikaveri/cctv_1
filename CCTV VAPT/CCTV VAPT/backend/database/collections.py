"""Mongo collection shortcuts with lazy loading."""

from core.db import database


class LazyCollection:
    """Lazy collection accessor that waits for database initialization."""
    def __init__(self, name: str):
        self.name = name
        self._collection = None
    
    def _ensure_collection(self):
        """Ensure database and collection are available."""
        if database is None:
            raise RuntimeError(
                f"Database not initialized. Cannot access {self.name} collection. "
                "Make sure MongoDB connection is established before using collections."
            )
        if self._collection is None:
            self._collection = getattr(database, self.name)
        return self._collection
    
    def __getattr__(self, attr):
        """Proxy attribute access to the underlying collection."""
        collection = self._ensure_collection()
        return getattr(collection, attr)


# Create lazy collection proxies
devices = LazyCollection('devices')
scan_results = LazyCollection('scan_results')
vulnerabilities = LazyCollection('vulnerabilities')
cve_map = LazyCollection('cve_map')
firmware_db = LazyCollection('firmware_db')
ml_predictions = LazyCollection('ml_predictions')
reports = LazyCollection('reports')
api_logs = LazyCollection('api_logs')
user_accounts = LazyCollection('user_accounts')
details = LazyCollection('Details')

