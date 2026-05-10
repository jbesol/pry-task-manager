from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.repositories.task_repository import TaskRepository
from app.repositories.project_repository import ProjectRepository
from app.schemas.task import TaskCreate, TaskUpdate, TaskListResponse, TaskResponse
from app.core.exceptions import NotFoundError, ForbiddenError


class TaskService:
    def __init__(self, db: AsyncSession):
        self.task_repo = TaskRepository(db)
        # Necesitamos el project_repo para verificar que el proyecto existe
        # y que el usuario tiene acceso antes de operar sobre sus tareas
        self.project_repo = ProjectRepository(db)

    async def _verify_project_access(
        self, project_id: int, user_id: int
    ) -> None:
        """
        Método privado — verifica que el proyecto existe y el usuario tiene acceso.
        El guión bajo al inicio es convención Python para métodos internos.
        Se reutiliza en todos los métodos que necesitan esta verificación.
        """
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Project", project_id)

        member = await self.project_repo.get_member(project_id, user_id)
        if project.owner_id != user_id and not member:
            raise ForbiddenError()

        # Expunge loaded objects so SQLAlchemy stops tracking them.
        # Without this, adding a Task with project_id causes back_populates to
        # append the task to project.tasks, marking the project dirty and
        # emitting UPDATE projects instead of INSERT INTO tasks on flush.
        self.project_repo.db.expunge(project)
        if member:
            self.project_repo.db.expunge(member)

    async def create_task(
        self, project_id: int, data: TaskCreate, user_id: int
    ) -> TaskResponse:
        await self._verify_project_access(project_id, user_id)

        task = Task(
            title=data.title,
            description=data.description,
            status=data.status.value,  # .value convierte el Enum a string
            project_id=project_id,
            assigned_to=data.assigned_to,
        )
        created = await self.task_repo.create(task)
        return TaskResponse.model_validate(created)

    async def get_tasks(
        self,
        project_id: int,
        user_id: int,
        page: int = 1,
        page_size: int = 10,
        status: str | None = None,
        assigned_to: int | None = None,
    ) -> TaskListResponse:
        await self._verify_project_access(project_id, user_id)

        skip = (page - 1) * page_size

        tasks = await self.task_repo.get_by_project(
            project_id, skip=skip, limit=page_size,
            status=status, assigned_to=assigned_to
        )
        total = await self.task_repo.count_by_project(
            project_id, status=status, assigned_to=assigned_to
        )

        return TaskListResponse(
            items=[TaskResponse.model_validate(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update_task(
        self, project_id: int, task_id: int, data: TaskUpdate, user_id: int
    ) -> TaskResponse:
        await self._verify_project_access(project_id, user_id)

        task = await self.task_repo.get_by_id(task_id)
        if not task or task.project_id != project_id:
            raise NotFoundError("Task", task_id)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            # Si el campo es status y viene como Enum, lo convertimos a string
            if field == "status" and value is not None:
                value = value.value
            setattr(task, field, value)

        await self.task_repo.db.flush()
        await self.task_repo.db.refresh(task)
        return TaskResponse.model_validate(task)

    async def delete_task(
        self, project_id: int, task_id: int, user_id: int
    ) -> None:
        await self._verify_project_access(project_id, user_id)

        task = await self.task_repo.get_by_id(task_id)
        if not task or task.project_id != project_id:
            raise NotFoundError("Task", task_id)

        await self.task_repo.delete(task)