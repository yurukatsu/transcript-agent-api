"""MongoDB database connection."""

import os
from functools import lru_cache

from pymongo import MongoClient
from pymongo.database import Database


@lru_cache
def get_mongo_client() -> MongoClient:
    """Get MongoDB client (singleton)."""
    host = os.getenv("MONGO_BIND_IP", "localhost")
    port = int(os.getenv("MONGO_PORT", "27017"))
    username = os.getenv("MONGO_INITDB_ROOT_USERNAME", "root")
    password = os.getenv("MONGO_INITDB_ROOT_PASSWORD", "password")

    return MongoClient(
        host=host,
        port=port,
        username=username,
        password=password,
    )


def get_db() -> Database:
    """Get MongoDB database."""
    client = get_mongo_client()
    db_name = os.getenv("MONGO_DB_NAME", "lsegkd")
    return client[db_name]


def get_collection_names() -> dict[str, str]:
    """Get collection names from environment."""
    return {
        "headlines": os.getenv("MONGO_COLECTION_NAME_HEADLINES", "headlines"),
        "transcripts": os.getenv("MONGO_COLECTION_NAME_TRANSCRIPTS", "transcripts"),
        "securities": os.getenv("MONGO_COLECTION_NAME_SECURITIES", "securities"),
    }
