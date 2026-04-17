import httpx
from fastapi import HTTPException
import os

USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8001")


async def validate_user(user_id: int):
    """🔀 TRANSFORMASI: Menggantikan `from user_service import get_user_by_id`
    Menjadi HTTP call antar service (loose coupling)"""
    async with httpx.AsyncClient(timeout=3.0) as client:
        res = await client.get(f"{USER_SERVICE_URL}/api/v1/users/{user_id}")
        if res.status_code != 200:
            raise HTTPException(400, f"User {user_id} not found or invalid")
        return res.json()
