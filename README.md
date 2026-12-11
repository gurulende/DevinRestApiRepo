# DevinRestApiRepo

A simple CRUD REST API for employee management built with FastAPI and Pydantic.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Interactive API documentation (Swagger UI) is available at http://127.0.0.1:8000/docs.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/employees` | Add an employee |
| GET | `/employees` | List all employees |
| GET | `/employees/{id}` | Retrieve employee details |
| PUT | `/employees/{id}` | Replace an employee |
| PATCH | `/employees/{id}` | Update employee information |
| DELETE | `/employees/{id}` | Delete an employee |

## Run the Streamlit UI

With the API running:

```bash
streamlit run streamlit_app.py
```

The UI is available at http://localhost:8501 and supports listing, adding, updating, and deleting employees.

## Run the tests

```bash
pytest tests/ -v
```
