from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from projects.access import visible_projects
from tasks.models import Task, TaskHistory
from tasks.selectors import (
    accessible_task_ids_exist,
    is_active_project_member,
    project_has_workflow_status,
)


@transaction.atomic
def sync_feature_stories(feature, stories):
    if stories is None:
        return
    story_ids = [story.pk for story in stories]
    current_stories = list(
        Task.objects.select_for_update().filter(pk__in=story_ids).order_by("pk")
    )
    if any(
        story.project_id != feature.project_id
        or story.work_type != "story"
        or story.parent_id not in (None, feature.pk)
        for story in current_stories
    ):
        raise ValidationError(
            {
                "story_ids": "A selected story was assigned to another feature. Refresh and try again."
            }
        )
    Task.objects.filter(parent=feature, work_type="story").exclude(
        pk__in=story_ids
    ).update(parent=None)
    Task.objects.filter(pk__in=story_ids).update(parent=feature)
    getattr(feature, "_prefetched_objects_cache", {}).pop("children", None)


@transaction.atomic
def create_task(*, project, actor, validated_data, accessible_projects=None):
    values = dict(validated_data)
    values.pop("project_id", None)
    dependencies = values.pop("blocked_by", [])
    related = values.pop("related_tasks", [])
    stories = values.pop("story_ids", None)

    from tasks.services.workflows import ensure_default_columns

    ensure_default_columns(project)
    if not project_has_workflow_status(project, values.get("status", "backlog")):
        raise ValidationError({"status": "Choose a column configured for this project."})

    assignee = values.get("assignee")
    if assignee and not is_active_project_member(project, assignee):
        raise ValidationError({"assignee": "Choose a current member of this project."})
    sprint = values.get("sprint")
    if sprint and sprint.project_id != project.pk:
        raise ValidationError({"sprint": "Choose a sprint from this project."})

    if accessible_projects is None:
        accessible_projects = visible_projects(actor)
    linked_ids = {item.pk for item in (*dependencies, *related)}
    if linked_ids and not accessible_task_ids_exist(linked_ids, accessible_projects):
        raise ValidationError(
            {"blocked_by": "Dependencies must be work items in projects you can access."}
        )
    parent = values.get("parent")
    if parent and (
        parent.project_id != project.pk
        or parent.work_type not in ("epic", "initiative", "enhancement")
    ):
        raise ValidationError(
            {"parent": "Choose a feature, epic or initiative from this project."}
        )

    if values.get("blocked"):
        values["blocked_since"] = timezone.now()
    task = Task.objects.create(project=project, created_by=actor, **values)
    task.blocked_by.set(dependencies)
    task.related_tasks.set(related)
    sync_feature_stories(task, stories)
    TaskHistory.objects.create(
        task=task,
        actor=actor,
        action="created",
        changes={"title": {"new": task.title}, "status": {"new": task.status}},
    )
    return task
