import pytest

pytestmark = pytest.mark.asyncio


async def create_project(client, title="Proyecto de prueba"):
    # Helper — evita repetir la creación de proyecto en cada test
    response = await client.post("/api/v1/projects", json={"title": title})
    return response.json()["id"]


async def test_create_task_success(client):
    project_id = await create_project(client)

    response = await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Tarea de prueba",
        "status": "pending"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Tarea de prueba"
    assert data["status"] == "pending"
    assert data["project_id"] == project_id


async def test_create_task_invalid_status(client):
    # El Enum rechaza valores inválidos — debe retornar 422
    project_id = await create_project(client)

    response = await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Tarea",
        "status": "invalido"
    })
    assert response.status_code == 422


async def test_list_tasks_empty(client):
    project_id = await create_project(client)

    response = await client.get(f"/api/v1/projects/{project_id}/tasks")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


async def test_list_tasks_with_status_filter(client):
    project_id = await create_project(client)

    # Creamos tareas con distintos estados
    await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Tarea pendiente", "status": "pending"
    })
    await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Tarea en progreso", "status": "in_progress"
    })

    # Filtramos solo las pendientes
    response = await client.get(
        f"/api/v1/projects/{project_id}/tasks?status=pending"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "pending"


async def test_update_task_status(client):
    project_id = await create_project(client)

    created = await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Tarea", "status": "pending"
    })
    task_id = created.json()["id"]

    response = await client.patch(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        json={"status": "in_progress"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


async def test_update_task_not_found(client):
    project_id = await create_project(client)

    response = await client.patch(
        f"/api/v1/projects/{project_id}/tasks/999",
        json={"status": "done"}
    )
    assert response.status_code == 404


async def test_delete_task_success(client):
    project_id = await create_project(client)

    created = await client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "A eliminar", "status": "pending"
    })
    task_id = created.json()["id"]

    response = await client.delete(
        f"/api/v1/projects/{project_id}/tasks/{task_id}"
    )
    assert response.status_code == 204


async def test_task_not_found_in_wrong_project(client):
    # Una tarea no debe ser accesible desde un proyecto que no le pertenece
    project1_id = await create_project(client, "Proyecto 1")
    project2_id = await create_project(client, "Proyecto 2")

    created = await client.post(f"/api/v1/projects/{project1_id}/tasks", json={
        "title": "Tarea del proyecto 1", "status": "pending"
    })
    task_id = created.json()["id"]

    # Intentar acceder a la tarea desde el proyecto 2
    response = await client.patch(
        f"/api/v1/projects/{project2_id}/tasks/{task_id}",
        json={"status": "done"}
    )
    assert response.status_code == 404