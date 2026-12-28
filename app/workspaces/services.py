from django.db import transaction

from workspaces.models import WorkspaceMember
from projects.models import Project, ProjectMember
from django.core.exceptions import ValidationError

@transaction.atomic
def remove_workspace_member(workspace_id, member_id):
    """
    Remove membership of workspaces projects after removing workspace member.
    """
    membership = (
        WorkspaceMember.objects
        .select_for_update()
        .select_related("workspace", "user")
        .get(
            pk=member_id,
            workspace_id=workspace_id,
        )
    )

    user_id = membership.user_id

    # Check whether this member owns any projects.
    owns_projects = Project.objects.filter(
        workspace_id=workspace_id,
        owner_id=user_id,
    ).exists()

    if owns_projects:
        raise ValidationError(
            "Transfer project ownership before removing this member."
        )

    # Remove the member from all projects in this workspace.
    ProjectMember.objects.filter(
        project__workspace_id=workspace_id,
        user_id=user_id,
    ).delete()

    # Finally remove workspace membership.
    membership.delete()