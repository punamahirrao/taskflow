# Initialize Taskflow on AWS RDS MySQL

This guide covers the main Django backend and a new RDS MySQL 8.4 database.
It does not copy local users or application data to AWS. The optional starter
load creates one organization, one project, one Kanban board, six project
workflow columns, six board columns and three tasks for an account you create.

The frontend ECS container serves the website only. The Django backend must
also be running and configured to use RDS before the website can use this data.
The browser calls the backend API; it never connects to MySQL directly.

## 1. Connect to RDS

Use the RDS endpoint, port `3306`, and the database administrator username you
chose when creating RDS. This is a MySQL account, not your AWS IAM username.

In MySQL Workbench, create a Standard TCP/IP connection, configure SSL with
identity verification and the AWS RDS CA bundle, then connect. Alternatively,
use the `mysql` client in PowerShell (replace the endpoint, username and CA path):

```powershell
mysql --host=YOUR_RDS_ENDPOINT --port=3306 --user=YOUR_RDS_ADMIN --password --ssl-mode=VERIFY_IDENTITY --ssl-ca=C:/path/to/global-bundle.pem
```

`--password` prompts for the password. Do not put real passwords in committed
SQL files. Obtain the certificate bundle from the
[AWS RDS certificate documentation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html).

The machine running setup needs a permitted network path to RDS. For a private
database, run setup from within the VPC or through your configured private
connection. RDS inbound port `3306` should allow the backend security group;
any temporary direct workstation access should be limited to your own IP.

## 2. Create the database

Open and execute `backend/sql/aws_mysql_database.sql` in Workbench, or run this
at the `mysql>` prompt:

```sql
SOURCE C:/MyProject/taskflow/backend/sql/aws_mysql_database.sql;
```

Its database creation query is:

```sql
CREATE DATABASE IF NOT EXISTS taskflow
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;
USE taskflow;
```

## 3. Create database users

Run the following as the RDS administrator. Replace both password placeholders
with different strong passwords before executing. These are database accounts;
the application login account is created separately in step 6.

```sql
CREATE USER 'taskflow_migrator'@'%'
    IDENTIFIED BY 'REPLACE_WITH_UNIQUE_MIGRATION_PASSWORD' REQUIRE SSL;
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES
    ON taskflow.* TO 'taskflow_migrator'@'%';

CREATE USER 'taskflow'@'%'
    IDENTIFIED BY 'REPLACE_WITH_UNIQUE_APPLICATION_PASSWORD' REQUIRE SSL;
GRANT SELECT, INSERT, UPDATE, DELETE ON taskflow.* TO 'taskflow'@'%';
```

Use the migrator account only for Django schema migrations. Use `taskflow` for
the running backend. Neither needs global administrative privileges or grant
option. The starter SQL below is run as the RDS administrator because it
temporarily creates a stored procedure. No extra routine privileges are needed
for either application account. `FLUSH PRIVILEGES` is unnecessary after
`CREATE USER` / `GRANT`.

## 4. Configure the Django connection

Use the existing `backend/.env.cloud.example` as the template for the ignored
local `backend/.env.cloud`. If that file already exists, update it rather than
overwriting its secrets. For migrations, configure:

```dotenv
TASKFLOW_DATA_ENV=cloud
DJANGO_SETTINGS_MODULE=config.settings.cloud
CLOUD_SECRET_KEY=REPLACE_WITH_A_PRIVATE_RANDOM_SIGNING_KEY
ALLOWED_HOSTS=YOUR_BACKEND_HOSTNAME
CLOUD_DATABASE_URL=mysql://taskflow_migrator:URL_ENCODED_MIGRATION_PASSWORD@YOUR_RDS_ENDPOINT:3306/taskflow
MYSQL_SSL_CA=C:/path/to/global-bundle.pem
CORS_ALLOWED_ORIGINS=https://YOUR_FRONTEND_HOSTNAME
CSRF_TRUSTED_ORIGINS=https://YOUR_FRONTEND_HOSTNAME
```

Percent-encode special characters in the database URL password. Keep the
signing key and passwords private. On ECS, provide these settings through the
backend's environment/secrets configuration and use a CA path available inside
the backend container, rather than a Windows filesystem path.

## 5. Create all tables and system defaults: choose one method

### Recommended: Django migrations

From PowerShell in `C:/MyProject/taskflow/backend`:

```powershell
.\.venv\Scripts\python.exe manage.py migrate --plan --settings=config.settings.cloud
.\.venv\Scripts\python.exe manage.py migrate --noinput --settings=config.settings.cloud
```

