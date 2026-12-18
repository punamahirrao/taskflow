from datetime import date
from io import StringIO

import pytest
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models import F

from accounts.models import Organization, OrganizationMembership, User
from dashboard.management.commands.seed_taskflow_demo import monthly_window
from documents.models import Document
from projects.models import (
    PlanningItem,
    Project,
    ProjectMembership,
    ProjectRole,
    ReleaseApproval,
)
from tasks.models import (
    AgileBoard,
    BoardColumn,
    Sprint,
    Task,
    TaskComment,
    TaskHistory,
    WorkflowStatus,
)
from tasks.services.capacity import capacity_members

pytestmark = pytest.mark.django_db


@pytest.fixture
def scenario(settings, tmp_path, monkeypatch):
    settings.DEBUG = True
    settings.DATA_ENV = "test"
    monkeypatch.setattr(
        Document._meta.get_field("file"),
        "storage",
        FileSystemStorage(location=tmp_path / "documents"),
    )
    owner = User.objects.create_user(
        email="owner@example.test",
        password="Keep-existing-password",
        job_title="Developer",
    )
    organization = Organization.objects.create(name="Advirid Technologies", owner=owner)
    OrganizationMembership.objects.create(organization=organization, user=owner)
    project = Project.objects.create(organization=organization, name="Test Project")
    role = ProjectRole.objects.get_or_create(role_name="owner")[0]
    ProjectMembership.objects.create(project=project, user=owner, role=role)
    unrelated = Organization.objects.create(name="Other company", owner=owner)
    unrelated.members.add(owner)
    sentinel = Project.objects.create(organization=unrelated, name="Keep this project")
    Task.objects.create(project=sentinel, title="Keep this work", created_by=owner)
    return project, owner, sentinel


def run(project, **kwargs):
    output = StringIO()
    call_command(
        "seed_taskflow_demo",
        organization_id=project.organization_id,
        project_id=project.pk,
        as_of="2026-12-18",
        stdout=output,
        **kwargs,
    )
    return output.getvalue()


def test_preview_is_read_only(scenario):
    project, owner, _ = scenario
    before = (User.objects.count(), Project.objects.count(), Task.objects.count())
    assert '"writes": 0' in run(project)
    assert before == (
        User.objects.count(),
        Project.objects.count(),
        Task.objects.count(),
    )
    project.refresh_from_db()
    assert project.name == "Test Project"
    assert not Document.objects.exists()


