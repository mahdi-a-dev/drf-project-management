# Database model overview

The application uses Django's configured user model and PostgreSQL. The diagram below shows the main domain relationships exposed by the models and serializers.

```mermaid
erDiagram
    USER ||--o{ WORKSPACE : owns
    USER ||--o{ WORKSPACE_MEMBER : joins
    WORKSPACE ||--o{ WORKSPACE_MEMBER : contains
    WORKSPACE ||--o{ PROJECT : contains
    USER ||--o{ PROJECT : owns
    PROJECT ||--o{ PROJECT_MEMBER : contains
    USER ||--o{ PROJECT_MEMBER : joins
    PROJECT ||--o{ TASK : contains
    USER ||--o{ TASK : creates
    USER ||--o{ TASK : receives
```

## Entities

### User

The project uses `get_user_model()` instead of hard-coding a user class in serializers and task models. User information is exposed through shared summary serializers and the account endpoints.

### Workspace

A workspace has an owner and contains workspace members and projects. The API exposes the following workspace fields:

- `id`
- `title`
- `description`
- `owner`
- `created_at`

The workspace owner is set from the authenticated user when a workspace is created; clients do not choose the owner in the workspace create payload.

### WorkspaceMember

A workspace membership associates a user with a workspace and stores a role. The API exposes:

- `id`
- `workspace`
- `user`
- `role`
- `joined_at`

The `ADMIN` role is explicitly used by project-creation validation. Other role choices are defined by the model.

### Project

A project belongs to a workspace and has an owner. The API exposes:

- `id`
- `title`
- `description`
- `workspace`
- `owner`
- `created_at`
- `updated_at`

The project owner must be the workspace owner or a workspace member with the `ADMIN` role when the owner is assigned through the project serializer.

### ProjectMember

A project membership associates a user with a project and exposes:

- `id`
- `project`
- `user`
- `joined_at`

The project-member serializer requires the selected user to belong to the project's workspace. It also rejects the workspace owner, the project owner, and an existing project member.

### Task

A task belongs to one project and records who created it and who is assigned to it.

| Field | Meaning |
| --- | --- |
| `id` | Primary key |
| `project` | Containing project |
| `title` | Task title, maximum 200 characters |
| `description` | Optional description, maximum 500 characters |
| `created_by` | User who created the task |
| `assigned_to` | User responsible for the task |
| `status` | Current task status |
| `due_date` | Optional due date |
| `created_at` | Creation timestamp |
| `updated_at` | Last-update timestamp |

The task model uses `CASCADE` when its project is deleted and `PROTECT` for its creator and assignee references. This prevents deletion of a referenced user while tasks still point to that user.

## Task statuses

The current status choices are:

- `todo`
- `in_progress`
- `blocked`
- `done`
- `canceled`

Allowed transitions are documented in [Workflows](workflows.md).