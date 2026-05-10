from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db_session
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # Extraemos el id del usuario del dict que retorna el Auth Service
    service = ProjectService(db)
    return await service.create_project(data, owner_id=current_user["id"])


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    page: int = 1,
    page_size: int = 10,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = ProjectService(db)
    return await service.get_projects(
        owner_id=current_user["id"], page=page, page_size=page_size
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    service = ProjectService(db)
    return await service.get_project(project_id, user_id=current_user["id"])


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # PATCH en lugar de PUT — solo actualizas los campos que envías
    # PUT reemplazaría el objeto completo
    service = ProjectService(db)
    return await service.update_project(project_id, data, user_id=current_user["id"])


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # 204 No Content — exitoso pero sin body en la respuesta
    # Es el código correcto para DELETE
    service = ProjectService(db)
    await service.delete_project(project_id, user_id=current_user["id"])


@router.post("/{project_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_member(
    project_id: int,
    user_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # El user_id viene en la URL — es el usuario que se quiere agregar
    # current_user["id"] es quien hace la petición — debe ser el owner
    service = ProjectService(db)
    await service.add_member(project_id, current_user["id"], new_member_id=user_id)