import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_store


@pytest.fixture(autouse=True)
def clean_store():
    reset_store()


@pytest.fixture
def client():
    return TestClient(app)


VALID_EMPLOYEE = {
    "name": "Alice Smith",
    "email": "alice@example.com",
    "department": "Engineering",
    "role": "Software Engineer",
    "salary": 95000.0,
    "hire_date": "2024-01-15",
}


def create_employee(client, **overrides):
    payload = {**VALID_EMPLOYEE, **overrides}
    return client.post("/employees", json=payload)


def test_create_employee(client):
    response = create_employee(client)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Alice Smith"
    assert data["email"] == "alice@example.com"
    assert data["department"] == "Engineering"
    assert data["role"] == "Software Engineer"
    assert data["salary"] == 95000.0
    assert data["hire_date"] == "2024-01-15"


def test_create_employee_without_hire_date(client):
    payload = {k: v for k, v in VALID_EMPLOYEE.items() if k != "hire_date"}
    response = client.post("/employees", json=payload)
    assert response.status_code == 201
    assert response.json()["hire_date"] is None


def test_create_employee_missing_field(client):
    payload = {k: v for k, v in VALID_EMPLOYEE.items() if k != "name"}
    response = client.post("/employees", json=payload)
    assert response.status_code == 422


def test_create_employee_invalid_email(client):
    response = create_employee(client, email="not-an-email")
    assert response.status_code == 422


def test_create_employee_negative_salary(client):
    response = create_employee(client, salary=-100)
    assert response.status_code == 422


def test_create_employee_empty_name(client):
    response = create_employee(client, name="")
    assert response.status_code == 422


def test_list_employees_empty(client):
    response = client.get("/employees")
    assert response.status_code == 200
    assert response.json() == []


def test_list_employees(client):
    create_employee(client)
    create_employee(client, name="Bob Jones", email="bob@example.com")
    response = client.get("/employees")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "Alice Smith"
    assert data[1]["name"] == "Bob Jones"


def test_get_employee(client):
    created = create_employee(client).json()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_employee_not_found(client):
    response = client.get("/employees/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Employee 999 not found"


def test_replace_employee(client):
    created = create_employee(client).json()
    new_data = {**VALID_EMPLOYEE, "name": "Alice Updated", "salary": 110000.0}
    response = client.put(f"/employees/{created['id']}", json=new_data)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created["id"]
    assert data["name"] == "Alice Updated"
    assert data["salary"] == 110000.0


def test_replace_employee_not_found(client):
    response = client.put("/employees/999", json=VALID_EMPLOYEE)
    assert response.status_code == 404


def test_update_employee_partial(client):
    created = create_employee(client).json()
    response = client.patch(
        f"/employees/{created['id']}", json={"role": "Senior Engineer"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "Senior Engineer"
    assert data["name"] == "Alice Smith"


def test_update_employee_not_found(client):
    response = client.patch("/employees/999", json={"role": "Manager"})
    assert response.status_code == 404


def test_update_employee_invalid_email(client):
    created = create_employee(client).json()
    response = client.patch(
        f"/employees/{created['id']}", json={"email": "bad-email"}
    )
    assert response.status_code == 422


def test_delete_employee(client):
    created = create_employee(client).json()
    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found(client):
    response = client.delete("/employees/999")
    assert response.status_code == 404


def test_api_documentation_available(client):
    assert client.get("/docs").status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    assert "/employees" in openapi.json()["paths"]
