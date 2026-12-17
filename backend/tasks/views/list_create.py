from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.pagination import StandardResultsPagination
from projects.access import (
    WRITE_TASK_ROLES,
    get_role,
    visible_projects,
)
from tasks.permissions import NO_WRITE_PERMISSION
from tasks.serializers import TaskSerializer
from tasks.services.tasks import create_task
from tasks.services.workflows import ensure_default_columns_for_projects
from tasks.selectors import (
    tasks_for_user,
    user_can_access_board,
    visible_boards,
)


class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        project_id = request.query_params.get("project_id")
        # With no project selected, list accessible tasks in the current organization.
        projects = visible_projects(request.user)
        ensure_default_columns_for_projects(projects)
        project = None
        if project_id:
            if not project_id.isdigit():
                return Response(
                    {"detail": "A valid project_id is required"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            project = get_object_or_404(projects, id=project_id)
        board_id = request.query_params.get("board_id")
        board = None
        if board_id:
            board = get_object_or_404(visible_boards(request.user), id=board_id)
            if not user_can_access_board(request.user, board):
                return Response(
                    {"detail": "You do not have access to this board."},
                    status=status.HTTP_404_NOT_FOUND,
                )
        sprint_id = request.query_params.get("sprint_id")
        tasks = tasks_for_user(
            user=request.user,
            project=project,
            board=board,
            sprint_id=sprint_id if sprint_id == "active" or (sprint_id and sprint_id.isdigit()) else None,
            mine=request.query_params.get("mine") == "true",
        )

        # Preserve the original array response for existing board clients. New
        # callers can opt into the standard paged envelope with ?page_size=.
        page_size = request.query_params.get("page_size")
        if page_size is not None:
            paginator = StandardResultsPagination()
            page = paginator.paginate_queryset(tasks, request, view=self)
            serializer = TaskSerializer(page, many=True, context={"request": request})
            return paginator.get_paginated_response(serializer.data)
        serializer = TaskSerializer(tasks, many=True, context={"request": request})
        return Response(serializer.data)

    def post(self, request):
        serializer = TaskSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        accessible_projects = visible_projects(request.user)
        project = get_object_or_404(
            accessible_projects,
            id=serializer.validated_data["project_id"],
        )

        if get_role(request.user, project) not in WRITE_TASK_ROLES:
            return Response(NO_WRITE_PERMISSION, status=status.HTTP_403_FORBIDDEN)

        task = create_task(
            project=project,
            actor=request.user,
            validated_data=serializer.validated_data,
            accessible_projects=accessible_projects,
        )

        return Response(
            TaskSerializer(task, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )
