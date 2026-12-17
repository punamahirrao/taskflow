"""Read queries for task APIs, including the joins required by task serializers."""

from django.db.models import Q, QuerySet
from django.utils import timezone

from projects.access import EDIT_PROJECT_ROLES, get_role, visible_projects
from projects.models import ProjectMembership
from tasks.models import AgileBoard, Task, WorkflowStatus


def visible_boards(user) -> QuerySet[AgileBoard]:
    return AgileBoard.objects.filter(
        project__in=visible_projects(user), is_archived=False
    ).select_related("project", "owner")


def user_can_access_board(user, board):
    if user.is_site_admin or get_role(user, board.project) in EDIT_PROJECT_ROLES:
        return True
    return (
        board.owner_id == user.pk
        or board.members.filter(pk=user.pk).exists()
        or board.sprints.filter(tasks__assignee=user).exists()
    )


def is_active_project_member(project, user):
    return ProjectMembership.objects.filter(
        project=project,
        user=user,
    ).filter(
        Q(removal_date__isnull=True) | Q(removal_date__gt=timezone.localdate())
    ).exists()


def project_has_workflow_status(project, status_key):
    return WorkflowStatus.objects.filter(
        columns__project=project, key=status_key
    ).exists()


def accessible_task_ids_exist(task_ids, projects):
    return Task.objects.filter(pk__in=task_ids, project__in=projects).count() == len(
        task_ids
    )


def tasks_for_user(*, user, project=None, board=None, sprint_id=None, mine=False):
    projects = visible_projects(user)
    tasks = (
        Task.objects.filter(project=project, project__in=projects)
        if project
        else Task.objects.filter(project__in=projects)
    )
    if board:
        tasks = tasks.filter(project_id=board.project_id)
    if sprint_id == "active":
        tasks = tasks.filter(sprint__is_active=True)
    elif sprint_id:
        tasks = tasks.filter(sprint_id=sprint_id)
    if board:
        tasks = tasks.filter(Q(sprint__board_id=board.pk) | Q(sprint__isnull=True))
    if mine:
        tasks = tasks.filter(assignee=user)
    return (
        tasks.select_related("project", "assignee", "sprint", "parent")
        .prefetch_related("blocked_by", "related_tasks", "children")
        .order_by("project_id", "rank", "created_at")
    )
