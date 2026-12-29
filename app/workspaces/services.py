from django.db import transaction

from projects.services import remove_project_member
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
        .select_related("user")
        .get(
            pk=member_id,
            workspace_id=workspace_id,
        )
    )

    user_id = membership.user_id

    # Check whether this member owns any projects.
    if Project.objects.filter(
        workspace_id=workspace_id,
        owner_id=user_id,
    ).exists():
        raise ValidationError(
            "Transfer project ownership before removing this member."
        )

    # Find all project memberships
    project_ids = ProjectMember.objects.filter(
        project__workspace_id=workspace_id,
        user_id=user_id,
    ).values_list("project_id", "pk")

    # Remove membership from every project
    for project_id, member_id in project_ids:
        remove_project_member(
            project_id=project_id,
            member_id=member_id,
        )

    # Finally remove workspace membership
    membership.delete()