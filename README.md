# Task Manager API

API REST de gestión de proyectos y tareas construida con FastAPI y PostgreSQL.
Delega la autenticación al Auth Service mediante comunicación entre microservicios.

## Tecnologías

- **FastAPI** — framework web async
- **PostgreSQL** — base de datos principal
- **SQLAlchemy 2.0** — ORM con soporte async y Repository Pattern
- **Alembic** — migraciones de base de datos
- **httpx** — cliente HTTP async para comunicación con Auth Service
- **pytest** — tests automatizados

## Arquitectura
app/
├── api/v1/          # Endpoints HTTP
├── core/            # Configuración, dependencias y excepciones centralizadas
├── db/              # Conexión a PostgreSQL
├── models/          # Modelos SQLAlchemy (tablas)
├── repositories/    # Capa de acceso a datos (Repository Pattern)
├── schemas/         # DTOs Pydantic (validación entrada/salida)
└── services/        # Lógica de negocio

## Repository Pattern

La arquitectura separa responsabilidades en capas estrictas:
Endpoint → Service → Repository → Base de datos

El servicio no conoce SQLAlchemy directamente — solo le pide datos al repositorio.
Si mañana cambias de PostgreSQL a MongoDB, solo cambias el repositorio.
El servicio y los endpoints no se tocan.

## Decisiones técnicas

**Autenticación delegada**
Este servicio no maneja JWT ni contraseñas. Cada request protegido consulta
al Auth Service para validar el token. Si el Auth Service no está disponible,
retorna 503 — honesto con el cliente sobre qué falló.

**Paginación en todos los listados**
Ningún endpoint devuelve todos los registros de una vez. Todos los listados
reciben `page` y `page_size` y retornan `total` para que el cliente
pueda calcular el número de páginas.

**PATCH en lugar de PUT**
Los endpoints de actualización usan PATCH — solo actualizas los campos
que envías. PUT reemplazaría el objeto completo, forzando al cliente
a enviar todos los campos aunque solo quiera cambiar uno.

**Manejo centralizado de errores**
En lugar de try/catch en cada endpoint, los servicios lanzan excepciones
propias (NotFoundError, ForbiddenError, ConflictError) y handlers
registrados en main.py las convierten automáticamente en respuestas HTTP.

**URLs anidadas para tareas**
Las tareas viven dentro de proyectos — la URL lo refleja:
`/api/v1/projects/{project_id}/tasks`. Esto es REST semántico.

## Endpoints

### Proyectos
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/projects` | Crear proyecto |
| GET | `/api/v1/projects` | Listar proyectos (paginado) |
| GET | `/api/v1/projects/{id}` | Obtener proyecto |
| PATCH | `/api/v1/projects/{id}` | Actualizar proyecto |
| DELETE | `/api/v1/projects/{id}` | Eliminar proyecto |
| POST | `/api/v1/projects/{id}/members/{user_id}` | Agregar miembro |

### Tareas
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/projects/{id}/tasks` | Crear tarea |
| GET | `/api/v1/projects/{id}/tasks` | Listar tareas (paginado, filtrable) |
| PATCH | `/api/v1/projects/{id}/tasks/{task_id}` | Actualizar tarea |
| DELETE | `/api/v1/projects/{id}/tasks/{task_id}` | Eliminar tarea |

### Filtros disponibles en GET /tasks
- `status` — `pending`, `in_progress`, `done`
- `assigned_to` — ID del usuario asignado
- `page` y `page_size` — paginación

## Requisitos

- Docker Desktop
- Python 3.11+
- [Auth Service](https://github.com/jbesol/auth-service) corriendo en puerto 8000

## Correr el proyecto

```bash
# 1. Clonar el repositorio
git clone https://github.com/jbesol/task-manager
cd task-manager

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env

# 5. Levantar PostgreSQL
docker compose up -d

# 6. Aplicar migraciones
alembic upgrade head

# 7. Correr la app
uvicorn app.main:app --reload --port 8001
```

Documentación interactiva en `http://localhost:8001/docs`

## Tests

```bash
pytest tests/ -v
```

## Variables de entorno

```env
DATABASE_URL=postgresql+asyncpg://task_user:task_password@localhost:5433/task_db
AUTH_SERVICE_URL=http://localhost:8000
APP_ENV=development
```