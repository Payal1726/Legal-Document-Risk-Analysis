import logging
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from app.config import settings

logger = logging.getLogger("legal_risk.database")

class Database:
    client: AsyncIOMotorClient = None
    db = None

db_instance = Database()

async def connect_to_mongo():
    try:
        db_instance.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=2500
        )
        db_instance.db = db_instance.client[settings.DATABASE_NAME]
        # Test connection ping
        await db_instance.client.admin.command('ping')
        logger.info(f"Connected to MongoDB at {settings.MONGODB_URL}, database: {settings.DATABASE_NAME}")
    except Exception as e:
        logger.warning(f"Failed to connect to MongoDB: {e}. Will continue in fallback mode.")
        db_instance.client = None
        db_instance.db = None

async def close_mongo_connection():
    if db_instance.client:
        db_instance.client.close()
        logger.info("MongoDB connection closed.")

def get_database():
    return db_instance.db

