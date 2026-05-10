from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.task import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    """
    Repositorio específico para tareas.
    Agrega filtros por proyecto, estado y asignado.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(Task, db)

    async def get_by_project(
        self,
        project_id: int,
        skip: int = 0,
        limit: int = 10,
        status: str | None = None,      # Filtro opcional por estado
        assigned_to: int | None = None,  # Filtro opcional por asignado
    ) -> list[Task]:
        # Construimos la query dinámicamente según los filtros recibidos
        # Si no se pasa status, trae todas las tareas del proyecto
        query = select(Task).where(Task.project_id == project_id)

        if status:
            query = query.where(Task.status == status)

        if assigned_to:
            query = query.where(Task.assigned_to == assigned_to)

        result = await self.db.execute(
            query.offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_project(
        self,
        project_id: int,
        status: str | None = None,
        assigned_to: int | None = None,
    ) -> int:
        # Cuenta tareas respetando los mismos filtros — para la paginación
        query = (
            select(func.count())
            .select_from(Task)
            .where(Task.project_id == project_id)
        )

        if status:
            query = query.where(Task.status == status)

        if assigned_to:
            query = query.where(Task.assigned_to == assigned_to)

        result = await self.db.execute(query)
        return result.scalar_one()