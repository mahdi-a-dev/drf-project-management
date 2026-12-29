# Architecture

## Overview

The project is a Django REST Framework API backed by PostgreSQL. Its code is divided into domain-oriented Django applications. The HTTP layer is implemented with DRF views and serializers; permissions enforce resource access; service functions coordinate business operations that span multiple models.

```mermaid
flowchart TD
    Client[API client]
    URLs[core.urls]
    Views[DRF views]
    Permissions[Permission classes]
    Serializers[Serializers and validation]
    Services[Domain service functions]
    ORM[Django ORM]
    DB[(PostgreSQL)]

    Client --> URLs --> Views
    Views --> Permissions
    Views --> Serializers
    Views --> Services
    Serializers --> ORM
    Services --> ORM
    ORM --> DB
```

## Repository layout

```text
app/
├── accounts/       # registration, profile, password, token routes
├── workspaces/     # workspaces and workspace members
├── projects/       # projects and project members
├── tasks/          # task CRUD, assignment, and status transitions
├── common/         # shared serializer representations
└── core/           # settings, root URL configuration, ASGI/WSGI
```

`manage.py` is located inside `app/`.

## Application responsibilities

### `accounts`

Handles user registration, the authenticated user's profile, password changes, and URL integration with SimpleJWT token views. The serializers obtain the configured Django user model through `get_user_model()`.

### `workspaces`

Owns the workspace domain and workspace memberships. Workspace-level permissions distinguish the workspace owner from ordinary workspace members. The `ADMIN` workspace role is used to authorize project creation.

The `remove_workspace_member` service removes a workspace membership and the user's project memberships in that workspace in one database transaction. It refuses to remove a workspace member who still owns a project, and project-membership removal can also be blocked by active assigned tasks.

### `projects`

Owns projects and project memberships. Projects belong to a workspace and have a project owner. Project membership is restricted to users who are already members of the containing workspace.

The `remove_project_member` service protects active task assignments before removing a project membership.

### `tasks`

Owns tasks, assignment validation, object-level permissions, and status-transition rules. A task records its project, creator, assignee, status, due date, and timestamps.

Task status is changed through a dedicated endpoint rather than the general task-detail serializer.

### `common`

Contains shared serializer representations used to embed compact user, workspace, and project information in API responses.

### `core`

Contains shared Django settings, root URL routing, and the project's ASGI/WSGI entry points. Settings are split into `base.py`, `dev.py`, and `prod.py`.

## Request lifecycle

1. A request enters through the route configured in `core.urls`.
2. DRF resolves the view and performs authentication.
3. Permission classes check access at the endpoint or object level.
4. Serializers validate incoming data and represent outgoing data.
5. Views may call service functions for multi-model business operations.
6. Django ORM performs database reads and writes against PostgreSQL.

## Design principles

- Keep request parsing and HTTP response handling in views.
- Keep input validation and representation in serializers.
- Keep access decisions in permission classes and queryset restrictions.
- Use service functions when a domain operation affects multiple records or requires transaction boundaries.
- Keep task status transitions separate from general task-field updates.

## Implementation references

- [Root URL configuration](../app/core/urls.py)
- [Workspace views and services](../app/workspaces/views.py)
- [Project views and services](../app/projects/views.py)
- [Task views and permissions](../app/tasks/views.py)
