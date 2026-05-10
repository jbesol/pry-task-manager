from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class NotFoundError(Exception):
    """Se lanza cuando un recurso no existe en la DB."""
    def __init__(self, resource: str, id: int):
        self.message = f"{resource} con id {id} no encontrado"
        super().__init__(self.message)


class ForbiddenError(Exception):
    """Se lanza cuando el usuario no tiene permiso para realizar la acción."""
    def __init__(self, message: str = "No tienes permiso para realizar esta acción"):
        self.message = message
        super().__init__(self.message)


class ConflictError(Exception):
    """Se lanza cuando hay un conflicto — por ejemplo un recurso duplicado."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


# --- Handlers — convierten las excepciones en respuestas HTTP ---
# En lugar de manejar excepciones en cada endpoint con try/catch,
# registramos estos handlers en main.py y FastAPI los ejecuta automáticamente

async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=404,
        content={"detail": exc.message}
    )


async def forbidden_handler(request: Request, exc: ForbiddenError):
    return JSONResponse(
        status_code=403,
        content={"detail": exc.message}
    )


async def conflict_handler(request: Request, exc: ConflictError):
    return JSONResponse(
        status_code=409,
        content={"detail": exc.message}
    )