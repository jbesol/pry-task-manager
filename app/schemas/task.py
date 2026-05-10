from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class TaskStatus(str, Enum):
    # Enum garantiza que solo estos valores son válidos
    # Si alguien envía "terminado" en lugar de "done", Pydantic lo rechaza
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"


# --- Request schemas ---

class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.PENDING  # Por defecto toda tarea empieza pendiente
    assigned_to: int | None = None           # Opcional — puede no estar asignada


class TaskUpdate(BaseModel):
    # Igual que ProjectUpdate — solo actualizas lo que envías
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    assigned_to: int | None = None


# --- Response schemas ---

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    project_id: int
    assigned_to: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    # Mismo patrón de paginación que en proyectos
    items: list[TaskResponse]
    total: int
    page: int
    page_size: int