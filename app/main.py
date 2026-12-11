from itertools import count
from typing import Dict, List

from fastapi import FastAPI, HTTPException, status

from .models import Employee, EmployeeCreate, EmployeeUpdate

app = FastAPI(
    title="Employee Management API",
    description="A simple CRUD REST API for managing employees.",
    version="1.0.0",
)

_employees: Dict[int, Employee] = {}
_id_counter = count(1)


def reset_store() -> None:
    global _id_counter
    _employees.clear()
    _id_counter = count(1)


def _get_or_404(employee_id: int) -> Employee:
    employee = _employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee {employee_id} not found",
        )
    return employee


@app.get("/")
def read_root() -> Dict[str, str]:
    return {"message": "Employee Management API", "docs": "/docs"}


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(employee: EmployeeCreate) -> Employee:
    emp = Employee(id=next(_id_counter), **employee.model_dump())
    _employees[emp.id] = emp
    return emp


@app.get("/employees", response_model=List[Employee])
def list_employees() -> List[Employee]:
    return list(_employees.values())


@app.get("/employees/{employee_id}", response_model=Employee)
def get_employee(employee_id: int) -> Employee:
    return _get_or_404(employee_id)


@app.put("/employees/{employee_id}", response_model=Employee)
def replace_employee(employee_id: int, employee: EmployeeCreate) -> Employee:
    _get_or_404(employee_id)
    emp = Employee(id=employee_id, **employee.model_dump())
    _employees[employee_id] = emp
    return emp


@app.patch("/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, update: EmployeeUpdate) -> Employee:
    existing = _get_or_404(employee_id)
    updated = existing.model_copy(update=update.model_dump(exclude_unset=True))
    _employees[employee_id] = updated
    return updated


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int) -> None:
    _get_or_404(employee_id)
    del _employees[employee_id]
