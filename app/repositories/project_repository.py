from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.project import Project
from app.models.member import ProjectMember
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """
    Repositorio específico para proyectos.
    Hereda las operaciones CRUD del BaseRepository y agrega
    queries específicas de proyectos.
    """

    def __init__(self, db: AsyncSession):
        # Le decimos al BaseRepository que este repositorio trabaja con Project
        super().__init__(Project, db)

    async def get_by_owner(
        self, owner_id: int, skip: int = 0, limit: int = 10
    ) -> list[Project]:
        # Trae solo los proyectos que pertenecen a este usuario
        result = await self.db.execute(
            select(Project)
            .where(Project.owner_id == owner_id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_owner(self, owner_id: int) -> int:
        # Cuenta proyectos de un usuario — para la paginación
        result = await self.db.execute(
            select(func.count())
            .select_from(Project)
            .where(Project.owner_id == owner_id)
        )
        return result.scalar_one()

    async def get_member(
        self, project_id: int, user_id: int
    ) -> ProjectMember | None:
        # Verifica si un usuario es miembro de un proyecto
        # Usado para autorización — antes de editar verificamos membresía
        result = await self.db.execute(
            select(ProjectMember).where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def add_member(
        self, project_id: int, user_id: int, role: str = "member"
    ) -> ProjectMember:
        # Agrega un usuario como miembro del proyecto
        member = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            role=role,
        )
        self.db.add(member)
        await self.db.flush()
        return member