def test_demo_is_coherent_scoped_and_repeatable(scenario):
    project, owner, sentinel = scenario
    original_password = owner.password
    parking = WorkflowStatus.objects.create(
        project=project, key="parking", name="Parking", position=99
    )
    column = BoardColumn.objects.create(
        project=project, key="parking", name="Parking", position=99
    )
    column.statuses.add(parking)
    old_board = AgileBoard.objects.create(
        project=project, owner=owner, name="Old sample board", board_type="scrum"
    )
    for index in range(17):
        Sprint.objects.create(
            project=project,
            name=f"Old sprint {index}",
            start_date=date(2026, 1 + index % 12, 1),
        )
    existing = [
        Task.objects.create(project=project, title=f"Sample {index}", created_by=owner)
        for index in range(161)
    ]
    shared_project = Project.objects.create(
        organization=project.organization, name="Preserve shared release scope"
    )
    shared_task = Task.objects.create(
        project=shared_project, title="Other project's release scope"
    )
    shared_release = PlanningItem.objects.create(
        organization=project.organization,
        kind="release",
        name="Demo · Shared original release",
    )
    shared_release.tasks.set([existing[0], shared_task])
    old_doc = Document(
        project=project,
        organization=project.organization,
        owner=owner,
        name="Original upload.txt",
    )
    old_doc.file.save("original.txt", ContentFile(b"Preserve this content"), save=True)
    old_filename = old_doc.file.name
    TaskHistory.objects.create(task=existing[0], action="created")
    run(project, apply=True)
    project.refresh_from_db()
    assert project.name == "Taskflow-Project"
    assert project.expected_start_date == date(2026, 1, 1)
    assert project.end_date == date(2026, 12, 31)
    work = project.tasks.all()
    assert work.count() == 244
    assert set(task.pk for task in existing) <= set(work.values_list("pk", flat=True))
    assert set(work.values_list("work_type", flat=True)) == {
        "initiative",
        "epic",
        "story",
        "task",
        "bug",
        "enhancement",
        "spike",
        "idea",
        "research",
    }
    sprints = list(project.sprints.order_by("start_date"))
    assert len(sprints) == 12
    assert [sprint.start_date.month for sprint in sprints] == list(range(1, 13))
    assert all(sprint.is_closed and not sprint.is_active for sprint in sprints[:-1])
    assert sprints[-1].is_active and not sprints[-1].is_closed
    contributor_ids = set(capacity_members(project).values_list("user_id", flat=True))
    assert all(
        set(sprint.member_capacity.values_list("user_id", flat=True)) == contributor_ids
        for sprint in sprints
    )
    assert len({sprint.board_id for sprint in sprints}) == 1
    assert not sprints[-1].board.columns.filter(key="parking").exists()
    assert not work.filter(sprint__is_closed=True).exclude(status="done").exists()
    for sprint in sprints[:-1]:
        assert sprint.velocity_points == sum(
            int(task.estimate or 0) for task in sprint.tasks.all()
        )
        assert sprint.velocity_points <= sprint.capacity_points
        assert sprint.retrospective
    assert not work.filter(completed_at__isnull=False).exclude(status="done").exists()
    assert not work.filter(status="done", completed_at__isnull=True).exists()
    assert not work.filter(started_at__lt=F("created_at")).exists()
    assert not work.filter(completed_at__lt=F("started_at")).exists()
    assert not work.filter(completed_at__date__gt=date(2026, 12, 18)).exists()
    assert not work.filter(due_date__lt=F("planned_start_date")).exists()
    assert not TaskHistory.objects.filter(
        task__in=work, created_at__lt=F("task__created_at")
    ).exists()
    assert not TaskHistory.objects.filter(
        task__in=work, created_at__gt=F("task__updated_at")
    ).exists()
    assert not TaskComment.objects.filter(
        task__in=work, created_at__lt=F("task__created_at")
    ).exists()
    assert not TaskComment.objects.filter(
        task__in=work, created_at__gt=F("task__updated_at")
    ).exists()
    assert work.filter(blocked=True, blocked_by__isnull=False).exists()
    assert work.filter(sprint=None, status="backlog").count() == 12
    assert (
        PlanningItem.objects.filter(kind="release", tasks__project=project)
        .distinct()
        .count()
        == 12
    )
    assert (
        ReleaseApproval.objects.filter(
            release__tasks__project=project, status="approved"
        )
        .distinct()
        .count()
        == 22
    )
    assert ReleaseApproval.objects.filter(
        release__tasks__project=project, status="pending"
    ).exists()
    assert project.documents.count() == 21
    old_doc.refresh_from_db()
    assert old_doc.file.name == old_filename
    assert old_doc.file.read() == b"Preserve this content"
    for document in project.documents.all():
        assert document.file.storage.exists(document.file.name)
    old_board.refresh_from_db()
    assert old_board.is_archived
    owner.refresh_from_db()
    assert owner.password == original_password
    assert owner.organizations.count() == 2
    assert not any(
        person.has_usable_password() for person in User.objects.exclude(pk=owner.pk)
    )
    sentinel.refresh_from_db()
    assert sentinel.name == "Keep this project"
    assert sentinel.tasks.get().title == "Keep this work"
    assert sentinel.sprints.count() == 0
    assert sentinel.documents.count() == 0
    shared_release.refresh_from_db()
    assert shared_release.name == "Demo · Shared original release"
    assert list(shared_release.tasks.values_list("id", flat=True)) == [shared_task.pk]
    call_command("check_data_integrity", stdout=StringIO())
    before = (
        User.objects.count(),
        Task.objects.count(),
        Sprint.objects.count(),
        Document.objects.count(),
        TaskHistory.objects.count(),
        PlanningItem.objects.count(),
    )
    chosen = work.filter(work_type="story").first()
    chosen.title = "User-edited story after the demonstration seed"
    chosen.save(update_fields=["title"])
    assert '"already_populated": true' in run(project, apply=True)
    chosen.refresh_from_db()
    assert chosen.title == "User-edited story after the demonstration seed"
    assert before == (
        User.objects.count(),
        Task.objects.count(),
        Sprint.objects.count(),
        Document.objects.count(),
        TaskHistory.objects.count(),
        PlanningItem.objects.count(),
    )


def test_refuses_unsafe_or_ambiguous_scope(scenario, settings):
    project, owner, sentinel = scenario
    settings.DEBUG = False
    with pytest.raises(CommandError, match="restricted"):
        run(project, apply=True)
    settings.DEBUG = True
    with pytest.raises(CommandError, match="not found"):
        call_command(
            "seed_taskflow_demo",
            organization_id=sentinel.organization_id,
            project_id=project.pk,
            apply=True,
        )
    own_task = Task.objects.create(
        project=project, title="Existing task", created_by=owner
    )
    own_task.blocked_by.add(sentinel.tasks.get())
    with pytest.raises(CommandError, match="Cross-project"):
        run(project, apply=True)
    project.refresh_from_db()
    assert project.name == "Test Project"
    assert own_task.blocked_by.count() == 1


def test_month_window_spans_year_boundary():
    months = monthly_window(date(2026, 1, 18))
    assert months[0] == (date(2025, 2, 1), date(2025, 2, 28))
    assert months[-1] == (date(2026, 1, 1), date(2026, 1, 31))
    assert len(months) == 12
