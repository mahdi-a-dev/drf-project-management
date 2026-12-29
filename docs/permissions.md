# Permission policy

This document describes the role and object-access rules implemented by the API, together with the agreed task-status policy that still needs to be synchronized with the current `main` branch.

## Roles

- **Workspace Owner**: owns the workspace.
- **Workspace Admin**: a workspace member with the `ADMIN` role. This role is allowed to create projects in the workspace. Creating a project makes the requesting admin its initial Project Owner.
- **Workspace Member**: belongs to a workspace.
- **Project Owner**: owns an individual project. The project owner is the workspace owner or an eligible workspace admin.
- **Project Member**: a workspace member added to a particular project.

Workspace Owner and Project Owner are treated as project managers by task permissions.

## Workspace permissions

| Operation | Workspace Owner | Workspace Member | Other authenticated user |
| --- | --- | --- | --- |
| List own/accessible workspaces | Yes | Yes, for memberships | Only workspaces owned by or joined by that user are returned |
| Create workspace | Yes | Yes | Yes |
| Retrieve workspace detail | Yes | Yes | No |
| Update/delete workspace | Yes | No | No |
| List workspace members | Yes | Yes | No |
| Add/update/delete workspace members | Yes | No | No |

Workspace creation is available to authenticated users; the creator becomes the workspace owner.

## Project permissions

| Operation | Workspace Owner | Workspace Admin | Project Owner | Workspace Member / Project Member |
| --- | --- | --- | --- | --- |
| Global project list (`GET /api/projects/`) | Projects in owned workspaces | Projects the user owns or is a project member of | Own projects | Projects the user is a member of |
| List projects through a workspace (`GET /api/projects/workspaces/{workspace_id}/projects/`) | Yes | Yes | Yes, if still a workspace member | Yes, if a workspace member |
| Create a project in a workspace | Yes | Yes | Not applicable | No |
| Retrieve project detail | Yes | Yes, as workspace member | Yes | Yes, as workspace member |
| Update/delete project | Yes | Only if also the project owner | Yes | No |
| List project members | Yes | Yes, as workspace member | Yes | Yes, as workspace member |
| Add/delete project members | Yes | Only if also the project owner | Yes | No |

Project creation is allowed for the workspace owner or a workspace `ADMIN`. The requesting user is set as the initial project owner. For project updates and project-member mutations, the current permission helper allows the workspace owner or the project owner.

## Task permissions

### Task collection inside a project

A workspace owner, project owner, or project member can access the project's task collection. Project members can **read all tasks in that project** to support collaboration; they do not have to be the assignee to view a task.

The project task collection endpoint also supports task creation. Assignment validation applies:

- A Project Member can create a task only when assigning it to themselves.
- A Workspace Owner or Project Owner can assign a task to themselves or to a project member.

### Task detail

| Operation | Workspace Owner / Project Owner | Project Member |
| --- | --- | --- |
| Retrieve any task in the project | Yes | Yes |
| Update task fields | Yes | Only when `created_by` and `assigned_to` are both the requesting member |
| Change status through the detail endpoint | No; status is read-only here | No; status is read-only here |

Task status is handled by its dedicated endpoint. General task updates exclude `status` from writable serializer fields.

### Task status

Agreed business rule:

- Workspace Owner and Project Owner can change the status of any task in the project.
- Project Member can change status only when **they created the task and the task is assigned to them** (`created_by_id == request.user.pk` and `assigned_to_id == request.user.pk`).

## Implementation references

- [Workspace permissions](../app/workspaces/permissions.py)
- [Project permissions](../app/projects/permissions.py)
- [Task permissions](../app/tasks/permissions.py)
- [Task views and querysets](../app/tasks/views.py)
