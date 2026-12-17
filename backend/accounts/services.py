"""Transactional account preference and organization state changes."""

from django.db import transaction

from accounts.models import NavigationPreference, User


@transaction.atomic
def replace_navigation_preference(*, user, organization_id, items):
    preference, _ = NavigationPreference.objects.update_or_create(
        user=user,
        organization_id=organization_id,
        defaults={"items": items},
    )
    return preference


@transaction.atomic
def switch_active_organization(*, user, organization):
    User.objects.filter(pk=user.pk).update(active_organization=organization)
    return organization.pk
