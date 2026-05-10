from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Estado de la tarea — limitamos los valores válidos en el schema con Enum
    # Aquí lo guardamos como string simple para flexibilidad en la DB
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pending"
    )

    # FK al proyecto — si el proyecto se borra, la tarea también
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )

    # ID del usuario asignado — vive en el Auth Service, no es FK local
    # nullable porque una tarea puede existir sin estar asignada
    assigned_to: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relación inversa — desde una tarea puedes acceder a su proyecto
    project: Mapped["Project"] = relationship("Project", back_populates="tasks")