import json
from datetime import date
from io import StringIO

import pytest
from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models import F

from accounts.models import Organization, OrganizationMembership, User
from documents.models import Document
from projects.models import PlanningItem, Project, ProjectMembership, ReleaseApproval
from tasks.models import (
    AgileBoard,
    Sprint,
    SprintMemberCapacity,
    Task,
    TaskComment,
    TaskHistory,
)

pytestmark = pytest.mark.django_db


def test_preview_does_not_write():
    output = StringIO()
    call_command("seed_company_history", stdout=output)
    preview = json.loads(output.getvalue())
    assert preview["writes"] == 0
    assert [item["development_people"] for item in preview["companies"]] == [40, 40]
    assert Organization.objects.count() == User.objects.count() == 0


def test_history_is_coherent_scoped_and_idempotent(settings, tmp_path, monkeypatch):
    settings.DEBUG = True
    monkeypatch.setattr(
        Document._meta.get_field("file"),
        "storage",
        FileSystemStorage(location=tmp_path / "documents"),
    )
    owner = User.objects.create_user(
        email="existing.owner@example.test",
        password="Existing-Owner-Password",
        job_title="Owner",
    )
    existing = Organization.objects.create(name="Unrelated company", owner=owner)
    existing.members.add(owner)
    sentinel = Project.objects.create(organization=existing, name="Keep this project")
    ramp = Organization.objects.create(name="RAMP Technologies Pvt Ltd", owner=owner)
    ramp.members.add(owner)
    original_password = owner.password
    options = {
        "apply": True,
        "as_of": "2026-11-26",
        "manifest": tmp_path / "manifest.json",
        "access_file": tmp_path / "access.local.md",
    }
    call_command("seed_company_history", **options, stdout=StringIO())
    companies = Organization.objects.exclude(pk=existing.pk)
    company_ids = list(companies.values_list("id", flat=True))
    assert set(companies.values_list("name", flat=True)) == {
        "Amazon",
        "RAMP Technologies Pvt Ltd",
    }
    assert Organization.objects.get(pk=ramp.pk).owner_id == owner.pk
    assert Project.objects.get(pk=sentinel.pk).name == "Keep this project"
    assert User.objects.get(pk=owner.pk).password == original_password
    assert owner.organizations.count() == 2
    for company in companies:
        assert company.projects.count() == 5
        assert (
            company.members.filter(
                email__endswith=f"@{'amazon' if company.name == 'Amazon' else 'ramp'}.example.test"
            ).count()
            == 40
        )
        assert Task.objects.filter(project__organization=company).count() == 2405
        assert Sprint.objects.filter(project__organization=company).count() == 275
        assert company.documents.count() == 15
        assert company.planning_items.filter(kind="release").count() == 24
    work = Task.objects.filter(project__organization_id__in=company_ids)
    assert not work.filter(completed_at__isnull=False).exclude(status="done").exists()
    assert not work.filter(status="done", completed_at__isnull=True).exists()
    assert not work.filter(started_at__lt=F("created_at")).exists()
    assert not work.filter(completed_at__lt=F("started_at")).exists()
    assert not work.filter(created_at__date__gt=date(2026, 11, 26)).exists()
    assert not TaskHistory.objects.filter(
        task__in=work, created_at__lt=F("task__created_at")
    ).exists()
    assert not TaskHistory.objects.filter(
        task__in=work, created_at__gt=F("task__updated_at")
    ).exists()
    assert not TaskComment.objects.filter(
        task__in=work, created_at__lt=F("task__created_at")
    ).exists()
    assert not Sprint.objects.filter(
        project__organization_id__in=company_ids, is_active=True, is_closed=True
    ).exists()
    assert not work.filter(sprint__is_closed=True).exclude(status="done").exists()
    for company in companies:
        assert (
            Sprint.objects.filter(
                project__organization=company, is_active=True, is_closed=False
            ).count()
            == 5
        )
    call_command("check_data_integrity", stdout=StringIO())
    # A genuine human edit and an explicitly cleared preference survive a rerun.
    edited = work.filter(work_type="story").first()
    Task.objects.filter(pk=edited.pk).update(title="A manually renamed requirement")
    reviewer_membership = OrganizationMembership.objects.filter(
        user__email="portfolio.reviewer@taskflow.example.test"
    ).first()
    reviewer_membership.default_project = None
    reviewer_membership.save(update_fields=["default_project"])
    models = [
        Organization,
        User,
        Project,
        ProjectMembership,
        OrganizationMembership,
        AgileBoard,
        Sprint,
        SprintMemberCapacity,
        Task,
        TaskHistory,
        TaskComment,
        PlanningItem,
        ReleaseApproval,
        Document,
    ]
    before = {model._meta.label: model.objects.count() for model in models}
    call_command("seed_company_history", **options, stdout=StringIO())
    assert {model._meta.label: model.objects.count() for model in models} == before
    edited.refresh_from_db()
    reviewer_membership.refresh_from_db()
    assert edited.title == "A manually renamed requirement"
    assert reviewer_membership.default_project_id is None
    assert (tmp_path / "access.local.md").exists()
    summary = json.loads((tmp_path / "manifest-summary.json").read_text())
    assert not any(summary["new_records"].values())


def test_refuses_nonempty_company_without_a_manifest(settings, tmp_path):
    settings.DEBUG = True
    owner = User.objects.create_user(email="owner@example.test", job_title="Owner")
    amazon = Organization.objects.create(name="Amazon", owner=owner)
    amazon.members.add(owner)
    Project.objects.create(organization=amazon, name="User-created work")
    before = User.objects.count()
    with pytest.raises(CommandError, match="not empty"):
        call_command(
            "seed_company_history",
            apply=True,
            manifest=tmp_path / "new.json",
            access_file=tmp_path / "access.md",
            stdout=StringIO(),
        )
    assert User.objects.count() == before
    assert not (tmp_path / "new.json").exists()


def test_scenario_workflow_supports_review_and_blocked_handoffs():
    from dashboard.management.commands.seed_company_history import scenario_graph

    owner = User.objects.create_user(email="workflow@example.test", job_title="Lead")
    organization = Organization.objects.create(name="Workflow scope", owner=owner)
    project = Project.objects.create(
        organization=organization, name="Delivery workflow"
    )
    graph = scenario_graph(project, "story")
    transitions = {(edge["source"], edge["target"]) for edge in graph["edges"]}
    assert ("review", "done") in transitions
    assert ("in_progress", "waiting") in transitions
    assert ("waiting", "in_progress") in transitions
    assert ("done", "todo") in transitions


def test_refuses_production(settings, tmp_path):
    settings.DEBUG = False
    with pytest.raises(CommandError, match="restricted"):
        call_command(
            "seed_company_history",
            apply=True,
            manifest=tmp_path / "new.json",
            stdout=StringIO(),
        )
