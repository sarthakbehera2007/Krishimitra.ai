"""
KrishiMitra AI - Route Package Init
Exports all route modules
"""
from fastapi import APIRouter
from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router
from app.api.routes.api_routes import (
    farmers_router, weather_router, disease_router, crops_router,
    market_router, schemes_router, soil_router, reports_router
)

# Create named routers for main.py
auth = type('module', (), {'router': auth_router})()
chat = type('module', (), {'router': chat_router})()
farmers = type('module', (), {'router': farmers_router})()
weather = type('module', (), {'router': weather_router})()
disease = type('module', (), {'router': disease_router})()
crops = type('module', (), {'router': crops_router})()
market = type('module', (), {'router': market_router})()
schemes = type('module', (), {'router': schemes_router})()
soil = type('module', (), {'router': soil_router})()
reports = type('module', (), {'router': reports_router})()
