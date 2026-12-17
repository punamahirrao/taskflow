"""Read queries for project APIs, kept out of HTTP adapters."""

from django.db.models import Exists, OuterRef, Prefetch, Q
from projects.access import visible_projects
from projects.models import Project, ProjectAccessRequest
from projects.repositories import active_memberships


def list_visible_projects(user):
    """Return projects available to the user with their organization loaded."""
    return visible_projects(user).select_related("organization").order_by("-created_at")


def get_visible_project(user, project_id):
    return visible_projects(user).filter(pk=project_id).first()


def search_organization_projects(user, query=""):
    """Return project directory rows, including access and current membership data."""
    query = (query or "").strip()[:200]
    accessible = visible_projects(user).values("pk")
    projects = Project.objects.filter(
        organization__members=user,
        organization_id=user.active_organization_id,
    ).filter(Q(name__icontains=query) | Q(description__icontains=query))
    projects = projects.annotate(
        has_access=Exists(accessible.filter(pk=OuterRef("pk")))
    )
    return projects.prefetch_related(
        Prefetch(
            "memberships",
            queryset=active_memberships(),
            to_attr="directory_memberships",
        ),
        Prefetch(
            "access_requests",
            queryset=ProjectAccessRequest.objects.filter(requester=user),
            to_attr="own_access_requests",
        ),
    ).order_by("name", "pk")
