"""Read queries for account-facing endpoints."""

from accounts.models import NavigationPreference, Organization
from django.db.models import Count, QuerySet


def navigation_preference(user, organization_id):
    return NavigationPreference.objects.filter(
        user=user, organization_id=organization_id
    ).first()


def organizations_for_user(user) -> QuerySet[Organization]:
    return user.organizations.annotate(project_count=Count("projects"))
