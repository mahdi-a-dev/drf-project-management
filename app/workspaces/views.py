from django.db.models import Q
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated

from workspaces.models import Workspace, WorkspaceMember
from workspaces.permissions import CanAccessWorkspaceMember, IsWorkspaceOwnerOrMember
from workspaces.serializers import WorkspaceMemberSerializer, WorkspaceSerializer
from workspaces.services import remove_workspace_member
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError


class WorkspaceListCreateAPIView(ListCreateAPIView):
    """Workspace list create view"""

    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        return (
            Workspace.objects.filter(Q(owner=user) | Q(members__user=user))
            .distinct()
            .select_related("owner")
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class WorkspaceDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Workspace detail view"""

    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated, IsWorkspaceOwnerOrMember]

    def get_queryset(self):
        user = self.request.user

        return (
            Workspace.objects.filter(Q(owner=user) | Q(members__user=user))
            .distinct()
            .select_related("owner")
        )


class WorkspaceMemberListCreateAPIView(ListCreateAPIView):
    """Workspace member list create view"""

    serializer_class = WorkspaceMemberSerializer
    permission_classes = [IsAuthenticated, CanAccessWorkspaceMember]

    def get_queryset(self):
        return WorkspaceMember.objects.filter(
            workspace_id=self.kwargs["workspace_id"]
        ).select_related("workspace", "workspace__owner", "user")

    def perform_create(self, serializer):
        serializer.save(workspace_id=self.kwargs["workspace_id"])


class WorkspaceMemberDetailAPIView(RetrieveUpdateDestroyAPIView):
    """Workspace member detail view"""

    serializer_class = WorkspaceMemberSerializer
    permission_classes = [IsAuthenticated, IsWorkspaceOwnerOrMember]
    lookup_field = "id"
    lookup_url_kwarg = "member_id"

    def get_queryset(self):
        return WorkspaceMember.objects.filter(
            workspace_id=self.kwargs["workspace_id"]
        ).select_related("workspace", "workspace__owner", "user")

    def perform_destroy(self, instance):
        """
        Removing a member from a workspace should result in the
        removal of their membership in the projects contained
        within that workspace.
        """
        try:
            remove_workspace_member(
                workspace_id=instance.workspace_id,
                member_id=instance.pk,
            )

        except DjangoValidationError as exc:
            raise DRFValidationError({
                "detail": str(exc)
            })
