# Business workflows

This document describes the main user journeys supported by the API.

## 1. Register and authenticate

1. Create an account with `POST /api/accounts/register/`.
2. Obtain an access/refresh token pair with `POST /api/accounts/token/`.
3. Send the access token as `Authorization: Bearer <access-token>` on protected requests.
4. Use `POST /api/accounts/token/refresh/` when the access token expires.
5. Use `POST /api/accounts/token/blacklist/` to blacklist a refresh token when signing out.

## 2. Create a workspace

1. An authenticated user sends `POST /api/workspaces/` with `title` and optional `description`.
2. The API sets the requester as the workspace owner.
3. The owner can add members through `POST /api/workspaces/{workspace_id}/members/` and assign a workspace role.

Workspace members can retrieve the workspace and view its membership list, but only the workspace owner can update or delete the workspace and manage memberships.

## 3. Create a project

1. The workspace owner or a workspace member with the `ADMIN` role sends `POST /api/projects/workspaces/{workspace_id}/projects/`.
2. The API sets the requester as the initial project owner.
3. The project is created inside the selected workspace.
4. The workspace owner or project owner can add project members through `POST /api/projects/{project_id}/members/`.
5. A selected project member must already be a member of the containing workspace.

A workspace `ADMIN` is allowed to create projects, but project-member management is governed by the workspace-owner/project-owner permission check.

## 4. Create and assign tasks

1. An authorized project participant sends `POST /api/tasks/projects/{project_id}/`.
2. The API records the requester as `created_by` and takes the project from the URL.
3. The request supplies `assigned_id` to identify the assignee.
4. A Project Member can assign only to themselves.
5. A Workspace Owner or Project Owner can assign to themselves or to a member of the project.
6. The initial status is `todo` unless the model default is changed.

## 5. Collaborate on tasks

All members of a project can retrieve all tasks in that project. This is intentional: project members need visibility into one another's work for collaboration.

Visibility does not grant unrestricted editing:

- Workspace Owner and Project Owner can update task details across the project.
- A Project Member can update task details only when they created the task and it is assigned to them.
- Task status is changed through a separate endpoint with its own permission check.

The agreed status policy for Project Members is also limited to tasks they both created and assigned to themselves. See the code-alignment note in [Permissions](permissions.md).

## 6. Change task status

The current transition graph is:

```mermaid
stateDiagram-v2
    [*] --> todo
    todo --> in_progress
    todo --> canceled
    in_progress --> blocked
    in_progress --> done
    in_progress --> canceled
    blocked --> in_progress
    blocked --> canceled
    done --> [*]
    canceled --> [*]
```

`done` and `canceled` are terminal states. The service also accepts a request that leaves the status unchanged.

## 7. Remove a project member

1. A workspace owner or project owner requests deletion of a project membership.
2. The service locks the membership row inside a database transaction.
3. It checks whether the user has tasks assigned to them in `todo`, `in_progress`, or `blocked`.
4. If any such task exists, removal is rejected with a validation error.
5. Otherwise, the project membership is deleted.

The current service does not treat `done` and `canceled` tasks as active for this check.

## 8. Remove a workspace member

1. The workspace owner requests deletion of a workspace membership.
2. The service checks whether that user owns any project in the workspace. If so, ownership must be transferred first.
3. The service finds the user's project memberships in that workspace and removes each one using the project-member removal service.
4. If any membership cannot be removed because of active assigned tasks, the transaction is rolled back.
5. If all related project memberships are removed successfully, the workspace membership is deleted.

This operation is atomic: a failed related removal should not leave only part of the membership cleanup applied.
