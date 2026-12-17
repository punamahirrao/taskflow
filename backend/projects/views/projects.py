from rest_framework import status
from rest_framework.generics import RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from projects.models import ProjectRole
from projects.serializers.owner import person_summary
from projects.permissions import ProjectRolePermission
from projects.serializers import ProjectSerializer
from projects.selectors import (
    get_visible_project,
    list_visible_projects,
    search_organization_projects,
)
from projects.services import set_default_project


class ProjectDirectoryView(APIView):
    """Discover organization project summaries without granting access to their work."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = search_organization_projects(
            request.user, request.query_params.get("q", "")
        )
        rows = []
        for project in projects:
            owner = next((m.user for m in project.directory_memberships if m.role.role_name == ProjectRole.OWNER), None)
            rows.append({
                "id": project.pk,
                "name": project.name,
                "description": project.description[:280],
                "status": project.status,
                "expected_start_date": project.expected_start_date,
                "end_date": project.end_date,
                "has_access": project.has_access,
                "is_assigned": any(m.user_id == request.user.pk for m in project.directory_memberships),
                "owner_details": person_summary(owner, request) if owner else None,
                "access_request_status": project.own_access_requests[0].status if project.own_access_requests else None,
            })
        return Response(rows)


class ProjectListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = list_visible_projects(request.user)
        serializer = ProjectSerializer(
            projects, many=True, context={"request": request}
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProjectSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        project = serializer.save()

        return Response(
            ProjectSerializer(project, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class DefaultProjectView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        project_id = request.data.get("project_id")
        if project_id is None:
            request.user.default_project = None
        else:
            project = get_visible_project(request.user, project_id)
            if project is None:
                return Response(
                    {"detail": "Project not found."}, status=status.HTTP_404_NOT_FOUND
                )
            request.user.default_project = project
        default_project_id = set_default_project(
            user=request.user, project=request.user.default_project
        )
        return Response({"default_project_id": default_project_id})


class ProjectDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, ProjectRolePermission]
    http_method_names = ["get", "patch", "delete", "options"]

    def get_queryset(self):
        return list_visible_projects(self.request.user)
