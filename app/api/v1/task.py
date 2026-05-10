from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db_session
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse,
    TaskStatus,
)
from app.services.task_service import TaskService

# Las tareas viven dentro de un proyecto — la URL refleja esa jerarquía
# /projects/{project_id}/tasks en lugar de solo /tasks
router = APIRouter(prefix="/projects/{project_id}/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: int,
    data: TaskCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = TaskService(db)
    return await service.create_task(project_id, data, user_id=current_user["id"])


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    project_id: int,
    page: int = 1,
    page_size: int = 10,
    # Filtros opcionales en query params — /tasks?status=pending&assigned_to=1
    status: Optional[TaskStatus] = None,
    assigned_to: Optional[int] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = TaskService(db)
    return await service.get_tasks(
        project_id,
        user_id=current_user["id"],
        page=page,
        page_size=page_size,
        status=status.value if status else None,
        assigned_to=assigned_to,
    )


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    project_id: int,
    task_id: int,
    data: TaskUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = TaskService(db)
    return await service.update_task(
        project_id, task_id, data, user_id=current_user["id"]
    )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    project_id: int,
    task_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = TaskService(db)
    await service.delete_task(project_id, task_id, user_id=current_user["id"])