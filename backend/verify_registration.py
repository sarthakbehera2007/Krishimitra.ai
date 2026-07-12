import asyncio
from app.api.routes.auth import register
from app.models.schemas import FarmerCreate
from app.db.mongodb import connect_to_mongo

async def main():
    await connect_to_mongo()
    payload = FarmerCreate(
        name='Demo Farmer',
        email='demo@krishimitra.com',
        password='Password123!',
        phone='9999999999',
        preferred_language='en',
        location={
            'latitude': 20.5937,
            'longitude': 78.9629,
            'state': 'Odisha',
            'district': 'Cuttack',
            'village': 'Test Village'
        },
        total_land_hectares=2.5,
        farming_practice='conventional',
        plots=[]
    )
    result = await register(payload)
    print(result)

asyncio.run(main())
