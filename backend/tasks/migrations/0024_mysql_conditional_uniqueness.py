from django.db import migrations


# A MySQL unique index permits multiple NULL values. The expressions are
# therefore NULL for rows outside each condition in the Django models.
INDEXES = (
    (
        "tasks_workflowstatus",
        "unique_shared_workflow_status_key",
        "((CASE WHEN project_id IS NULL THEN 1 END), `key`)",
    ),
    (
        "tasks_boardcolumn",
        "unique_project_board_column_key",
        "((CASE WHEN board_id IS NULL THEN project_id END), `key`)",
    ),
    (
        "tasks_boardcolumn",
        "unique_agile_board_column_key",
        "(board_id, `key`)",
    ),
    (
        "tasks_sprint",
        "unique_open_active_sprint_per_board",
        "((CASE WHEN is_active AND NOT is_closed THEN board_id END))",
    ),
)


def apply_mysql_indexes(apps, schema_editor):
    if schema_editor.connection.vendor != "mysql":
        return
    for table, index, key_parts in INDEXES:
        with schema_editor.connection.cursor() as cursor:
            existing = schema_editor.connection.introspection.get_constraints(cursor, table)
        if index not in existing:
            schema_editor.execute(f"CREATE UNIQUE INDEX {index} ON {table} {key_parts}")


def reverse_mysql_indexes(apps, schema_editor):
    if schema_editor.connection.vendor != "mysql":
        return
    for table, index, _ in reversed(INDEXES):
        schema_editor.execute(f"DROP INDEX {index} ON {table}")


class Migration(migrations.Migration):
    dependencies = [("tasks", "0023_task_task_project_rank_created_idx_and_more")]
    operations = [
        migrations.RunPython(apply_mysql_indexes, reverse_mysql_indexes, atomic=False),
    ]
