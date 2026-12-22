-- Optional starter records for the main Taskflow backend, MySQL 8.4.
-- First create the schema with migrate OR initial_data.sql, then create an account
-- with Django's createsuperuser command or the application registration screen.
-- Edit the email below to that account's actual email. No passwords are stored here.
-- Run in a dedicated connection as the RDS administrator, with no open transaction.
-- Requires CREATE ROUTINE, ALTER ROUTINE and EXECUTE as well as table access.
-- This script deliberately refuses a second load with the same organization name.
USE taskflow;

SET @taskflow_owner_email = 'REPLACE_WITH_YOUR_ACCOUNT_EMAIL';
SET @taskflow_organization_name = 'Taskflow Starter';

DROP PROCEDURE IF EXISTS taskflow_load_starter_data;

DELIMITER $$
CREATE PROCEDURE taskflow_load_starter_data(
    IN owner_email VARCHAR(254),
    IN organization_name VARCHAR(100)
)
SQL SECURITY INVOKER
BEGIN
    DECLARE v_owner_id BIGINT DEFAULT NULL;
    DECLARE v_owner_limit INT DEFAULT 0;
    DECLARE v_owner_role_id BIGINT DEFAULT NULL;
    DECLARE v_organization_id BIGINT;
    DECLARE v_project_id BIGINT;
    DECLARE v_board_id BIGINT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF organization_name IS NULL OR CHAR_LENGTH(TRIM(organization_name)) = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Enter a starter organization name.';
    END IF;

    -- Lock the account so two starter loads for this owner cannot race.
    SELECT u.id, u.organization_limit INTO v_owner_id, v_owner_limit
    FROM accounts_user AS u
    WHERE u.email = LOWER(TRIM(owner_email)) AND u.is_active = 1
    FOR UPDATE;

    IF v_owner_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Create an active account first and set taskflow_owner_email to its email.';
    END IF;

    IF EXISTS (
        SELECT 1 FROM accounts_organization AS o
        WHERE o.owner_id = v_owner_id AND o.name = TRIM(organization_name)
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Starter organization already exists. No records were changed.';
    END IF;

    IF (SELECT COUNT(*) FROM accounts_organizationmembership AS m
        WHERE m.user_id = v_owner_id) >= v_owner_limit THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'This account has reached its organization limit. No records were changed.';
    END IF;

    SELECT r.id INTO v_owner_role_id FROM projects_projectrole AS r
    WHERE r.role_name = 'owner';

    IF v_owner_role_id IS NULL OR (
        SELECT COUNT(*) FROM tasks_workflowstatus AS s
        WHERE s.project_id IS NULL
          AND s.`key` IN ('backlog', 'todo', 'in_progress', 'review', 'waiting', 'done')
    ) <> 6 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'System defaults are missing. Finish schema initialization first.';
    END IF;

    INSERT INTO accounts_organization (name, owner_id, created_at)
    VALUES (TRIM(organization_name), v_owner_id, UTC_TIMESTAMP(6));
    SET v_organization_id = LAST_INSERT_ID();

    INSERT INTO accounts_organizationmembership (organization_id, user_id, role)
    VALUES (v_organization_id, v_owner_id, 'member');

    -- Preserve an existing active organization. The new one is available in the switcher.
    UPDATE accounts_user AS u SET u.active_organization_id = v_organization_id
    WHERE u.id = v_owner_id AND u.active_organization_id IS NULL;

    INSERT INTO projects_project
        (organization_id, name, description, status, created_at, updated_at)
    VALUES
        (v_organization_id, 'Welcome Project', 'Your first Taskflow project.',
         'in_progress', UTC_TIMESTAMP(6), UTC_TIMESTAMP(6));
    SET v_project_id = LAST_INSERT_ID();

    INSERT INTO projects_projectmembership (project_id, user_id, role_id, created_at)
    VALUES (v_project_id, v_owner_id, v_owner_role_id, UTC_TIMESTAMP(6));

    UPDATE accounts_organizationmembership AS m SET m.default_project_id = v_project_id
    WHERE m.organization_id = v_organization_id AND m.user_id = v_owner_id;

    INSERT INTO tasks_agileboard
        (project_id, owner_id, name, description, board_type, is_archived, created_at, updated_at)
    VALUES
        (v_project_id, v_owner_id, 'Getting Started', 'Starter Kanban board.',
         'kanban', 0, UTC_TIMESTAMP(6), UTC_TIMESTAMP(6));
    SET v_board_id = LAST_INSERT_ID();

    INSERT INTO tasks_agileboard_members (agileboard_id, user_id)
    VALUES (v_board_id, v_owner_id);

    -- Project defaults and board columns use the same six shared workflow statuses.
    INSERT INTO tasks_boardcolumn
        (project_id, board_id, name, `key`, position, group_name)
    SELECT v_project_id, NULL, s.name, s.`key`, s.position,
        CASE s.`key`
            WHEN 'backlog' THEN 'Planning'
            WHEN 'review' THEN 'Quality'
            WHEN 'waiting' THEN 'Waiting'
            WHEN 'done' THEN 'Complete'
            ELSE 'Active work'
        END
    FROM tasks_workflowstatus AS s
    WHERE s.project_id IS NULL
      AND s.`key` IN ('backlog', 'todo', 'in_progress', 'review', 'waiting', 'done');

    INSERT INTO tasks_boardcolumn
        (project_id, board_id, name, `key`, position, group_name)
    SELECT v_project_id, v_board_id, c.name, c.`key`, c.position, c.group_name
    FROM tasks_boardcolumn AS c
    WHERE c.project_id = v_project_id AND c.board_id IS NULL;

    INSERT INTO tasks_boardcolumnstatus (column_id, status_id, position)
    SELECT c.id, s.id, 0
    FROM tasks_boardcolumn AS c
    JOIN tasks_workflowstatus AS s ON s.`key` = c.`key` AND s.project_id IS NULL
    WHERE c.project_id = v_project_id;

    -- Supply Django's Python-side defaults explicitly so this works with either
    -- a migrated schema or the checked-in MySQL schema snapshot.
    INSERT INTO tasks_task
        (project_id, created_by_id, assignee_id, title, description, status,
         work_type, priority, estimate, `rank`, blocked, ready_for_sprint,
         tags, definition_done, escalated, roadmap_color, is_wishlisted,
         created_at, updated_at, started_at)
    SELECT v_project_id, v_owner_id, v_owner_id, starter.title, starter.description,
        starter.status, 'task', 'medium', '1', starter.task_rank, 0, 0,
        JSON_ARRAY('starter'),
        JSON_ARRAY(
            JSON_OBJECT('key', 'acceptance', 'label', 'Acceptance criteria met', 'done', JSON_EXTRACT('false', '$')),
            JSON_OBJECT('key', 'tests', 'label', 'Tests pass', 'done', JSON_EXTRACT('false', '$')),
            JSON_OBJECT('key', 'review', 'label', 'Peer review complete', 'done', JSON_EXTRACT('false', '$')),
            JSON_OBJECT('key', 'docs', 'label', 'Documentation updated', 'done', JSON_EXTRACT('false', '$'))
        ),
        0, '#7c3aed', 0, UTC_TIMESTAMP(6), UTC_TIMESTAMP(6),
        CASE WHEN starter.status = 'in_progress' THEN UTC_TIMESTAMP(6) ELSE NULL END
    FROM (
        SELECT 'Explore your project' AS title,
            'Review the project, workflow columns and board.' AS description,
            'in_progress' AS status, 0 AS task_rank
        UNION ALL
        SELECT 'Plan your first release', 'Add the work you want to deliver.', 'todo', 1
        UNION ALL
        SELECT 'Invite your team', 'Add real team members using the application.', 'backlog', 2
    ) AS starter;

    COMMIT;
    SELECT v_organization_id AS created_organization_id,
           v_project_id AS created_project_id, v_board_id AS created_board_id,
           3 AS created_tasks;
END$$
DELIMITER ;

CALL taskflow_load_starter_data(@taskflow_owner_email, @taskflow_organization_name);
DROP PROCEDURE taskflow_load_starter_data;
