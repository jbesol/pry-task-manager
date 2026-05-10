from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class ProjectMember(Base):
    __tablename__ = "project_members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )

    # ID del usuario miembro — vive en el Auth Service
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)

    # Rol del miembro en el proyecto — owner o member
    # El owner puede eliminar el proyecto, un member solo puede ver y editar tareas
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="member")

    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relación inversa hacia el proyecto
    project: Mapped["Project"] = relationship("Project", back_populates="members")

    # Restricción única — un usuario no puede ser miembro del mismo proyecto dos veces
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_member"),
    )