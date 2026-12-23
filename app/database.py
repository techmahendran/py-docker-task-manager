import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME")

if not MONGODB_URL:
    raise ValueError("MONGODB_URL is missing")

if not DATABASE_NAME:
    raise ValueError("DATABASE_NAME is missing")

client = MongoClient(MONGODB_URL)

db = client[DATABASE_NAME]

tasks_collection = db["tasks"]

try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")
except Exception as e:
    print("MongoDB connection failed:", e)