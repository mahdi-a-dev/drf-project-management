# DRF Project Management API

A RESTful project-management API built with Django REST Framework and PostgreSQL. It provides user authentication, workspaces, workspace membership, projects, project membership, and task management with role-based and object-level permissions.

## Features

- User registration, profile retrieval/update, and password change
- JWT authentication with SimpleJWT
- Refresh-token blacklisting
- Workspaces with owners and members
- Workspace-level roles, including the `ADMIN` role used for project creation
- Projects owned by a workspace owner or an eligible workspace admin
- Project members drawn from the workspace's members
- Tasks with creator, assignee, status, due date, and controlled status transitions
- Object-level access checks for workspace, project, and task resources
- OpenAPI schema, Swagger UI, and Redoc
- Docker Compose setup for local development

## Tech stack

- Python 3.14
- Django 6.1
- Django REST Framework
- PostgreSQL 17
- SimpleJWT
- drf-spectacular and drf-spectacular-sidecar
- Ruff

## Documentation

| Document | Description |
| --- | --- |
| [Architecture](docs/architecture.md) | Application structure and component responsibilities |
| [Database](docs/database.md) | Main entities, relationships, and data-integrity rules |
| [Permissions](docs/permissions.md) | Workspace, project, and task access rules |
| [Workflows](docs/workflows.md) | Common business workflows and lifecycle rules |

## Quick start with Docker Compose

1. Create your environment file:

   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and set a strong `SECRET_KEY` and a database password.

3. Build and start the services:

   ```bash
   docker compose up --build -d
   ```

4. Apply database migrations:

   ```bash
   docker compose exec web python manage.py migrate
   ```

5. (Optional) Create an administrator account:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```
   
## Run locally without Docker

You need a running PostgreSQL instance. Create a virtual environment and install the project dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update the PostgreSQL settings in `.env`. For a database running on your host machine, use an appropriate host such as `localhost` rather than the Compose service name `db`.

Run Django from the directory containing `manage.py`:

```bash
cd app
python manage.py migrate
python manage.py runserver
```

## API documentation interfaces

When the development server is running:

- Swagger UI: `http://localhost:8000/api/docs/`
- Redoc: `http://localhost:8000/api/redoc/`
- OpenAPI schema: `http://localhost:8000/api/schema/`

## Run tests and lint

From the `app/` directory:

```bash
python manage.py test
```

From the repository root:

```bash
ruff check .
ruff format --check .
```


## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).