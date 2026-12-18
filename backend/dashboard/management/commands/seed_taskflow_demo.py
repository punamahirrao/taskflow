"""Normalize one explicitly selected local project into a year of demo delivery."""

import calendar
import json
from collections import Counter
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone

from accounts.models import AuditEvent, OrganizationMembership, User
from dashboard.taskflow_demo import BACKLOG, DEFECTS, PHASES
from documents.models import Document, Folder, ResourceLink
from projects.models import (
    PlanningItem,
    Project,
    ProjectMembership,
    ProjectRole,
    ProjectWorkflowGraph,
    ReleaseApproval,
)
from projects.workflow_graph import default_graph, validate_graph
from tasks.models import (
    AgileBoard,
    ProjectAbsence,
    ProjectHoliday,
    Sprint,
    SprintMemberCapacity,
    Task,
    TaskComment,
    TaskHistory,
    default_definition_of_done,
)
from tasks.services.workflows import ensure_board_columns, ensure_default_columns
from tasks.services.capacity import capacity_members

ZONE = ZoneInfo("Europe/Stockholm")
VERSION = "v1"


def moment(day, hour=10):
    return datetime.combine(day, time(hour), ZONE)


def monthly_window(as_of):
    end_index = as_of.year * 12 + as_of.month - 1
    result = []
    for offset in range(11, -1, -1):
        year, month = divmod(end_index - offset, 12)
        start = date(year, month + 1, 1)
        finish = start.replace(day=calendar.monthrange(year, month + 1)[1])
        result.append((start, finish))
    return result


