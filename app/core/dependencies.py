import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.config import settings

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """
    Valida el token preguntándole al Auth Service.
    Retorna el usuario como dict — no tenemos modelo User local.
    """
    token = credentials.credentials

    # Le preguntamos al Auth Service si el token es válido
    # Si el Auth Service retorna 200, el token es válido y obtenemos el usuario
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.AUTH_SERVICE_URL}/api/v1/users/me",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5.0,  # Si el Auth Service no responde en 5s, fallamos
            )
        except httpx.RequestError:
            # El Auth Service no está disponible
            raise HTTPException(
                status_code=503,
                detail="Servicio de autenticación no disponible"
            )

    if response.status_code != 200:
        raise HTTPException(
            status_code=401,
            detail="Token inválido o expirado"
        )

    # Retornamos el usuario como dict — contiene id, email, username, is_active
    return response.json()


async def get_db_session(
    db: AsyncSession = Depends(get_db)
) -> AsyncSession:
    return db