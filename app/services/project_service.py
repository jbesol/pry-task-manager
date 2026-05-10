from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectListResponse, ProjectResponse
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError


class ProjectService:
    def __init__(self, db: AsyncSession):
        # El servicio crea el repositorio — no sabe nada de SQLAlchemy directamente
        self.repo = ProjectRepository(db)

    async def create_project(
        self, data: ProjectCreate, owner_id: int
    ) -> ProjectResponse:
        # Creamos el objeto Project y lo pasamos al repositorio
        # El servicio no hace queries — eso es responsabilidad del repositorio
        project = Project(
            title=data.title,
            description=data.description,
            owner_id=owner_id,
        )
        created = await self.repo.create(project)
        return ProjectResponse.model_validate(created)

    async def get_projects(
        self, owner_id: int, page: int = 1, page_size: int = 10
    ) -> ProjectListResponse:
        # Calculamos el offset a partir de la página
        # página 1 → offset 0, página 2 → offset 10, etc.
        skip = (page - 1) * page_size

        projects = await self.repo.get_by_owner(owner_id, skip=skip, limit=page_size)
        total = await self.repo.count_by_owner(owner_id)

        return ProjectListResponse(
            items=[ProjectResponse.model_validate(p) for p in projects],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_project(
        self, project_id: int, user_id: int
    ) -> ProjectResponse:
        project = await self.repo.get_by_id(project_id)

        if not project:
            raise NotFoundError("Project", project_id)

        # Verificamos que el usuario sea owner o miembro antes de mostrar el proyecto
        member = await self.repo.get_member(project_id, user_id)
        if project.owner_id != user_id and not member:
            raise ForbiddenError()

        return ProjectResponse.model_validate(project)

    async def update_project(
        self, project_id: int, data: ProjectUpdate, user_id: int
    ) -> ProjectResponse:
        project = await self.repo.get_by_id(project_id)

        if not project:
            raise NotFoundError("Project", project_id)

        # Solo el owner puede editar el proyecto
        if project.owner_id != user_id:
            raise ForbiddenError("Solo el owner puede editar el proyecto")

        # Actualizamos solo los campos que vienen en el request
        # exclude_unset=True ignora los campos que no se enviaron
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)

        await self.repo.db.flush()
        await self.repo.db.refresh(project)
        return ProjectResponse.model_validate(project)

    async def delete_project(
        self, project_id: int, user_id: int
    ) -> None:
        project = await self.repo.get_by_id(project_id)

        if not project:
            raise NotFoundError("Project", project_id)

        # Solo el owner puede eliminar el proyecto
        if project.owner_id != user_id:
            raise ForbiddenError("Solo el owner puede eliminar el proyecto")

        await self.repo.delete(project)

    async def add_member(
        self, project_id: int, user_id: int, new_member_id: int
    ) -> None:
        project = await self.repo.get_by_id(project_id)

        if not project:
            raise NotFoundError("Project", project_id)

        # Solo el owner puede agregar miembros
        if project.owner_id != user_id:
            raise ForbiddenError("Solo el owner puede agregar miembros")

        # Verificamos que el usuario no sea ya miembro
        existing = await self.repo.get_member(project_id, new_member_id)
        if existing:
            raise ConflictError("El usuario ya es miembro de este proyecto")

        await self.repo.add_member(project_id, new_member_id)