class Command(BaseCommand):
    help = "Preview or populate one local Taskflow project with twelve monthly demo sprints."

    def add_arguments(self, parser):
        parser.add_argument("--organization-id", required=True, type=int)
        parser.add_argument("--project-id", required=True, type=int)
        parser.add_argument(
            "--as-of", default=None, help="YYYY-MM-DD; defaults to the local date"
        )
        parser.add_argument(
            "--apply", action="store_true", help="Apply the previewed scenario"
        )

    def handle(self, *args, **options):
        if (
            not settings.DEBUG
            or settings.DATA_ENV not in {"development", "test", "preprod"}
            or connection.vendor != "sqlite"
        ):
            raise CommandError(
                "This demo command is restricted to local SQLite with DEBUG=True."
            )
        try:
            self.as_of = (
                date.fromisoformat(options["as_of"])
                if options["as_of"]
                else timezone.localdate()
            )
        except ValueError as exc:
            raise CommandError("Use YYYY-MM-DD for --as-of.") from exc
        if self.as_of > timezone.localdate():
            raise CommandError("The as-of date cannot be in the future.")
        try:
            self.project = Project.objects.select_related("organization").get(
                pk=options["project_id"], organization_id=options["organization_id"]
            )
        except Project.DoesNotExist as exc:
            raise CommandError(
                "Project not found in the explicitly selected organization."
            ) from exc
        if self.project.organization.name != "Advirid Technologies":
            raise CommandError("Select the intended Advirid Technologies organization.")
        self.months = monthly_window(self.as_of)
        self.begin = self.months[0][0]
        self.cutoff = moment(self.as_of, 16)
        self.marker = (
            f"Taskflow monthly demo {VERSION}; through {self.as_of.isoformat()}."
        )
        previous = AuditEvent.objects.filter(
            organization=self.project.organization,
            entity_type="taskflow_demo",
            entity_id=str(self.project.pk),
            action="seeded",
        ).first()
        if previous:
            if previous.summary != self.marker:
                raise CommandError(
                    "This project already has a demo for another date/version; keep its original --as-of."
                )
            self.stdout.write(
                json.dumps(
                    {"writes": 0, "already_populated": True, **self.summary()}, indent=2
                )
            )
            return
        self.check_scope()
        if not options["apply"]:
            self.stdout.write(
                json.dumps(
                    {
                        "writes": 0,
                        "organization_id": self.project.organization_id,
                        "project_id": self.project.pk,
                        "rename": [self.project.name, "Taskflow-Project"],
                        "window": [str(self.begin), str(self.months[-1][1])],
                        "as_of": str(self.as_of),
                        "monthly_sprints": 12,
                        "work_items": 244,
                        "existing_work_items_to_reuse": min(
                            244, self.project.tasks.count()
                        ),
                        "existing_sprints_to_consolidate": self.project.sprints.count(),
                        "note": "Back up the selected database first. Existing sample work/history is curated; uploads and passwords are retained.",
                    },
                    indent=2,
                )
            )
            return
        self.written_files = []
        try:
            with transaction.atomic():
                self.project = Project.objects.select_for_update().get(
                    pk=self.project.pk
                )
                if AuditEvent.objects.filter(
                    organization=self.project.organization,
                    entity_type="taskflow_demo",
                    entity_id=str(self.project.pk),
                    action="seeded",
                ).exists():
                    raise CommandError(
                        "The scenario was populated concurrently; rerun to inspect it."
                    )
                self.populate()
                AuditEvent.objects.create(
                    organization=self.project.organization,
                    actor=self.owner,
                    action="seeded",
                    entity_type="taskflow_demo",
                    entity_id=str(self.project.pk),
                    summary=self.marker,
                )
        except Exception:
            for storage, filename in self.written_files:
                storage.delete(filename)
            raise
        self.stdout.write(json.dumps({"writes": "applied", **self.summary()}, indent=2))

    def check_scope(self):
        ids = list(self.project.tasks.values_list("id", flat=True))
        if len(ids) > 244:
            raise CommandError(
                "More work exists than this scenario can retain. Refusing to replace it."
            )
        if Task.objects.filter(
            Q(project=self.project, parent__isnull=False)
            & ~Q(parent__project=self.project)
            | Q(parent__project=self.project) & ~Q(project=self.project)
        ).exists():
            raise CommandError(
                "Cross-project parent links require review before normalization."
            )
        for relation in (Task.blocked_by, Task.related_tasks):
            through = relation.through.objects
            if through.filter(
                Q(from_task_id__in=ids) & ~Q(to_task_id__in=ids)
                | Q(to_task_id__in=ids) & ~Q(from_task_id__in=ids)
            ).exists():
                raise CommandError(
                    "Cross-project work links require review before normalization."
                )
        if self.project.estimation_imports.exists():
            raise CommandError(
                "Existing AI imports must be preserved; use a separate demonstration project."
            )

    def stamp(self, obj, created, updated=None):
        fields = {field.name for field in obj._meta.fields}
        values = {"created_at": created} if "created_at" in fields else {}
        if "updated_at" in fields:
            values["updated_at"] = updated or created
        type(obj).objects.filter(pk=obj.pk).update(**values)
        for key, value in values.items():
            setattr(obj, key, value)

    def people(self):
        membership = (
            self.project.memberships.select_related("user")
            .filter(role__role_name="owner")
            .order_by("id")
            .first()
        )
        self.owner = membership.user if membership else self.project.organization.owner
        if (
            self.owner is None
            or not self.project.organization.members.filter(pk=self.owner.pk).exists()
        ):
            raise CommandError(
                "The project needs an owner who belongs to the organization."
            )
        roles = {
            key: ProjectRole.objects.get_or_create(role_name=key)[0]
            for key in ("owner", "admin", "member", "viewer")
        }
        self.team = [self.owner]
        people = (
            (
                "aarav.shah",
                "Aarav",
                "Shah",
                "Backend Engineer & Technical Lead",
                "Engineering",
                "admin",
            ),
            (
                "meera.iyer",
                "Meera",
                "Iyer",
                "Frontend Engineer",
                "Engineering",
                "member",
            ),
            ("rohan.patil", "Rohan", "Patil", "Quality Engineer", "Quality", "member"),
            ("anika.rao", "Anika", "Rao", "Product Designer", "Design", "member"),
            (
                "vikram.desai",
                "Vikram",
                "Desai",
                "Platform Engineer",
                "Engineering",
                "member",
            ),
            (
                "nisha.kulkarni",
                "Nisha",
                "Kulkarni",
                "Business Analyst",
                "Product",
                "viewer",
            ),
        )
        for slug, first, last, title, department, role in people:
            person, created = User.objects.get_or_create(
                email=f"{slug}.taskflow-demo@advirid.example.test",
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "job_title": title,
                    "department": department,
                    "account_type": "organization",
                    "about_me": f"Fictional {title.lower()} supporting the Advirid Taskflow demonstration.",
                    "date_joined": moment(self.begin - timedelta(days=7)),
                },
            )
            if created:
                person.set_unusable_password()
                person.save(update_fields=["password"])
            elif not person.organizations.filter(
                pk=self.project.organization_id
            ).exists():
                raise CommandError(
                    "A demo identity already belongs to another scenario; refusing to change it."
                )
            OrganizationMembership.objects.get_or_create(
                organization=self.project.organization, user=person
            )
            ProjectMembership.objects.get_or_create(
                project=self.project, user=person, defaults={"role": roles[role]}
            )
            self.team.append(person)
        ProjectMembership.objects.get_or_create(
            project=self.project, user=self.owner, defaults={"role": roles["owner"]}
        )
        OrganizationMembership.objects.filter(
            organization=self.project.organization, user=self.owner
        ).update(default_project=self.project)
        self.assignees = {
            "identity": self.team[1],
            "backend": self.team[1],
            "frontend": self.team[2],
            "quality": self.team[3],
            "collaboration": self.owner,
            "platform": self.team[5],
            "planning": self.owner,
        }
        legacy_person = User.objects.filter(
            email=f"boards.sample.{self.project.pk}@example.test"
        ).first()
        if (
            legacy_person
            and not legacy_person.project_memberships.exclude(
                project=self.project
            ).exists()
        ):
            legacy_person.job_title = "Delivery Coordinator"
            legacy_person.department = "Delivery"
            legacy_person.about_me = (
                "Fictional delivery coordinator supporting the Taskflow demonstration."
            )
            legacy_person.save(update_fields=["job_title", "department", "about_me"])

    def populate(self):
        self.people()
        self.project.name = "Taskflow-Project"
        self.project.description = (
            "Taskflow product engineering at Advirid Technologies: a year of monthly delivery "
            "covering identity, work management, Agile planning, documents, roadmaps, releases, "
            "organization isolation, reporting and AI-assisted estimation. "
            "Punam leads product delivery and full-stack development with a supporting demonstration team. "
            "This curated demo history uses simulated delivery records; provider calls and payments are not fabricated."
        )
        self.project.expected_start_date = self.begin
        self.project.end_date = self.months[-1][1]
        self.project.status = "in_progress"
        self.project.save()
        self.stamp(self.project, moment(self.begin), self.cutoff)
        self.pool = list(self.project.tasks.order_by("id"))
        self.tasks = []
        self.by_month = []
        TaskHistory.objects.filter(task__project=self.project).delete()
        TaskComment.objects.filter(task__project=self.project).delete()
        for task in self.pool:
            task.blocked_by.clear()
            task.related_tasks.clear()
        self.project.tasks.update(parent=None, sprint=None)
        self.old_sprints = list(self.project.sprints.order_by("start_date", "id"))
        self.project.sprints.update(is_active=False)
        # Retain old boards and uploaded assets as an archive; the demo uses one delivery board.
        self.project.agile_boards.update(is_archived=True)
        ensure_default_columns(self.project)
        self.board = AgileBoard.objects.create(
            project=self.project,
            owner=self.owner,
            name="Taskflow · Product Delivery",
            board_type="scrum",
            description="One monthly sprint, a shared product backlog and a traceable year of Taskflow delivery.",
        )
        self.board.members.set(self.team)
        self.stamp(self.board, moment(self.begin), self.cutoff)
        ensure_board_columns(self.board)
        core_statuses = {"backlog", "todo", "in_progress", "review", "waiting", "done"}
        self.board.columns.exclude(key__in=core_statuses).delete()
        for column in self.board.columns.filter(key__in=("in_progress", "review")):
            column.wip_limit = 5 if column.key == "in_progress" else 3
            column.save(update_fields=["wip_limit"])
        for kind in ("story", "release"):
            graph = default_graph(self.project, kind)
            if kind == "story":
                graph["nodes"] = [
                    node for node in graph["nodes"] if node["key"] in core_statuses
                ]
                graph["start_key"], graph["end_key"] = "backlog", "done"
                graph["edges"] = [
                    {"source": a, "target": b}
                    for a, b in (
                        ("backlog", "todo"),
                        ("todo", "in_progress"),
                        ("in_progress", "review"),
                        ("review", "done"),
                        ("review", "in_progress"),
                        ("in_progress", "waiting"),
                        ("waiting", "in_progress"),
                        ("todo", "backlog"),
                        ("done", "todo"),
                    )
                ]
            validate_graph(graph, kind)
            ProjectWorkflowGraph.objects.update_or_create(
                project=self.project,
                kind=kind,
                defaults={"graph": graph, "updated_by": self.owner},
            )
        self.initiatives = []
        for index, label in enumerate(
            (
                "Establish the product foundation",
                "Enable collaborative delivery",
                "Connect planning and governance",
                "Prepare reliable product adoption",
            )
        ):
            start, end = self.months[index * 3][0], self.months[index * 3 + 2][1]
            self.initiatives.append(
                self.task(
                    label,
                    "initiative",
                    start,
                    end - timedelta(days=1),
                    "done" if index < 3 else "in_progress",
                    description=f"Quarter {index + 1} outcome: {label.lower()}. Delivery evidence is linked through monthly epics and stories.",
                )
            )
        self.sprints = []
        self.epics = []
        for index, ((start, end), phase) in enumerate(zip(self.months, PHASES)):
            self.month(index, start, end, phase)
        self.backlog()
        # All original task identities were retained and now refer to curated project work.
        if self.pool:
            raise CommandError("Not all original work could be retained; rolling back.")
        for sprint in self.old_sprints:
            sprint.delete()
        self.plan()
        self.documents()
        self.calendar()

    def task(
        self,
        title,
        kind,
        start,
        finish,
        status,
        *,
        parent=None,
        sprint=None,
        estimate="",
        area="planning",
        description="",
        priority="medium",
    ):
        obj = self.pool.pop(0) if self.pool else Task(project=self.project)
        created_day = max(self.begin, min(start - timedelta(days=5), self.as_of))
        started = (
            moment(min(start, self.as_of), 11)
            if status in {"done", "in_progress", "review", "waiting"}
            else None
        )
        completed = moment(min(finish, self.as_of), 15) if status == "done" else None
        updated = completed or (self.cutoff if started else moment(created_day))
        values = {
            "title": title,
            "work_type": kind,
            "status": status,
            "description": description,
            "parent": parent,
            "sprint": sprint,
            "created_by": self.owner,
            "assignee": self.assignees[area],
            "estimate": str(estimate),
            "priority": priority,
            "tags": ["taskflow", area, f"release-{start:%Y-%m}"],
            "rank": (len(self.tasks) + 1) * 10,
            "planned_start_date": start,
            "due_date": finish,
            "roadmap_color": ("#4f46e5", "#0f766e", "#2563eb", "#b45309")[
                (start.month - 1) // 3
            ],
            "started_at": started,
            "completed_at": completed,
            "blocked": status == "waiting",
            "blocked_since": started if status == "waiting" else None,
            "escalated": status == "waiting",
            "ready_for_sprint": status != "backlog",
            "is_wishlisted": kind == "idea",
            "definition_done": [
                {
                    **item,
                    "done": status == "done"
                    or (status == "review" and item["key"] in {"acceptance", "tests"}),
                }
                for item in default_definition_of_done()
            ],
        }
        for key, value in values.items():
            setattr(obj, key, value)
        obj.save()
        self.stamp(obj, moment(created_day), updated)
        self.tasks.append(obj)
        self.event(
            obj,
            "created",
            {"title": {"new": title}, "status": {"new": "backlog"}},
            obj.created_at,
        )
        if started:
            self.event(
                obj,
                "updated",
                {"status": {"old": "backlog", "new": "in_progress"}},
                started,
            )
        if status in {"review", "done", "waiting"}:
            review_at = moment(min(finish - timedelta(days=1), self.as_of), 13)
            review_at = max(started, review_at)
            next_status = "waiting" if status == "waiting" else "review"
            self.event(
                obj,
                "updated",
                {"status": {"old": "in_progress", "new": next_status}},
                review_at,
            )
        if completed:
            self.event(
                obj, "updated", {"status": {"old": "review", "new": "done"}}, completed
            )
        self.comment(
            obj,
            self.owner,
            f"Scope agreed: {title}. Keep the change within this project's access boundary and attach acceptance evidence before closure.",
            obj.created_at,
        )
        if started:
            note = (
                "Acceptance criteria and regression checks reviewed; ready for the monthly release."
                if completed
                else "Implementation is under review. Verify keyboard interaction, organization switching and the failure path before sign-off."
            )
            if status == "waiting":
                note = "Blocked by the linked delivery item. Engineering and QA will review readiness together before committing the release."
            self.comment(obj, self.team[3], note, updated)
        return obj

    def event(self, task, action, changes, at):
        obj = TaskHistory.objects.create(
            task=task, actor=task.assignee, action=action, changes=changes
        )
        self.stamp(obj, at)

    def comment(self, task, author, content, at):
        obj = TaskComment.objects.create(task=task, author=author, content=content)
        self.stamp(obj, at)

    def month(self, index, start, end, phase):
        label, goal, features, retrospective = phase
        closed = index < 11
        sprint = next(
            (
                item
                for item in self.old_sprints
                if item.start_date
                and (item.start_date.year, item.start_date.month)
                == (start.year, start.month)
            ),
            None,
        )
        if sprint is None:
            sprint = (
                self.old_sprints[0]
                if self.old_sprints
                else Sprint(project=self.project)
            )
        if sprint in self.old_sprints:
            self.old_sprints.remove(sprint)
        sprint.name = f"TF {index + 1:02d} · {start:%b %Y} · {label}"
        sprint.board = self.board
        sprint.start_date, sprint.end_date = start, end
        sprint.is_closed, sprint.is_active = closed, not closed
        sprint.goal = goal
        sprint.capacity_points, sprint.velocity_points = None, None
        sprint.outcome_summary = (
            f"Delivered {label.lower()}; five feature stories, implementation work and regression fixes accepted for the monthly release."
            if closed
            else "Year-end demo scope in delivery. Keyboard regression and performance acceptance remain open."
        )
        sprint.retrospective = (
            retrospective
            if closed
            else "Mid-sprint review: keep release acceptance focused on reproducible evidence and track the performance blocker explicitly."
        )
        sprint.save()
        self.stamp(sprint, moment(max(self.begin, start - timedelta(days=5))))
        self.sprints.append(sprint)
        epic = self.task(
            f"{index + 1:02d} · {label}",
            "epic",
            start,
            end - timedelta(days=1),
            "done" if closed else "in_progress",
            parent=self.initiatives[index // 3],
            description=f"Outcome: {goal}\n\nMonthly acceptance: all linked stories accepted, permission regression checked, release notes reviewed and QA/product approval recorded.",
        )
        self.epics.append(epic)
        month_tasks = []
        stories = []
        for number, (title, area, acceptance) in enumerate(features):
            work_start = start + timedelta(days=1 + number * 4)
            finish = min(end - timedelta(days=4), work_start + timedelta(days=5))
            status = (
                "done"
                if closed or number < 2
                else ("review", "in_progress", "waiting")[number - 2]
            )
            if not closed and status == "done":
                finish = min(finish, self.as_of - timedelta(days=2 - number))
            description = (
                f"As a Taskflow {'administrator' if area in {'identity', 'backend'} else 'team member'}, I need to {title[0].lower() + title[1:]} so the team can deliver work with clear ownership and reliable information.\n\n"
                f"Acceptance criteria:\n- {acceptance}\n- Enforce organization and project permissions.\n- Cover success, empty/loading and failure states where applicable.\n- Verify the relevant API or browser regression and document the outcome.\n\n"
                f"Delivery context: {start:%B %Y}; {goal}\nEvidence: monthly sprint review and linked release checklist."
            )
            story = self.task(
                title,
                "story",
                work_start,
                finish,
                status,
                parent=epic,
                sprint=sprint,
                estimate=(3, 5, 8)[(index + number) % 3],
                area=area,
                description=description,
                priority="high" if number in {0, 4} else "medium",
            )
            stories.append(story)
            month_tasks.append(story)
            for child_index, (verb, child_area) in enumerate(
                (("Implement", area), ("Verify", "quality"))
            ):
                child_status = status
                if not closed and status in {"review", "in_progress"}:
                    child_status = (
                        "done"
                        if child_index == 0
                        else ("review" if status == "review" else "todo")
                    )
                child_finish = max(work_start, finish - timedelta(days=1))
                if child_status == "done":
                    child_finish = min(child_finish, self.as_of)
                child = self.task(
                    f"{verb}: {title}",
                    "task",
                    work_start,
                    child_finish,
                    child_status,
                    parent=story,
                    sprint=sprint,
                    area=child_area,
                    description=f"{verb} the linked story.\n\n{acceptance}\n\n{'Include API/UI validation and useful failure feedback.' if child_index == 0 else 'Check a normal flow, denied access, and a recoverable failure; record acceptance evidence.'}",
                )
                month_tasks.append(child)
        for number, (kind, title, area, estimate, note) in enumerate(
            (
                (
                    "bug",
                    DEFECTS[index],
                    "quality",
                    "3",
                    "Reproduce the issue, add a regression check, fix the root cause and verify the original workflow.",
                ),
                (
                    "enhancement",
                    f"Polish {label.lower()} feedback and empty states",
                    "frontend",
                    "3",
                    "Use shared controls and clear recovery guidance; check responsive layout and keyboard access.",
                ),
                (
                    "spike",
                    f"Review architecture and delivery risks for {label.lower()}",
                    "platform",
                    "2",
                    "Timebox the investigation; record the selected approach, alternatives and follow-up work.",
                ),
            )
        ):
            work_start = start + timedelta(days=(15, 11, 2)[number])
            finish = end - timedelta(days=(4, 3, 20)[number])
            status = (
                "done"
                if closed or kind == "spike"
                else "in_progress" if kind == "bug" else "review"
            )
            if not closed and status == "done":
                finish = min(finish, self.as_of)
            item = self.task(
                title,
                kind,
                work_start,
                finish,
                status,
                parent=epic,
                sprint=sprint,
                estimate=estimate,
                area=area,
                description=f"{note}\n\nContext: {goal}\nAcceptance evidence belongs in the linked monthly release notes.",
                priority="high" if kind == "bug" else "medium",
            )
            month_tasks.append(item)
        if index:
            stories[0].blocked_by.add(self.by_month[index - 1][0])
        stories[1].related_tasks.add(stories[0])
        if not closed:
            stories[4].blocked_by.add(stories[3], month_tasks[-3])
            stories[4].children.update(
                blocked=True,
                blocked_since=moment(min(start + timedelta(days=17), self.as_of), 11),
                escalated=False,
            )
            for child in stories[4].children.all():
                child.blocked_by.add(stories[3])
        self.by_month.append(month_tasks)
        committed = sum(int(item.estimate or 0) for item in month_tasks)
        contributors = list(capacity_members(self.project).select_related("user"))
        sprint.capacity_points = committed + len(contributors)
        sprint.velocity_points = (
            sum(
                int(item.estimate or 0) for item in month_tasks if item.status == "done"
            )
            if closed
            else None
        )
        sprint.save(update_fields=["capacity_points", "velocity_points"])
        SprintMemberCapacity.objects.filter(sprint=sprint).delete()
        for membership in contributors:
            person = membership.user
            points = sum(
                int(item.estimate or 0)
                for item in month_tasks
                if item.assignee_id == person.pk
            )
            SprintMemberCapacity.objects.create(
                sprint=sprint,
                user=person,
                baseline_points=points + 1,
                allocation_percent=100,
            )
        event = AuditEvent.objects.create(
            organization=self.project.organization,
            actor=self.owner,
            action="sprint_closed" if closed else "sprint_started",
            entity_type="sprint",
            entity_id=str(sprint.pk),
            summary=f"Demo history · {sprint.name}: {'monthly scope accepted' if closed else 'year-end delivery in progress'}.",
        )
        self.stamp(event, moment(end, 16) if closed else moment(start))

    def backlog(self):
        start = self.months[-1][1] + timedelta(days=1)
        for index, (kind, title, area, description) in enumerate(BACKLOG):
            obj = self.task(
                title,
                kind,
                start + timedelta(days=index),
                start + timedelta(days=index + 10),
                "backlog",
                estimate=("5", "8", "3")[index % 3],
                area=area,
                parent=None,
                description=f"Next-quarter discovery backlog. This capability is not represented as delivered.\n\n{description}\n\nDefinition of ready: outcome agreed, access boundary reviewed, acceptance criteria written and estimate refined.",
                priority="low" if kind in {"idea", "research"} else "medium",
            )
            obj.ready_for_sprint = kind in {"task", "enhancement"}
            obj.save(update_fields=["ready_for_sprint"])
            epic_index = {
                "platform": 11,
                "backend": 10,
                "quality": 11,
                "identity": 8,
                "collaboration": 4,
                "planning": 7,
            }[area]
            obj.related_tasks.add(self.epics[epic_index])
            # Saving readiness is a fixture detail, not a fictional future update.
            self.stamp(obj, obj.created_at, obj.created_at)

    def plan_item(self, kind, name, description, target, status, tasks):
        pool = self.planning_pool[kind]
        obj = (
            pool.pop(0)
            if pool
            else PlanningItem(organization=self.project.organization, kind=kind)
        )
        obj.name, obj.description, obj.target_date, obj.status, obj.created_by = (
            name,
            description,
            target,
            status,
            self.owner,
        )
        obj.save()
        obj.tasks.set(tasks)
        obj.release_goals.clear()
        created = moment(max(self.begin, (target or self.begin) - timedelta(days=27)))
        self.stamp(
            obj,
            min(created, self.cutoff),
            min(moment(target, 16), self.cutoff) if target else created,
        )
        return obj

    def plan(self):
        # Reuse only old demo planning records linked exclusively to this project.
        self.planning_pool = {
            kind: [] for kind in ("release", "goal", "milestone", "template")
        }
        for item in (
            PlanningItem.objects.filter(
                organization=self.project.organization, name__startswith="Demo ·"
            )
            .prefetch_related("tasks")
            .order_by("id")
        ):
            linked = {task.project_id for task in item.tasks.all()}
            if linked == {self.project.pk}:
                self.planning_pool[item.kind].append(item)
            elif self.project.pk in linked:
                # Keep the shared record and its other projects; replace only this
                # project's obsolete demo associations with the new monthly plan.
                item.tasks.remove(
                    *[
                        task
                        for task in item.tasks.all()
                        if task.project_id == self.project.pk
                    ]
                )
        self.goals = []
        for index, initiative in enumerate(self.initiatives):
            linked = [
                task
                for month in self.by_month[index * 3 : index * 3 + 3]
                for task in month
            ]
            goal = self.plan_item(
                "goal",
                f"Taskflow · Q{index + 1} · {initiative.title}",
                f"{initiative.description}\nSuccess is assessed from the linked monthly scope and accepted release evidence.",
                self.months[index * 3 + 2][1],
                "done" if index < 3 else "in_progress",
                linked,
            )
            self.goals.append(goal)
            self.plan_item(
                "milestone",
                f"Taskflow · Q{index + 1} acceptance checkpoint",
                "Confirm completed scope, remaining risks, backup readiness and the next quarter's priority decisions.",
                self.months[index * 3 + 2][1],
                "done" if index < 3 else "in_progress",
                linked,
            )
        self.releases = []
        for index, ((start, end), phase, work) in enumerate(
            zip(self.months, PHASES, self.by_month)
        ):
            label, goal, _, _ = phase
            release = self.plan_item(
                "release",
                f"Taskflow 0.{index + 1}.0 · {label}",
                f"Monthly product increment: {goal}\n\nScope: five feature stories, linked implementation work, a regression fix and architecture review.\nRelease criteria: accepted scope, passing regression evidence, QA review and product approval.\nRemaining scope is represented by linked open work rather than a fabricated release approval.",
                end,
                "done" if index < 11 else "in_progress",
                work,
            )
            release.release_goals.add(self.goals[index // 3])
            ReleaseApproval.objects.filter(release=release).delete()
            for position, title, approver in (
                (1, "Quality acceptance", self.team[3]),
                (2, "Product acceptance", self.owner),
            ):
                approved = index < 11
                requested = not approved and position == 1
                ReleaseApproval.objects.create(
                    release=release,
                    position=position,
                    name=title,
                    approver=approver,
                    status=(
                        "approved"
                        if approved
                        else "changes_requested" if requested else "pending"
                    ),
                    note=(
                        "Simulated monthly QA/product review: linked acceptance evidence reviewed."
                        if approved
                        else (
                            "Complete the linked keyboard/performance regression evidence before final acceptance."
                            if requested
                            else "Awaiting quality acceptance and year-end demonstration review."
                        )
                    ),
                    decided_at=(
                        moment(end - timedelta(days=3 - position), 16)
                        if approved
                        else self.cutoff if requested else None
                    ),
                )
            self.releases.append(release)
        for name, description in (
            (
                "Story definition of ready",
                "User outcome agreed; project scope checked; acceptance criteria written; dependency understood; estimate refined.",
            ),
            (
                "Release acceptance checklist",
                "Review linked work; run regressions; verify permissions and accessibility; confirm backup/restore; obtain QA and product decisions.",
            ),
            (
                "Monthly sprint review and retrospective",
                "Compare committed and delivered points; demonstrate accepted stories; explain carry-over; agree one improvement and an owner.",
            ),
        ):
            self.plan_item(
                "template",
                f"Taskflow · {name}",
                description,
                None,
                "planned",
                self.by_month[-1][:3],
            )
        # Old demo records that cannot be reused are retained rather than deleting shared planning data.

    def document(self, folder, name, content, created):
        raw = content.encode("utf-8")
        obj = Document(
            organization=self.project.organization,
            project=self.project,
            folder=folder,
            owner=self.owner,
            name=name,
            size=len(raw),
            content_type="text/markdown",
        )
        obj.file.save(name, ContentFile(raw), save=True)
        self.written_files.append((obj.file.storage, obj.file.name))
        self.stamp(obj, created)
        return obj

    def documents(self):
        organization = self.project.organization
        old_roots = list(self.project.document_folders.filter(parent=None))
        folders = {}
        for name in (
            "00 · Product & requirements",
            "01 · Architecture & engineering",
            "02 · Quality & operations",
            "03 · Sprint reviews & releases",
            "99 · Previous project uploads",
        ):
            folder = Folder.objects.create(
                organization=organization,
                project=self.project,
                name=name,
                owner=self.owner,
            )
            self.stamp(folder, moment(self.begin))
            folders[name[:2]] = folder
        for folder in old_roots:
            folder.parent = folders["99"]
            folder.save(update_fields=["parent"])
        self.project.documents.update(folder=folders["99"])
        phase_list = "\n".join(
            f"- {start:%B %Y}: {phase[0]} — {phase[1]}"
            for (start, _), phase in zip(self.months, PHASES)
        )
        contents = (
            (
                "00",
                "Taskflow product requirements.md",
                f"# Taskflow product requirements\n\nOrganization: Advirid Technologies\nProduct owner and lead developer: {self.owner.get_full_name()}\n\n## Product outcome\nHelp teams plan, coordinate and deliver work in a secure organization-scoped workspace.\n\n## Personas\nProject owner, engineering contributor, quality reviewer and read-only stakeholder.\n\n## Requirements\n{phase_list}\n\n## Cross-cutting acceptance\nEnforce membership and project permissions, preserve work history, expose useful failure states and support keyboard interaction. AI estimates require explicit review before import.\n\nThis document and the linked historical delivery records form a curated demonstration scenario.\n",
            ),
            (
                "00",
                "Year-one delivery roadmap.md",
                f"# Taskflow year-one delivery roadmap\n\nOne sprint per calendar month; the current sprint ends {self.months[-1][1]}.\n\n{phase_list}\n\n## Next-quarter discovery\n"
                + "\n".join(f"- {item[1]}: {item[3]}" for item in BACKLOG),
            ),
            (
                "01",
                "Architecture decisions.md",
                "# Architecture decisions\n\n- Keep React/TypeScript/Vite for the browser and Django REST Framework for the host API.\n- Keep domain ownership inside accounts, projects, tasks, documents and dashboard.\n- Enforce organization scope before project permissions.\n- Use RTK Query for shared server state and keep transient form state local.\n- Keep estimation processing behind an authenticated host gateway and separate worker.\n- Make reviewed estimation imports idempotent.\n- Use local SQLite for the demo; validate PostgreSQL in CI and choose deployment storage deliberately.\n\nTrade-off: the local estimator shares the selected database; a separate service database remains discovery work.\n",
            ),
            (
                "01",
                "API and permission review.md",
                "# API and permission review\n\nInspect the live schema at /api/schema/ and Swagger UI at /api/docs/.\n\nOwners/admins manage project configuration; members work within granted permissions; viewers read without mutating. Organization membership is checked before project access.\n\nReview task parents, dependencies, related links, sprint membership, document ownership and organization defaults. Never accept a related record solely because its numeric ID exists.\n",
            ),
            (
                "02",
                "Quality and regression strategy.md",
                "# Quality and regression strategy\n\nRun frontend lint/type/unit checks and the build, Storybook browser interactions, backend pytest and migration checks.\n\nRegression priorities: denied permissions, cross-organization links, stale responses after switching, expired sessions, failed board moves, roadmap resizing, document upload limits and retry-safe AI imports.\n\nRelease evidence: acceptance criteria met, tests pass, peer review complete and documentation updated. Year-end QA remains open until the linked keyboard/performance work is accepted.\n",
            ),
            (
                "02",
                "Backup restore and demo operations.md",
                "# Backup, restore and demo operations\n\nBefore changing local demo data, run manage.py backup_database with the intended SQLite profile. Keep the matching document storage with the snapshot. Test a restore into a separate file before using it.\n\nStart the host API and frontend. Start the optional estimator API and worker only when a provider key and matching service tokens are configured. Never expose those credentials in screenshots.\n\nCheck application data integrity before the presentation. Simulated delivery history is not evidence of production deployment or real provider-generated estimates.\n",
            ),
            (
                "00",
                "AI estimation input requirements.md",
                "# Taskflow estimation input requirements\n\nPlan the next-quarter performance and accessibility increment.\n\nFunctional requirements:\n- Render a large backlog with filters and stable work-item selection.\n- Preserve project and organization context while navigating.\n- Expose per-column WIP and blocked work clearly.\n- Allow keyboard interaction with planning and work-item dialogs.\n\nNon-functional requirements:\n- Benchmark rendering with a documented data size and device profile.\n- Keep authorization checks on every API read and mutation.\n- Make failed requests recoverable without losing user input.\n- Cover denied access, slow responses and repeated submissions.\n\nUse this real text input to run the optional estimator during a demo. No generated AI result is prefilled.\n",
            ),
            (
                "02",
                "Presenter walkthrough.md",
                f"# Presenter walkthrough\n\nSelect Advirid Technologies and Taskflow-Project.\n\n1. Dashboard: explain the year's completion and current work.\n2. Team: show the lead developer and supporting demo contributors.\n3. Boards: open Taskflow · Product Delivery and the {self.months[-1][0]:%B %Y} sprint.\n4. Open an in-review story; inspect criteria, child tasks, comments and history.\n5. Follow the waiting story's blockers; distinguish related work from dependencies.\n6. Roadmap: inspect quarterly initiatives and monthly epics.\n7. Reports: compare eleven completed sprint velocities with current capacity.\n8. Releases: inspect a completed approval chain and the pending year-end acceptance.\n9. Documents: open the requirements, architecture and monthly review.\n10. Backlog: discuss next-quarter options without presenting them as shipped features.\n\nAll historical records are curated demonstration data as of {self.as_of}. Existing credentials and uploads are retained.\n",
            ),
        )
        for folder_key, name, content in contents:
            self.document(
                folders[folder_key],
                name,
                content,
                (
                    moment(self.begin)
                    if name != "Presenter walkthrough.md"
                    else self.cutoff
                ),
            )
        for index, ((start, end), phase, sprint) in enumerate(
            zip(self.months, PHASES, self.sprints)
        ):
            label, goal, features, retrospective = phase
            content = (
                f"# {sprint.name}\n\nWindow: {start} to {end}\nGoal: {goal}\nCapacity: {sprint.capacity_points} points\nDelivered: {sprint.velocity_points if sprint.is_closed else 'in progress'}\n\n## Feature scope\n"
                + "\n".join(f"- {feature[0]}: {feature[2]}" for feature in features)
                + f"\n\n## Regression focus\n{DEFECTS[index]}\n\n## Review\n{sprint.outcome_summary}\n\n## Retrospective\n{retrospective}\n\n## Release decision\n{'Simulated QA and product acceptance completed for the linked monthly release.' if sprint.is_closed else 'QA requested remaining keyboard/performance evidence; product approval is pending.'}\n"
            )
            self.document(
                folders["03"],
                f"{start:%Y-%m} sprint review and release notes.md",
                content,
                moment(end, 16) if sprint.is_closed else self.cutoff,
            )
        ResourceLink.objects.create(
            organization=organization,
            project=self.project,
            folder=folders["01"],
            owner=self.owner,
            name="Taskflow live API reference",
            url="http://127.0.0.1:8000/api/docs/",
        )

    def calendar(self):
        summer = next(
            (start for start, _ in self.months if start.month == 7), self.months[6][0]
        )
        year_end = self.months[-1][1]
        ProjectAbsence.objects.get_or_create(
            project=self.project,
            user=self.team[2],
            start_date=summer + timedelta(days=12),
            end_date=summer + timedelta(days=16),
            defaults={
                "kind": "vacation",
                "note": "Demo scenario: planned summer leave",
                "created_by": self.owner,
            },
        )
        ProjectAbsence.objects.get_or_create(
            project=self.project,
            user=self.team[5],
            start_date=year_end - timedelta(days=3),
            end_date=year_end - timedelta(days=2),
            defaults={
                "kind": "vacation",
                "note": "Demo scenario: planned year-end leave",
                "created_by": self.owner,
            },
        )
        ProjectHoliday.objects.get_or_create(
            project=self.project,
            name="Demo · Year-end team shutdown",
            start_date=year_end - timedelta(days=6),
            end_date=year_end - timedelta(days=5),
            defaults={"created_by": self.owner},
        )

    def summary(self):
        project = Project.objects.get(pk=self.project.pk)
        tasks = project.tasks.all()
        return {
            "organization": project.organization.name,
            "organization_id": project.organization_id,
            "project": project.name,
            "project_id": project.pk,
            "as_of": str(self.as_of),
            "sprints": project.sprints.count(),
            "closed_sprints": project.sprints.filter(is_closed=True).count(),
            "active_sprints": project.sprints.filter(is_active=True).count(),
            "work_items": tasks.count(),
            "statuses": dict(Counter(tasks.values_list("status", flat=True))),
            "work_types": dict(Counter(tasks.values_list("work_type", flat=True))),
            "comments": TaskComment.objects.filter(task__project=project).count(),
            "history_events": TaskHistory.objects.filter(task__project=project).count(),
            "project_members": project.memberships.count(),
            "documents": project.documents.count(),
            "releases": PlanningItem.objects.filter(
                kind="release", tasks__project=project
            )
            .distinct()
            .count(),
        }