The first command previews the plan. The second applies it to the database in
`CLOUD_DATABASE_URL`. It creates all main-backend tables, relationships, indexes,
migration history, Django permissions, five roles (`owner`, `admin`, `member`,
`viewer`, `siteadmin`) and six shared workflow statuses. There is no need to
hand-run each table's `CREATE TABLE` query or generate new migrations.

### Alternative: import the complete SQL snapshot

For a **new, empty** MySQL 8.4 database, open and execute
`backend/sql/initial_data.sql` in Workbench using the RDS administrator. Or, at
the `mysql>` prompt:

```sql
USE taskflow;
SOURCE C:/MyProject/taskflow/backend/sql/initial_data.sql;
```

This existing file contains 43 table definitions, indexes, foreign keys,
reference data, permissions, and migration history for the main backend.
It contains no application accounts, organizations, projects or tasks.

Use **one** schema initialization method. Do not import this snapshot into a
database already initialized with migrations or containing application tables.
After a snapshot import, use `migrate` for future upgrades; the stored migration
history tells Django which changes have already been applied.

## 6. Create your application login

After schema initialization, change `CLOUD_DATABASE_URL` in the ignored
`.env.cloud` to the runtime account:

```dotenv
CLOUD_DATABASE_URL=mysql://taskflow:URL_ENCODED_APPLICATION_PASSWORD@YOUR_RDS_ENDPOINT:3306/taskflow
```

Then, from `backend/`, run:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser --settings=config.settings.cloud
```

Enter your real email and a strong password when prompted. Django hashes the
password correctly and assigns the site's administrator role. No password is
printed or written into the SQL scripts. If you already registered an account
through the application, you can use its email for the starter load instead;
site administrator access is not required to own the starter organization.

## 7. Load the optional starter data

Edit `backend/sql/starter_data.sql` and set:

```sql
SET @taskflow_owner_email = 'YOUR_EXISTING_ACCOUNT_EMAIL';
SET @taskflow_organization_name = 'Taskflow Starter';
```

Execute the complete file in a dedicated Workbench connection as the RDS
administrator, or at the `mysql>` prompt:

```sql
SOURCE C:/MyProject/taskflow/backend/sql/starter_data.sql;
```

The procedure inserts the related records in one transaction. It refuses to
load if the account is missing/inactive, system defaults are missing, the
account has reached its organization limit, or the same starter organization
already exists for that owner. An insertion error rolls back the starter data.
The script creates no additional login accounts and changes no passwords.

If the account already has an active organization, select **Taskflow Starter**
in the application's organization switcher. Its default project is
**Welcome Project**, with the **Getting Started** Kanban board and these tasks:

| Task | Status |
| --- | --- |
| Explore your project | In Progress |
| Plan your first release | To Do |
| Invite your team | Backlog |

The existing `seed_data`, `seed_preprod`, and `seed_taskflow_demo` commands have
development/test restrictions. Keep those restrictions and `DEBUG=False` when
using the cloud profile.

## 8. Verify

Run these read-only queries:

```sql
USE taskflow;
SHOW TABLES;
SELECT role_name FROM projects_projectrole ORDER BY role_name;
SELECT `key`, name FROM tasks_workflowstatus WHERE project_id IS NULL ORDER BY position;
SELECT o.id, o.name, u.email AS owner
FROM accounts_organization AS o
LEFT JOIN accounts_user AS u ON u.id = o.owner_id;
SELECT p.id, p.name, o.name AS organization, COUNT(t.id) AS task_count
FROM projects_project AS p
JOIN accounts_organization AS o ON o.id = p.organization_id
LEFT JOIN tasks_task AS t ON t.project_id = p.id
GROUP BY p.id, p.name, o.name;
```

The starter project should have three tasks. From `backend/`, verify that no
main-backend migrations remain unapplied:

```powershell
.\.venv\Scripts\python.exe manage.py migrate --check --settings=config.settings.cloud
```

The separate AI estimator's `runs_*` tables are not part of this main-backend
schema. Its current settings use SQLite; moving that service to MySQL requires
a separate settings change and migration run.

References: [Django migrations](https://docs.djangoproject.com/en/6.0/topics/migrations/),
[RDS database privileges](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Appendix.MySQL.CommonDBATasks.privilege-model.html),
[requiring TLS for RDS MySQL users](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/mysql-ssl-connections.require-ssl-users.html).
