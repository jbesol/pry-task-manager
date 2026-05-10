from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.projects import router as projects_router
from app.api.v1.task import router as tasks_router
from app.core.exceptions import (
    NotFoundError,
    ForbiddenError,
    ConflictError,
    not_found_handler,
    forbidden_handler,
    conflict_handler,
)

app = FastAPI(
    title="Task Manager",
    version="1.0.0",
    description="API de gestión de proyectos y tareas",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registramos los handlers de excepciones — a partir de aquí cualquier
# NotFoundError lanzado en cualquier parte de la app se convierte en 404
# sin necesidad de try/catch en cada endpoint
app.add_exception_handler(NotFoundError, not_found_handler)
app.add_exception_handler(ForbiddenError, forbidden_handler)
app.add_exception_handler(ConflictError, conflict_handler)

app.include_router(projects_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}