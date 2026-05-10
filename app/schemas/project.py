from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel


# --- Request schemas ---

class ProjectCreate(BaseModel):
    title: str
    description: str | None = None


class ProjectUpdate(BaseModel):
    # Todos los campos opcionales — solo actualizas lo que envías
    # Esto se llama PATCH semántico — no necesitas mandar todo el objeto
    title: str | None = None
    description: str | None = None


# --- Response schemas ---

class ProjectResponse(BaseModel):
    id: int
    title: str
    description: str | None
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    # Paginación — nunca devuelves todos los registros de una vez
    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int