"""Create a bounded, repeatable two-year product delivery scenario."""

import json
import os
import secrets
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Q
from django.utils.text import slugify
from faker import Faker

from accounts.models import AuditEvent, Organization, OrganizationMembership, User
from accounts.organizations import organization_limit
from dashboard.company_history import COMPANIES, DEFECTS, STAGES, TEAM_ROLES
from documents.models import Document, Folder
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
from tasks.services.workflows import ensure_board_columns

ZONE = ZoneInfo("Europe/Stockholm")
VERSION = "company-history-v1"


def moment(day, hour=10):
    return datetime.combine(day, time(hour), ZONE)


def month_end(day):
    return (day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def scenario_graph(project, kind):
    graph = default_graph(project, kind)
    if kind == "story":
        transitions = [
            ("backlog", "todo"),
            ("backlog", "in_progress"),
            ("todo", "in_progress"),
            ("todo", "backlog"),
            ("in_progress", "review"),
            ("in_progress", "waiting"),
            ("in_progress", "todo"),
            ("review", "done"),
            ("review", "in_progress"),
            ("waiting", "in_progress"),
            ("waiting", "review"),
            ("done", "todo"),
        ]
        graph["edges"] = [
            {"source": source, "target": target} for source, target in transitions
        ]
    validate_graph(graph, kind)
    return graph


class Registry:
    """Keep immutable fixture identities outside business tables, including after renames."""

    def __init__(self, path, configuration):
        self.path = path
        self.configuration = configuration
        self.records = {}
        self.created = Counter()
        if path.exists():
            previous = json.loads(path.read_text(encoding="utf-8"))
            if previous["configuration"] != configuration:
                raise CommandError(
                    "This manifest belongs to another database or date window. Keep its original configuration when rerunning."
                )
            self.records = previous["records"]

    def ensure(self, model, key, lookup, defaults=None):
        label = model._meta.label_lower
        recorded = self.records.get(key)
        if recorded:
            if recorded["model"] != label:
                raise CommandError(f"Manifest model mismatch for {key}.")
            obj = model.objects.filter(pk=recorded["id"]).first()
            if obj is None:
                raise CommandError(
                    f"A previously generated record was deleted: {key}. Refusing to recreate it silently."
                )
            for field, expected in lookup.items():
                if field in {
                    "organization",
                    "project",
                    "board",
                    "sprint",
                    "user",
                    "release",
                }:
                    if getattr(obj, f"{field}_id") != expected.pk:
                        raise CommandError(
                            f"The scope of {key} changed. Refusing to modify another company or project."
                        )
            return obj, False
        matches = model.objects.filter(**lookup)
        if matches.count() > 1:
            raise CommandError(
                f"Ambiguous existing records for {key}; resolve duplicates before seeding."
            )
        obj = matches.first()
        created = obj is None
        if created:
            obj = model.objects.create(**lookup, **(defaults or {}))
            self.created[label] += 1
        self.records[key] = {"model": label, "id": obj.pk}
        return obj, created

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(
                {"configuration": self.configuration, "records": self.records},
                indent=2,
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        temporary.replace(self.path)


class Scenario:
    def __init__(self, registry, as_of, reviewer, progress=None):
        self.registry = registry
        self.as_of = as_of
        self.cutoff = moment(as_of, 16)
        anniversary = as_of.replace(year=as_of.year - 2)
        self.start = anniversary - timedelta(days=anniversary.weekday())
        self.current = (as_of - self.start).days // 14
        self.reviewer = reviewer
        self.history = []
        self.comments = []
        self.new_files = []
        self.new_tasks = set()
        self.new_members = set()
        self.progress = progress or (lambda message: None)

    def stamp(self, obj, created, updated=None):
        values = {}
        fields = {field.name for field in obj._meta.fields}
        if "created_at" in fields:
            values["created_at"] = created
        if "updated_at" in fields:
            values["updated_at"] = updated or created
        type(obj).objects.filter(pk=obj.pk).update(**values)
        for key, value in values.items():
            setattr(obj, key, value)

    def member(self, organization, user, role="member"):
        if not user.organizations.filter(
            pk=organization.pk
        ).exists() and user.organizations.count() >= organization_limit(user):
            raise CommandError(
                f"{user.email} has reached their organization limit ({organization_limit(user)}). Existing memberships will be preserved."
            )
        member, created = self.registry.ensure(
            OrganizationMembership,
            f"org-member:{organization.pk}:{user.pk}",
            {"organization": organization, "user": user},
            {"role": role},
        )
        if created:
            self.new_members.add(member.pk)
        if created and user.active_organization_id is None:
            User.objects.filter(pk=user.pk).update(active_organization=organization)
            user.active_organization = organization
        return member

    def comment(self, task, author, content, at):
        self.comments.append(
            (TaskComment(task=task, author=author, content=content), at)
        )

    def event(self, task, actor, action, changes, at):
        self.history.append(
            (TaskHistory(task=task, actor=actor, action=action, changes=changes), at)
        )

    def task(
        self,
        project,
        key,
        title,
        start,
        finish,
        *,
        actor,
        assignee,
        kind="story",
        parent=None,
        estimate="8",
        sprint=None,
        priority="medium",
        description="",
        tags=None,
    ):
        created_day = max(self.start, start - timedelta(days=10))
        if finish <= self.as_of:
            status = "done"
        elif start > self.as_of:
            status = "backlog"
        elif (finish - self.as_of).days <= 1:
            status = "review"
        else:
            status = "in_progress"
        started = moment(start) if start <= self.as_of else None
        completed = moment(finish, 15) if status == "done" else None
        updated = (
            completed or (self.cutoff - timedelta(hours=(sum(map(ord, key)) % 6)))
            if started
            else moment(created_day)
        )
        task, created = self.registry.ensure(
            Task,
            key,
            {"project": project, "title": title},
            {
                "description": description,
                "status": status,
                "work_type": kind,
                "priority": priority,
                "estimate": estimate,
                "parent": parent,
                "assignee": assignee,
                "created_by": actor,
                "sprint": sprint,
                "planned_start_date": start,
                "due_date": finish + timedelta(days=2),
                "started_at": started,
                "completed_at": completed,
                "rank": (start - self.start).days * 10 + sum(map(ord, key)) % 10,
                "ready_for_sprint": kind not in {"idea", "epic", "initiative"},
                "tags": tags or [],
                "definition_done": [
                    {**entry, "done": status == "done"}
                    for entry in default_definition_of_done()
                ],
            },
        )
        if created:
            self.new_tasks.add(task.pk)
            self.stamp(task, moment(created_day, 9), updated)
            self.event(
                task,
                actor,
                "created",
                {"title": {"new": title}, "status": {"new": "backlog"}},
                task.created_at,
            )
            if started:
                self.event(
                    task,
                    actor,
                    "updated",
                    {"status": {"old": "backlog", "new": "todo"}},
                    max(task.created_at, started - timedelta(days=1)),
                )
                self.event(
                    task,
                    assignee or actor,
                    "updated",
                    {"status": {"old": "todo", "new": "in_progress"}},
                    started,
                )
            if status in {"done", "review"}:
                reviewed = max(
                    started + timedelta(hours=1),
                    (completed or self.cutoff) - timedelta(days=1),
                )
                self.event(
                    task,
                    actor,
                    "updated",
                    {"status": {"old": "in_progress", "new": "review"}},
                    reviewed,
                )
            if completed:
                self.event(
                    task,
                    actor,
                    "updated",
                    {"status": {"old": "review", "new": "done"}},
                    completed,
                )
        return task, created

    def sprint_for(self, sprints, start, finish):
        # A carried item moves as the same task, rather than being copied into the next sprint.
        index = (
            (finish - self.start).days // 14
            if finish <= self.as_of
            else max(self.current, (start - self.start).days // 14)
        )
        return sprints[index] if 0 <= index < len(sprints) else None

    def rollup(self, parent, children, created):
        if not created:
            return
        started = [item.started_at for item in children if item.started_at]
        complete = all(item.status == "done" for item in children)
        values = {
            "status": "done" if complete else "in_progress" if started else "backlog",
            "started_at": min(started) if started else None,
            "completed_at": (
                max(item.completed_at for item in children) if complete else None
            ),
            "updated_at": max(item.updated_at for item in children),
            "definition_done": [
                {**entry, "done": complete} for entry in default_definition_of_done()
            ],
        }
        Task.objects.filter(pk=parent.pk).update(**values)
        # Parent rollups have no invented transitions through review on a future date.
        self.history = [
            (event, at)
            for event, at in self.history
            if event.task_id != parent.pk or event.action == "created"
        ]
        if started:
            self.event(
                parent,
                parent.created_by,
                "updated",
                {"status": {"old": "backlog", "new": values["status"]}},
                values["updated_at"],
            )
        for key, value in values.items():
            setattr(parent, key, value)

    def people(self, company_key, configuration):
        faker = Faker(configuration["locale"])
        faker.seed_instance(20241125 + (1 if company_key == "amazon" else 2))
        result = []
        for index in range(40):
            first, last = faker.first_name(), faker.last_name()
            role, department, _ = TEAM_ROLES[index % 8]
            email = f"{slugify(first)}.{slugify(last)}.{index + 1}@{company_key}.example.test"
            person, created = self.registry.ensure(
                User,
                f"{company_key}:person:{index}",
                {"email": email},
                {
                    "first_name": first,
                    "last_name": last,
                    "job_title": role,
                    "department": department,
                    "about_me": f"Fictional {role.lower()} in the {configuration['name']} product-development scenario.",
                    "account_type": "organization",
                    "date_joined": moment(self.start - timedelta(days=14)),
                },
            )
            if created:
                person.set_unusable_password()
                person.save(update_fields=["password"])
            result.append(person)
        return result

    def company(self, key, configuration):
        people = self.people(key, configuration)
        registered = f"{key}:organization" in self.registry.records
        aliases = Q(name__iexact=configuration["name"])
        if key == "ramp":
            aliases |= Q(name__iexact="RAMP Technologies")
        existing = Organization.objects.filter(aliases)
        if not registered and existing.count() > 1:
            raise CommandError(
                f"More than one {configuration['name']} organization exists; choose the intended organization before seeding."
            )
        organization = existing.first()
        if not registered and organization and organization.projects.exists():
            raise CommandError(
                f"{organization.name} is not empty and has no matching manifest. Refusing to mix scenarios or create duplicates."
            )
        organization, created = self.registry.ensure(
            Organization,
            f"{key}:organization",
            (
                {"pk": organization.pk}
                if organization
                else {"name": configuration["name"]}
            ),
            {"owner": people[0]},
        )
        if created or not registered:
            self.stamp(organization, moment(self.start, 8))
        for index, person in enumerate(people):
            self.member(organization, person, "admin" if index % 8 == 0 else "member")
        self.member(organization, self.reviewer, "admin")
        owner = organization.owner
        if owner:
            self.member(organization, owner)
        roles = {
            name: ProjectRole.objects.get_or_create(role_name=name)[0]
            for name in ("owner", "admin", "member")
        }
        company_tasks = []
        project_rows = []
        latest = []
        for project_index, specification in enumerate(configuration["projects"]):
            code, name, purpose, features, future = specification
            self.progress(f"Preparing {configuration['name']} / {name}")
            squad = people[project_index * 8 : project_index * 8 + 8]
            project_key = f"{key}:{code}"
            project, project_created = self.registry.ensure(
                Project,
                project_key,
                {"organization": organization, "name": name},
                {
                    "description": f"{purpose}. Owned by the {name} squad; discovery, delivery, quality and operational follow-through share one backlog.",
                    "expected_start_date": self.start,
                    "end_date": None,
                },
            )
            if project_created:
                self.stamp(project, moment(self.start, 9), self.cutoff)
            project_rows.append(project)
            for index, person in enumerate(squad):
                member, member_created = self.registry.ensure(
                    ProjectMembership,
                    f"{project_key}:member:{person.pk}",
                    {"project": project, "user": person},
                    {
                        "role": roles[
                            (
                                "owner"
                                if index == 0
                                else "admin" if index == 1 else "member"
                            )
                        ]
                    },
                )
                if member_created:
                    self.stamp(member, moment(self.start))
            for administrator in {self.reviewer, owner} - {None} - set(squad):
                self.registry.ensure(
                    ProjectMembership,
                    f"{project_key}:member:{administrator.pk}",
                    {"project": project, "user": administrator},
                    {"role": roles["admin"]},
                )
            board, board_created = self.registry.ensure(
                AgileBoard,
                f"{project_key}:board",
                {"project": project, "name": f"{code} · Delivery"},
                {"board_type": "scrum", "owner": squad[1], "description": purpose},
            )
            if board_created:
                board.members.set(squad)
                self.stamp(board, moment(self.start))
                ensure_board_columns(board)
            for kind in ("story", "release"):
                graph, graph_created = self.registry.ensure(
                    ProjectWorkflowGraph,
                    f"{project_key}:workflow:{kind}",
                    {"project": project, "kind": kind},
                    {"graph": scenario_graph(project, kind), "updated_by": squad[1]},
                )
                if graph_created:
                    ProjectWorkflowGraph.objects.filter(pk=graph.pk).update(
                        updated_at=moment(self.start)
                    )
            self.capacity_calendar(project_key, project, squad)
            sprints, new_sprints = self.sprints(project_key, project, board, squad)
            initiative, initiative_created = self.task(
                project,
                f"{project_key}:initiative",
                f"{name} product roadmap",
                self.start,
                self.as_of + timedelta(days=30),
                actor=squad[0],
                assignee=squad[0],
                kind="initiative",
                estimate="",
                description=purpose,
            )
            epics = []
            work = []
            previous = {}
            for stage_index, (stage, title_template, actions) in enumerate(STAGES):
                phase_start = self.start + timedelta(days=stage_index * 91)
                epic, epic_created = self.task(
                    project,
                    f"{project_key}:phase:{stage_index}",
                    f"{stage} · {name}",
                    phase_start,
                    phase_start + timedelta(days=100),
                    actor=squad[0],
                    assignee=squad[1],
                    kind="epic",
                    parent=initiative,
                    estimate="",
                    description=f"Quarter {stage_index + 1}: {purpose.lower()}. Deliver the distinct {stage.lower()} outcomes and document acceptance evidence.",
                )
                stage_tasks = []
                for feature_index, feature in enumerate(features):
                    start = phase_start + timedelta(days=feature_index * 8)
                    finish = start + timedelta(
                        days=7 + (feature_index + stage_index) % 5
                    )
                    story_key = f"{project_key}:story:{stage_index}:{feature_index}"
                    title = title_template.format(feature=feature)
                    assignee = squad[2 + feature_index % 4]
                    story, story_created = self.task(
                        project,
                        story_key,
                        title,
                        start,
                        finish,
                        actor=squad[0],
                        assignee=assignee,
                        parent=epic,
                        sprint=self.sprint_for(sprints, start, finish),
                        estimate=str((5, 8, 13)[feature_index % 3]),
                        priority="high" if feature_index < 3 else "medium",
                        tags=[slugify(feature), slugify(stage)],
                        description=f"Outcome: {purpose}.\n\nScope: {title}.\n\nAcceptance criteria:\n- {actions[0]} for {feature}.\n- {actions[1]} with project-scoped access.\n- {actions[2]} and record evidence.\n- Preserve existing accepted behavior; provide a useful failure state.\n\nRollout: feature-gated verification followed by a monitored rollout. Engineering and QA share the same work item through review.",
                    )
                    if story_created:
                        if feature_index in previous:
                            story.blocked_by.add(previous[feature_index])
                        (
                            self.comment(
                                story,
                                squad[1],
                                f"Implementation review: keep the {feature} contract consistent with the accepted {stage.lower()} scope. {actions[0]} before requesting QA.",
                                min(
                                    story.updated_at, moment(start) + timedelta(days=1)
                                ),
                            )
                            if start <= self.as_of
                            else None
                        )
                        if story.status == "done":
                            self.comment(
                                story,
                                squad[6],
                                f"QA accepted: {actions[2].lower()} completed for {feature}. The successful flow, a denied-access case and retry behavior match the acceptance criteria.",
                                story.completed_at - timedelta(hours=1),
                            )
                        if story.sprint and story.sprint.start_date > start:
                            self.event(
                                story,
                                squad[1],
                                "updated",
                                {
                                    "sprint": {
                                        "old": sprints[
                                            (start - self.start).days // 14
                                        ].pk,
                                        "new": story.sprint_id,
                                    }
                                },
                                moment(story.sprint.start_date, 9),
                            )
                    previous[feature_index] = story
                    stage_tasks.append(story)
                    work.append(story)
                    for action_index, action in enumerate(actions):
                        child_start = start + timedelta(days=action_index)
                        child_finish = finish - timedelta(days=2 - action_index)
                        child, _ = self.task(
                            project,
                            f"{story_key}:work:{action_index}",
                            f"{action}: {feature} ({stage})",
                            child_start,
                            child_finish,
                            actor=squad[1],
                            assignee=squad[(2, 4, 6)[action_index]],
                            kind="task",
                            parent=story,
                            estimate="",
                            sprint=self.sprint_for(sprints, child_start, child_finish),
                            tags=[slugify(feature)],
                            description=f"Implementation work for: {title}.\n\nDeliverable: {action} for {feature}. Attach evidence in the parent story's review discussion; do not create another copy of the requirement.",
                        )
                        work.append(child)
                    if feature_index % 2 == 0:
                        bug_start, bug_finish = start + timedelta(
                            days=4
                        ), finish + timedelta(days=3)
                        bug, bug_created = self.task(
                            project,
                            f"{story_key}:bug",
                            f"{feature.capitalize()}: {DEFECTS[stage_index]}",
                            bug_start,
                            bug_finish,
                            actor=squad[6],
                            assignee=squad[2 + feature_index % 2],
                            kind="bug",
                            parent=epic,
                            estimate="3",
                            sprint=self.sprint_for(sprints, bug_start, bug_finish),
                            priority="high",
                            tags=["regression", slugify(feature)],
                            description=f"Observed during {stage.lower()} verification of {feature}.\n\nReproduction:\n1. Open the {feature} workflow as an authorized user.\n2. Exercise the boundary case: {DEFECTS[stage_index]}.\n3. Compare the persisted value with the visible result.\n\nExpected: the operation is consistent, traceable and safe to retry. Add a regression covering this case before closing.",
                        )
                        if bug_created:
                            bug.related_tasks.add(story)
                            if bug_start <= self.as_of:
                                self.comment(
                                    bug,
                                    squad[6],
                                    f"Triage: reproduced against the {stage.lower()} delivery of {feature}. Add this boundary case to the regression pack; verify the stored result as well as the UI.",
                                    moment(bug_start, 14),
                                )
                        work.append(bug)
                    if feature_index % 4 == 0:
                        extra_start, extra_finish = finish + timedelta(
                            days=2
                        ), finish + timedelta(days=7)
                        extra, _ = self.task(
                            project,
                            f"{story_key}:follow-up",
                            f"Clarify operator feedback for {feature} after {stage.lower()} review",
                            extra_start,
                            extra_finish,
                            actor=squad[0],
                            assignee=squad[4],
                            kind="enhancement",
                            parent=epic,
                            estimate="2",
                            sprint=self.sprint_for(sprints, extra_start, extra_finish),
                            tags=["product-feedback"],
                            description=f"Follow-up to {title}: make the result, next action and recovery guidance explicit for the operator. This is a usability refinement, not a duplicate implementation of the parent capability.",
                        )
                        work.append(extra)
                spike_start, spike_finish = phase_start, phase_start + timedelta(days=4)
                spike, _ = self.task(
                    project,
                    f"{project_key}:research:{stage_index}",
                    f"Evaluate {stage.lower()} trade-offs for {features[stage_index]}",
                    spike_start,
                    spike_finish,
                    actor=squad[0],
                    assignee=squad[1],
                    kind="spike",
                    parent=epic,
                    estimate="3",
                    sprint=self.sprint_for(sprints, spike_start, spike_finish),
                    description=f"Compare two implementation options for {features[stage_index]}. Record maintenance cost, failure modes, testability and the chosen approach in the architecture decision log. Timebox discovery to four working days.",
                )
                work.append(spike)
                self.rollup(epic, stage_tasks, epic_created)
                epics.append(epic)
            self.rollup(initiative, epics, initiative_created)
            latest.append(previous[11])
            for index, opportunity in enumerate(future):
                for discovery in (True, False):
                    offset = 21 + index * 7 + int(not discovery) * 7
                    start = self.as_of + timedelta(days=offset)
                    item, item_created = self.task(
                        project,
                        f"{project_key}:next:{index}:{discovery}",
                        f"{'Explore' if discovery else 'Define acceptance criteria for'} {opportunity}",
                        start,
                        start + timedelta(days=7),
                        actor=squad[0],
                        assignee=None if discovery else squad[0],
                        kind="idea" if discovery else "story",
                        estimate="" if discovery else "5",
                        parent=initiative,
                        description=f"Next-cycle opportunity: {opportunity}. Validate user demand, data ownership and rollout dependencies before committing implementation. {purpose}.",
                        tags=["next-cycle"],
                    )
                    if item_created:
                        Task.objects.filter(pk=item.pk).update(
                            created_at=self.cutoff - timedelta(days=index + 1),
                            updated_at=self.cutoff - timedelta(days=index + 1),
                            ready_for_sprint=not discovery,
                        )
                        item.created_at = self.cutoff - timedelta(days=index + 1)
                        self.history = [
                            (event, item.created_at if event.task_id == item.pk else at)
                            for event, at in self.history
                        ]
                    work.append(item)
            for sprint in new_sprints:
                points = sum(
                    int(item.estimate or 0)
                    for item in work
                    if item.sprint_id == sprint.pk and item.status == "done"
                )
                Sprint.objects.filter(pk=sprint.pk).update(
                    velocity_points=points if sprint.is_closed else None
                )
            self.documents(project_key, project, squad[0], purpose, features)
            self.current_intake(project_key, squad, sprints[self.current])
            if key == "ramp":
                self.pilot_followups(project_key, squad, sprints[self.current])
            company_tasks.extend(work)
        # Directed cross-team handoffs are a chain, never a cyclic ring of blockers.
        for index in range(1, len(latest)):
            task, dependency = latest[index], latest[index - 1]
            if (
                task.status != "done"
                and dependency.status != "done"
                and task.pk in self.new_tasks
            ):
                if not task.blocked_by.filter(pk=dependency.pk).exists():
                    task.blocked_by.add(dependency)
                    since = self.cutoff - timedelta(days=1)
                    Task.objects.filter(pk=task.pk).update(
                        status="waiting",
                        blocked=True,
                        blocked_since=since,
                        escalated=index == 3,
                        due_date=self.as_of - timedelta(days=1),
                        updated_at=since,
                    )
                    self.event(
                        task,
                        task.assignee,
                        "updated",
                        {
                            "status": {"old": task.status, "new": "waiting"},
                            "blocked": {"old": False, "new": True},
                        },
                        since,
                    )
                    self.comment(
                        task,
                        task.assignee,
                        f"Cross-team handoff: waiting for acceptance evidence on '{dependency.title}'. Keep this work item in place; resume it when the dependency is accepted.",
                        since,
                    )
        self.planning(key, organization, people, company_tasks)
        for person in [*people, self.reviewer]:
            membership = OrganizationMembership.objects.get(
                organization=organization, user=person
            )
            if (
                membership.pk in self.new_members
                and membership.default_project_id is None
            ):
                index = people.index(person) // 8 if person in people else 0
                membership.default_project = project_rows[index]
                membership.save(update_fields=["default_project"])
        return organization

    def current_intake(self, key, people, sprint):
        for index in (0, 1):
            task = Task.objects.get(
                pk=self.registry.records[f"{key}:next:{index}:False"]["id"]
            )
            at = self.cutoff - timedelta(hours=2 - index)
            event, added = self.registry.ensure(
                TaskHistory,
                f"{key}:intake:{index}",
                {"task": task, "action": "planned"},
                {
                    "actor": people[0],
                    "changes": {
                        "status": {"old": "backlog", "new": "todo"},
                        "sprint": {"old": None, "new": sprint.pk},
                    },
                },
            )
            if added:
                Task.objects.filter(pk=task.pk).update(
                    status="todo",
                    sprint=sprint,
                    assignee=people[1 + index],
                    planned_start_date=self.as_of + timedelta(days=1),
                    due_date=self.as_of + timedelta(days=8 + index),
                    updated_at=at,
                )
                self.stamp(event, at)

    def pilot_followups(self, key, people, sprint):
        # HRMS pilot acceptance uncovers two regressions per squad. Reopen the
        # original defect with a traceable transition, rather than copying it.
        for index in (4, 8):
            task = Task.objects.get(
                pk=self.registry.records[f"{key}:story:7:{index}:bug"]["id"]
            )
            at = self.cutoff - timedelta(days=3, hours=2)
            event, added = self.registry.ensure(
                TaskHistory,
                f"{key}:pilot-feedback:{index}",
                {"task": task, "action": "reopened"},
                {
                    "actor": people[6],
                    "changes": {
                        "status": {"old": "done", "new": "todo"},
                        "reason": "The HRMS pilot reproduced the defect for a manager delegating an approval during leave.",
                    },
                },
            )
            if added:
                if task.completed_at is None or task.completed_at >= at:
                    raise CommandError(
                        "Pilot follow-up must happen after the original acceptance."
                    )
                reviewed = index == 8
                updated = at + timedelta(hours=2 if reviewed else 1)
                Task.objects.filter(pk=task.pk).update(
                    status="review" if reviewed else "in_progress",
                    completed_at=None,
                    sprint=sprint,
                    updated_at=updated,
                    due_date=self.as_of - timedelta(days=1),
                    definition_done=default_definition_of_done(),
                )
                self.stamp(event, at)
                self.event(
                    task,
                    task.assignee,
                    "updated",
                    {"status": {"old": "todo", "new": "in_progress"}},
                    at + timedelta(hours=1),
                )
                if reviewed:
                    self.event(
                        task,
                        people[6],
                        "updated",
                        {"status": {"old": "in_progress", "new": "review"}},
                        updated,
                    )
                self.comment(
                    task,
                    people[6],
                    "Pilot follow-up: the manager-delegation case reproduced this previously accepted defect. Keep the same issue, extend its regression coverage and obtain a fresh QA sign-off.",
                    updated,
                )

    def capacity_calendar(self, key, project, people):
        for year in range(self.start.year, self.as_of.year + 1):
            for name, month, day in (
                ("Year-end company break", 12, 25),
                ("New-year company break", 1, 1),
            ):
                when = date(year, month, day)
                if when >= self.start:
                    self.registry.ensure(
                        ProjectHoliday,
                        f"{key}:holiday:{when}",
                        {
                            "project": project,
                            "name": name,
                            "start_date": when,
                            "end_date": when,
                        },
                        {"created_by": people[0]},
                    )
            if year > self.start.year:
                for index, person in enumerate(people):
                    start = date(year, 7, 6) + timedelta(days=(index % 4) * 7)
                    absence, created = self.registry.ensure(
                        ProjectAbsence,
                        f"{key}:leave:{year}:{index}",
                        {
                            "project": project,
                            "user": person,
                            "kind": "vacation",
                            "start_date": start,
                            "end_date": start + timedelta(days=4),
                        },
                        {
                            "created_by": person,
                            "note": "Approved summer leave; capacity reduced for the affected sprint.",
                        },
                    )
                    if created:
                        self.stamp(
                            absence,
                            min(self.cutoff, moment(start - timedelta(days=30))),
                        )

    def sprints(self, key, project, board, people):
        result, created_rows = [], []
        for index in range(self.current + 3):
            start = self.start + timedelta(days=index * 14)
            end = start + timedelta(days=13)
            stage = STAGES[min(7, (start - self.start).days // 91)][0]
            sprint, created = self.registry.ensure(
                Sprint,
                f"{key}:sprint:{index}",
                {
                    "project": project,
                    "board": board,
                    "name": f"Sprint {index + 1:02d} · {start:%d %b %Y}",
                },
                {
                    "start_date": start,
                    "end_date": end,
                    "is_active": index == self.current,
                    "is_closed": index < self.current,
                    "capacity_points": sum(role[2] for role in TEAM_ROLES),
                    "goal": f"{stage}: deliver the next accepted {project.name.lower()} increment.",
                    "outcome_summary": (
                        f"Accepted work is linked to the sprint; incomplete items carried forward as the same records. {'Capacity adjusted for summer leave.' if start.month == 7 else 'Peer review and QA evidence recorded before closure.'}"
                        if index < self.current
                        else ""
                    ),
                    "retrospective": (
                        (
                            "Keep small acceptance slices; review dependencies before commitment.",
                            "Improve handoff notes; reserve capacity for regression fixes.",
                            "Retain the release checklist; reduce work carried between sprints.",
                        )[index % 3]
                        if index < self.current
                        else ""
                    ),
                },
            )
            if created:
                self.stamp(
                    sprint,
                    min(
                        self.cutoff, moment(max(self.start, start - timedelta(days=7)))
                    ),
                )
                created_rows.append(sprint)
            for member_index, person in enumerate(people):
                self.registry.ensure(
                    SprintMemberCapacity,
                    f"{key}:sprint:{index}:capacity:{member_index}",
                    {"sprint": sprint, "user": person},
                    {
                        "baseline_points": TEAM_ROLES[member_index][2],
                        "allocation_percent": (
                            80 if start.month == 7 and member_index % 2 else 100
                        ),
                    },
                )
            result.append(sprint)
        return result, created_rows

    def documents(self, key, project, owner, purpose, features):
        folder, created = self.registry.ensure(
            Folder,
            f"{key}:folder",
            {
                "organization": project.organization,
                "project": project,
                "name": "Product & delivery",
                "parent": None,
            },
            {"owner": owner},
        )
        if created:
            self.stamp(folder, moment(self.start))
        contents = {
            "Product brief.txt": f"{project.name}\n\nOutcome: {purpose}.\n\nCapabilities\n"
            + "\n".join(f"- {feature}" for feature in features)
            + "\n\nDelivery policy: one requirement, one owner, linked implementation tasks, acceptance evidence before closure.\n",
            "Architecture decision log.txt": f"{project.name} decision log\n\n{self.start}: define project-scoped access and explicit service contracts.\n{self.start + timedelta(days=180)}: introduce retry-safe operations and operator feedback after pilot findings.\n{self.start + timedelta(days=545)}: retain existing contracts while adding performance baselines, recovery rehearsals and actionable monitoring.\n",
            "Release acceptance checklist.txt": f"{project.name} release checklist\n\n- Verify linked work and acceptance evidence.\n- Run regression and access-boundary checks.\n- Confirm data migration and rollback procedure.\n- Review dashboards and support runbook.\n- Obtain quality and product sign-off before release closure.\n\nReviewed for the delivery window ending {self.as_of}.\n",
        }
        for name, content in contents.items():
            document, added = self.registry.ensure(
                Document,
                f"{key}:document:{name}",
                {
                    "organization": project.organization,
                    "project": project,
                    "folder": folder,
                    "name": name,
                },
                {
                    "owner": owner,
                    "content_type": "text/plain",
                    "size": len(content.encode()),
                },
            )
            if added:
                document.file.save(name, ContentFile(content.encode()), save=True)
                self.new_files.append((document.file.storage, document.file.name))
                self.stamp(document, moment(self.start), self.cutoff)

    def planning(self, key, organization, people, tasks):
        goals = []
        for index, (stage, _, _) in enumerate(STAGES):
            start = self.start + timedelta(days=index * 91)
            target = start + timedelta(days=100)
            status = "done" if target < self.as_of else "in_progress"
            goal, created = self.registry.ensure(
                PlanningItem,
                f"{key}:goal:{index}",
                {
                    "organization": organization,
                    "kind": "goal",
                    "name": f"{stage} outcomes · {organization.name}",
                },
                {
                    "description": f"Deliver the accepted {stage.lower()} increment across the five product squads with traceable quality evidence.",
                    "target_date": target,
                    "status": status,
                    "created_by": people[0],
                },
            )
            if created:
                goal.tasks.set(
                    item
                    for item in tasks
                    if item.work_type == "story"
                    and start <= item.planned_start_date < start + timedelta(days=91)
                )
                self.stamp(goal, moment(start), min(self.cutoff, moment(target)))
            goals.append(goal)
            milestone, created = self.registry.ensure(
                PlanningItem,
                f"{key}:milestone:{index}",
                {
                    "organization": organization,
                    "kind": "milestone",
                    "name": f"{stage} readiness review",
                },
                {
                    "description": "Confirm accepted scope, outstanding risks and the next delivery decision.",
                    "target_date": target,
                    "status": status,
                    "created_by": people[0],
                },
            )
            if created:
                milestone.tasks.set(goal.tasks.all())
                self.stamp(milestone, moment(start), min(self.cutoff, moment(target)))
        first_month = (self.start.replace(day=1) + timedelta(days=32)).replace(day=1)
        for index in range(24):
            absolute = first_month.year * 12 + first_month.month - 1 + index
            start = date(absolute // 12, absolute % 12 + 1, 1)
            target = month_end(start)
            done = target < self.as_of
            release, created = self.registry.ensure(
                PlanningItem,
                f"{key}:release:{index}",
                {
                    "organization": organization,
                    "kind": "release",
                    "name": f"{organization.name} · {start:%Y.%m} product increment",
                },
                {
                    "description": "Monthly accepted product increment; linked tasks remain the single source of truth for delivered scope.",
                    "target_date": target,
                    "status": "done" if done else "in_progress",
                    "created_by": people[0],
                },
            )
            if created:
                linked = [
                    item
                    for item in tasks
                    if (
                        item.completed_at
                        and start <= item.completed_at.date() <= target
                    )
                    or (not done and item.started_at and item.status != "done")
                ]
                release.tasks.set(linked)
                release.release_goals.set(
                    [goals[min(7, max(0, (target - self.start).days // 91))]]
                )
                self.stamp(release, moment(start), min(self.cutoff, moment(target, 16)))
            for position, (name, approver) in enumerate(
                (
                    ("Quality acceptance", people[6]),
                    ("Product release approval", people[0]),
                ),
                1,
            ):
                self.registry.ensure(
                    ReleaseApproval,
                    f"{key}:release:{index}:approval:{position}",
                    {"release": release, "position": position},
                    {
                        "name": name,
                        "approver": approver,
                        "status": "approved" if done else "pending",
                        "decided_at": moment(target, 13 + position) if done else None,
                        "note": (
                            "Linked acceptance evidence and rollback readiness reviewed."
                            if done
                            else "Awaiting completion of the release acceptance checklist."
                        ),
                    },
                )
            audit, audit_created = self.registry.ensure(
                AuditEvent,
                f"{key}:release:{index}:audit",
                {
                    "organization": organization,
                    "entity_type": "projects.planningitem",
                    "entity_id": str(release.pk),
                    "action": "created",
                },
                {"actor": people[0], "summary": release.name},
            )
            if audit_created:
                self.stamp(audit, moment(start))

    def flush_activity(self):
        for model, records in (
            (TaskHistory, self.history),
            (TaskComment, self.comments),
        ):
            objects = [obj for obj, _ in records]
            model.objects.bulk_create(objects, batch_size=500)
            for obj, at in records:
                obj.created_at = at
                if model is TaskComment:
                    obj.updated_at = at
            model.objects.bulk_update(
                objects,
                (
                    ["created_at", "updated_at"]
                    if model is TaskComment
                    else ["created_at"]
                ),
                batch_size=500,
            )


class Command(BaseCommand):
    help = "Preview or seed fictional Amazon and RAMP product history. Preserves existing unrelated data and human edits on rerun."

    def add_arguments(self, parser):
        parser.add_argument("--as-of", default="2026-11-26")
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--manifest", type=Path)
        parser.add_argument("--access-file", type=Path)

    def handle(self, *args, **options):
        try:
            as_of = date.fromisoformat(options["as_of"])
        except ValueError as error:
            raise CommandError("Use --as-of YYYY-MM-DD.") from error
        if not options["apply"]:
            self.stdout.write(
                json.dumps(
                    {
                        "fictional": True,
                        "as_of": str(as_of),
                        "companies": [
                            {
                                "name": item["name"],
                                "development_people": 40,
                                "projects": 5,
                                "work_items": 2405,
                                "boards": 5,
                                "releases": 24,
                                "goals": 8,
                                "milestones": 8,
                                "documents": 15,
                            }
                            for item in COMPANIES.values()
                        ],
                        "writes": 0,
                    },
                    indent=2,
                )
            )
            return
        if not settings.DEBUG or connection.vendor != "sqlite":
            raise CommandError(
                "This synthetic history command is restricted to local development/test SQLite databases."
            )
        path = (
            options["manifest"]
            or settings.BASE_DIR / ".artifacts" / f"{VERSION}-{settings.DATA_ENV}.json"
        )
        access_path = (
            options["access_file"]
            or settings.BASE_DIR / "COMPANY-HISTORY-ACCESS.local.md"
        )
        registry = Registry(
            path,
            {
                "version": VERSION,
                "as_of": str(as_of),
                "database": str(connection.settings_dict["NAME"]),
                "people_per_company": 40,
            },
        )
        scenario = None
        password = None
        try:
            with transaction.atomic():
                reviewer, created = registry.ensure(
                    User,
                    "reviewer",
                    {"email": "portfolio.reviewer@taskflow.example.test"},
                    {
                        "first_name": "Portfolio",
                        "last_name": "Reviewer",
                        "job_title": "Scenario reviewer",
                        "account_type": "organization",
                    },
                )
                if created:
                    password = os.environ.get(
                        "COMPANY_HISTORY_PASSWORD"
                    ) or secrets.token_urlsafe(20)
                    reviewer.set_password(password)
                    reviewer.save(update_fields=["password"])
                scenario = Scenario(
                    registry, as_of, reviewer, progress=self.stderr.write
                )
                organizations = [
                    scenario.company(key, specification)
                    for key, specification in COMPANIES.items()
                ]
                scenario.flush_activity()
        except Exception:
            if scenario:
                for storage, name in scenario.new_files:
                    storage.delete(name)
            raise
        registry.save()
        if password:
            access_path.parent.mkdir(parents=True, exist_ok=True)
            access_path.write_text(
                f"# Fictional company history access\n\nEmail: {reviewer.email}\nPassword: {password}\n\nCompanies: Amazon and RAMP Technologies Pvt Ltd.\nThe reviewer is an administrative account, outside each 40-person development team.\nExisting accounts and organization memberships were preserved.\n",
                encoding="utf-8",
            )
        summary = {
            "as_of": str(as_of),
            "manifest": str(path),
            "access_file": str(access_path),
            "new_records": dict(registry.created),
            "companies": [],
        }
        for organization in organizations:
            work = Task.objects.filter(project__organization=organization)
            summary["companies"].append(
                {
                    "id": organization.pk,
                    "name": organization.name,
                    "development_people": 40,
                    "projects": organization.projects.count(),
                    "boards": AgileBoard.objects.filter(
                        project__organization=organization
                    ).count(),
                    "sprints": Sprint.objects.filter(
                        project__organization=organization
                    ).count(),
                    "work_items": work.count(),
                    "completed": work.filter(status="done").count(),
                    "open": work.exclude(status="done").count(),
                    "history_events": TaskHistory.objects.filter(task__in=work).count(),
                    "comments": TaskComment.objects.filter(task__in=work).count(),
                    "documents": organization.documents.count(),
                    "releases": organization.planning_items.filter(
                        kind="release"
                    ).count(),
                }
            )
        report = path.with_name(path.stem + "-summary.json")
        report.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        self.stdout.write(json.dumps(summary, indent=2))
