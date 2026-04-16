import os
import httpx
from fastapi import HTTPException

# Allow override via environment so the service works both locally and in Docker.
# Default to localhost:8001 which is convenient when running uvicorn locally.
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")


async def validate_user(user_id: int):
    url = f"{USER_SERVICE_URL}/api/v1/users/{user_id}"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.get(url)
    except httpx.RequestError as exc:
        # Network-level error (DNS, connection refused, timeout, etc.)
        raise HTTPException(
            status_code=502, detail=f"Cannot reach user-service at {USER_SERVICE_URL}: {exc}")

    if res.status_code == 404:
        raise HTTPException(
            status_code=400, detail=f"Invalid user_id: {user_id}")
    if res.status_code >= 400:
        # Propagate other client/service errors as 502 Bad Gateway
        raise HTTPException(
            status_code=502, detail=f"user-service error: {res.status_code}")

    return res.json()
