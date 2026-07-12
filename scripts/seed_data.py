"""
KrishiMitra AI - Database Seed Script
Run: python scripts/seed_data.py
Seeds MongoDB with sample farmer accounts and crop/disease data.
"""
import asyncio
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.db.mongodb import connect_to_mongo, get_collection, Collections
from app.core.security import hash_password
from loguru import logger


SAMPLE_FARMERS = [
    {
        "name": "Ramesh Kumar Panda",
        "email": "ramesh@example.com",
        "phone": "9876543210",
        "password_hash": hash_password("Farmer@123"),
        "role": "farmer",
        "preferred_language": "od",
        "farming_practice": "conventional",
        "total_land_hectares": 2.5,
        "location": {
            "state": "Odisha",
            "district": "Cuttack",
            "village": "Badamba",
            "latitude": 20.47,
            "longitude": 85.61,
            "pincode": "754031"
        },
        "plots": [
            {
                "plot_id": "P001",
                "area_hectares": 1.5,
                "current_crop": "Rice",
                "irrigation_type": "flood",
                "crop_history": ["Rice", "Mustard"],
                "soil": {
                    "type": "alluvial",
                    "ph": 6.2,
                    "nitrogen_kg_ha": 220,
                    "phosphorus_kg_ha": 22,
                    "potassium_kg_ha": 180,
                    "organic_carbon_percent": 0.7
                }
            }
        ],
        "profile_complete": True,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login": None,
    },
    {
        "name": "Sunita Devi",
        "email": "sunita@example.com",
        "phone": "9123456789",
        "password_hash": hash_password("Farmer@123"),
        "role": "farmer",
        "preferred_language": "hi",
        "farming_practice": "organic",
        "total_land_hectares": 1.0,
        "location": {
            "state": "Uttar Pradesh",
            "district": "Varanasi",
            "village": "Shivpur",
            "latitude": 25.32,
            "longitude": 83.01,
            "pincode": "221003"
        },
        "plots": [
            {
                "plot_id": "P002",
                "area_hectares": 1.0,
                "current_crop": "Wheat",
                "irrigation_type": "drip",
                "crop_history": ["Wheat", "Rice", "Mustard"],
                "soil": {
                    "type": "alluvial",
                    "ph": 7.0,
                    "nitrogen_kg_ha": 280,
                    "phosphorus_kg_ha": 30,
                    "potassium_kg_ha": 220,
                    "organic_carbon_percent": 0.9
                }
            }
        ],
        "profile_complete": True,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login": None,
    }
]


async def seed():
    await connect_to_mongo()
    col = get_collection(Collections.FARMERS)

    for farmer in SAMPLE_FARMERS:
        existing = await col.find_one({"email": farmer["email"]})
        if not existing:
            await col.insert_one(farmer)
            logger.success(f"✅ Seeded farmer: {farmer['name']}")
        else:
            logger.info(f"⏭️  Farmer already exists: {farmer['email']}")

    total = await col.count_documents({})
    logger.info(f"📊 Total farmers in DB: {total}")
    logger.success("🌾 Seed complete! Login with: ramesh@example.com / Farmer@123")


if __name__ == "__main__":
    asyncio.run(seed())
