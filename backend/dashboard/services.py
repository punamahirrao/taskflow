"""Backward-compatible imports for dashboard read selectors."""

from dashboard.selectors import (
    active_sprints_for_user,
    my_tasks_for_user,
    overview_for_user,
    project_health_for_user,
    scoped_projects,
)

__all__ = [
    "active_sprints_for_user",
    "my_tasks_for_user",
    "overview_for_user",
    "project_health_for_user",
    "scoped_projects",
]