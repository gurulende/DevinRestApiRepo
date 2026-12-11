"""Streamlit UI for the Employee Management API.

Run the API first:  uvicorn app.main:app
Then start the UI: streamlit run streamlit_app.py
"""

from datetime import date

import httpx
import streamlit as st

DEFAULT_API_URL = "http://127.0.0.1:8000"
TIMEOUT = 10.0

st.set_page_config(page_title="Employee Management", layout="wide")
st.title("Employee Management")
st.caption("Streamlit UI for the FastAPI employee service")

api_url = st.sidebar.text_input("API base URL", value=DEFAULT_API_URL).rstrip("/")


def api(method: str, path: str, **kwargs) -> httpx.Response:
    return httpx.request(method, f"{api_url}{path}", timeout=TIMEOUT, **kwargs)


def fetch_employees() -> list:
    response = api("GET", "/employees")
    response.raise_for_status()
    return response.json()


def show_error(response: httpx.Response) -> None:
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    st.error(f"Error {response.status_code}: {detail}")


def employee_form(key: str, defaults: dict | None = None) -> dict | None:
    defaults = defaults or {}
    with st.form(key):
        name = st.text_input("Name", value=defaults.get("name", ""))
        email = st.text_input("Email", value=defaults.get("email", ""))
        department = st.text_input(
            "Department", value=defaults.get("department", "")
        )
        role = st.text_input("Role", value=defaults.get("role", ""))
        salary = st.number_input(
            "Salary", min_value=0.0, value=float(defaults.get("salary") or 0.0)
        )
        existing_hire = defaults.get("hire_date")
        set_hire_date = st.checkbox("Set hire date", value=bool(existing_hire))
        hire_date = None
        if set_hire_date:
            initial = (
                date.fromisoformat(existing_hire) if existing_hire else date.today()
            )
            hire_date = st.date_input("Hire date", value=initial)
        submitted = st.form_submit_button("Submit")

    if not submitted:
        return None
    payload = {
        "name": name,
        "email": email,
        "department": department,
        "role": role,
        "salary": salary,
    }
    if hire_date is not None:
        payload["hire_date"] = hire_date.isoformat()
    return payload


try:
    api("GET", "/")
except httpx.HTTPError:
    st.error(
        f"Cannot reach the API at `{api_url}`. "
        "Start it with `uvicorn app.main:app`."
    )
    st.stop()

tab_list, tab_add, tab_update, tab_delete = st.tabs(
    ["Employees", "Add", "Update", "Delete"]
)

with tab_list:
    if st.button("Refresh"):
        st.rerun()
    try:
        employees = fetch_employees()
    except httpx.HTTPError as exc:
        show_error(exc.response) if exc.response else st.error(str(exc))
        employees = []
    if employees:
        st.dataframe(employees, use_container_width=True, hide_index=True)
        employee_id = st.number_input(
            "View employee by ID", min_value=1, step=1, value=None
        )
        if employee_id:
            response = api("GET", f"/employees/{employee_id}")
            if response.status_code == 200:
                st.json(response.json())
            else:
                show_error(response)
    else:
        st.info("No employees yet. Add one in the Add tab.")

with tab_add:
    st.subheader("Add an employee")
    payload = employee_form("add_form")
    if payload is not None:
        response = api("POST", "/employees", json=payload)
        if response.status_code == 201:
            st.success(f"Employee created with ID {response.json()['id']}")
            st.json(response.json())
        else:
            show_error(response)

with tab_update:
    st.subheader("Update an employee")
    employees = fetch_employees()
    if not employees:
        st.info("No employees to update.")
    else:
        options = {e["id"]: f"{e['id']} — {e['name']}" for e in employees}
        selected = st.selectbox(
            "Select employee",
            options=list(options),
            format_func=lambda i: options[i],
        )
        response = api("GET", f"/employees/{selected}")
        if response.status_code != 200:
            show_error(response)
        else:
            payload = employee_form("update_form", defaults=response.json())
            if payload is not None:
                response = api("PATCH", f"/employees/{selected}", json=payload)
                if response.status_code == 200:
                    st.success("Employee updated")
                    st.json(response.json())
                else:
                    show_error(response)

with tab_delete:
    st.subheader("Delete an employee")
    employees = fetch_employees()
    if not employees:
        st.info("No employees to delete.")
    else:
        options = {e["id"]: f"{e['id']} — {e['name']}" for e in employees}
        selected = st.selectbox(
            "Select employee",
            options=list(options),
            format_func=lambda i: options[i],
            key="delete_select",
        )
        if st.button("Delete", type="primary"):
            response = api("DELETE", f"/employees/{selected}")
            if response.status_code == 204:
                st.success(f"Employee {selected} deleted")
            else:
                show_error(response)
