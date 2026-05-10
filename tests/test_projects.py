import pytest

pytestmark = pytest.mark.asyncio


async def test_create_project_success(client):
    response = await client.post("/api/v1/projects", json={
        "title": "Proyecto de prueba",
        "description": "Descripción del proyecto"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Proyecto de prueba"
    assert data["owner_id"] == 1  # el id del MOCK_USER


async def test_create_project_without_description(client):
    # La descripción es opcional — debe funcionar sin ella
    response = await client.post("/api/v1/projects", json={
        "title": "Proyecto sin descripción"
    })
    assert response.status_code == 201
    assert response.json()["description"] is None


async def test_list_projects_empty(client):
    response = await client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["page"] == 1


async def test_list_projects_with_data(client):
    # Creamos dos proyectos y verificamos que aparecen en la lista
    await client.post("/api/v1/projects", json={"title": "Proyecto 1"})
    await client.post("/api/v1/projects", json={"title": "Proyecto 2"})

    response = await client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


async def test_list_projects_pagination(client):
    # Creamos 3 proyectos y pedimos page_size=2
    for i in range(3):
        await client.post("/api/v1/projects", json={"title": f"Proyecto {i}"})

    response = await client.get("/api/v1/projects?page=1&page_size=2")
    assert response.status_code == 200
    data = response.json()
    # Solo deben aparecer 2 aunque haya 3
    assert len(data["items"]) == 2
    assert data["total"] == 3


async def test_get_project_success(client):
    created = await client.post("/api/v1/projects", json={"title": "Mi proyecto"})
    project_id = created.json()["id"]

    response = await client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Mi proyecto"


async def test_get_project_not_found(client):
    response = await client.get("/api/v1/projects/999")
    assert response.status_code == 404


async def test_update_project_success(client):
    created = await client.post("/api/v1/projects", json={"title": "Título original"})
    project_id = created.json()["id"]

    response = await client.patch(f"/api/v1/projects/{project_id}", json={
        "title": "Título actualizado"
    })
    assert response.status_code == 200
    assert response.json()["title"] == "Título actualizado"


async def test_update_project_partial(client):
    # PATCH solo actualiza los campos enviados — la descripción no debe cambiar
    created = await client.post("/api/v1/projects", json={
        "title": "Título original",
        "description": "Descripción original"
    })
    project_id = created.json()["id"]

    response = await client.patch(f"/api/v1/projects/{project_id}", json={
        "title": "Título nuevo"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Título nuevo"
    # La descripción no se tocó
    assert data["description"] == "Descripción original"


async def test_delete_project_success(client):
    created = await client.post("/api/v1/projects", json={"title": "A eliminar"})
    project_id = created.json()["id"]

    response = await client.delete(f"/api/v1/projects/{project_id}")
    assert response.status_code == 204

    # Verificamos que ya no existe
    get_response = await client.get(f"/api/v1/projects/{project_id}")
    assert get_response.status_code == 404


async def test_delete_project_not_found(client):
    response = await client.delete("/api/v1/projects/999")
    assert response.status_code == 404