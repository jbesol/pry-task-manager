from __future__ import annotations

from typing import Generic, TypeVar, Type
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.database import Base

# TypeVar permite que el repositorio base funcione con cualquier modelo
# T representa cualquier clase que herede de Base (Project, Task, etc.)
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Repositorio base con operaciones CRUD genéricas.
    Todos los repositorios heredan de aquí para no repetir código.
    """

    def __init__(self, model: Type[ModelType], db: AsyncSession):
        # Guardamos el modelo y la sesión para usarlos en cada operación
        self.model = model
        self.db = db

    async def get_by_id(self, id: int) -> ModelType | None:
        # Busca un registro por su ID — retorna None si no existe
        result = await self.db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 10) -> list[ModelType]:
        # Paginación — skip es el offset, limit es el tamaño de página
        # Nunca traemos todos los registros de una vez
        result = await self.db.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def count(self) -> int:
        # Cuenta total de registros — necesario para la paginación
        result = await self.db.execute(
            select(func.count()).select_from(self.model)
        )
        return result.scalar_one()

    async def create(self, obj: ModelType) -> ModelType:
        # Agrega el objeto a la sesión y hace flush para obtener el ID
        # El commit lo maneja get_db automáticamente al final del request
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def delete(self, obj: ModelType) -> None:
        # Elimina el objeto — el commit lo maneja get_db
        await self.db.delete(obj)
        await self.db.flush()