"""MongoDB client with connection pooling, error handling, and reconnection."""

import asyncio
import logging
from pathlib import Path
from typing import Any

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import pymongo
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure

from .config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

class MongoDBConnection:
    def __init__(self):
        self.client: AsyncIOMotorClient | None = None
        self.database: AsyncIOMotorDatabase | None = None
        self._connected = False
        self._reconnect_attempts = 3
        self._reconnect_delay = 2  # seconds

    async def connect(self) -> None:
        """Establish connection to MongoDB with retry logic."""
        for attempt in range(self._reconnect_attempts):
            try:
                # Motor handles connection pooling internally
                self.client = AsyncIOMotorClient(
                    settings.mongo_uri,
                    maxPoolSize=10,  # Connection pooling
                    minPoolSize=5,
                    maxIdleTimeMS=30000,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=10000,
                    retryWrites=True,
                    retryReads=True,
                )
                # Ping to verify connection
                await self.client.admin.command("ping")
                self.database = self.client[settings.database_name]
                self._connected = True
                logger.info("Successfully connected to MongoDB")
                # Initialize Beanie with models
                from models.device_mongo import DeviceDocument
                from models.scan_mongo import ScanDocument
                from models.details_mongo import DetailsDocument
                from models.user_mongo import UserDocument
                from models.scheduled_scan import ScheduledScanDocument
                from models.scan_status import ScanStatusDocument
                await init_beanie(
                    database=self.database,
                    document_models=[
                        DeviceDocument,
                        ScanDocument,
                        DetailsDocument,
                        UserDocument,
                        ScheduledScanDocument,
                        ScanStatusDocument
                    ]
                )
                return
            except Exception as e:
                logger.warning(f"MongoDB connection attempt {attempt + 1} failed: {e}")
                if attempt < self._reconnect_attempts - 1:
                    await asyncio.sleep(self._reconnect_delay)
                else:
                    logger.error("Failed to connect to MongoDB after all attempts")
                    raise e

    async def disconnect(self) -> None:
        """Close the MongoDB connection gracefully."""
        if self.client:
            self.client.close()
            self._connected = False
            logger.info("Disconnected from MongoDB")

    def is_connected(self) -> bool:
        return self._connected

    async def get_database(self) -> AsyncIOMotorDatabase:
        if not self._connected:
            await self.connect()
        return self.database

# Global connection instance
mongo_connection = MongoDBConnection()

# Export the database getter
async def get_database() -> AsyncIOMotorDatabase:
    return await mongo_connection.get_database()

# For backward compatibility, expose database directly (will connect on first access)
database = None  # Will be set after connection

async def initialize_database():
    global database
    database = await get_database()



