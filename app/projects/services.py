from django.db import transaction
from django.core.exceptions import ValidationError

from projects.models import ProjectMember
from tasks.models import Task


ACTIVE_TASK_STATUSES = [
    "todo",
    "in_progress",
    "blocked",
]

@transaction.atomic
def remove_project_member(project_id, member_id):
    """Remove the project member if member has not active tasks."""

    membership = ProjectMember.objects.select_for_update().get(
        project_id=project_id,
        pk=member_id,
    )

    user_id = membership.user_id

    active_tasks = Task.objects.filter(
        project_id=project_id,
        assigned_to_id=user_id,
        status__in=ACTIVE_TASK_STATUSES,
    )

    if active_tasks.exists():
        raise ValidationError(
            "User has active tasks in this project."
        )

    membership.delete()