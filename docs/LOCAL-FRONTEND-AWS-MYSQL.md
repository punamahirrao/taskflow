# Local frontend and backend with AWS MySQL

Select **Cloud** on the local login page to use this route:

```text
Browser: http://localhost:5174
    -> local Django Cloud API: http://127.0.0.1:8004
    -> AWS RDS MySQL: database endpoint, usually port 3306, verified TLS
```

The local SQLite API can continue running on port 8000, and local MySQL on
port 8003. Switching the login selection signs out the current browser tab.
Accounts and projects come from the selected database; local accounts are not
automatically copied to AWS.

## Connection details needed

| Detail | Local setting / requirement |
| --- | --- |
| RDS endpoint | `CLOUD_MYSQL_HOST`, hostname only |
| Database port | `CLOUD_MYSQL_PORT`, usually `3306` |
| Existing database name | `CLOUD_MYSQL_DATABASE` |
| MySQL application username | `CLOUD_MYSQL_USER`; this is a database user, not an AWS IAM username |
| MySQL password | `CLOUD_MYSQL_PASSWORD`, saved only in the ignored backend file |
| AWS RDS CA certificate bundle | `MYSQL_SSL_CA`, path on this computer |
| Network access | This computer must reach RDS through an approved connection, such as a VPN, or permitted workstation access |
| Signing key | `CLOUD_SECRET_KEY`; a private local value has already been generated |

For a private RDS instance, use an existing VPN or other approved private route.
The RDS security group must allow MySQL from the permitted source. Avoid opening
port 3306 to the whole internet. Changing AWS networking requires separate
authorization. An IAM access key is not needed for this database-password flow.

## Configure local files

Fill the connection fields in the ignored `backend/.env.cloud`:

```dotenv
CLOUD_MYSQL_HOST=YOUR_RDS_ENDPOINT
CLOUD_MYSQL_PORT=3306
CLOUD_MYSQL_DATABASE=taskflow
CLOUD_MYSQL_USER=taskflow
CLOUD_MYSQL_PASSWORD='YOUR_DATABASE_PASSWORD'
MYSQL_SSL_CA=C:/path/to/global-bundle.pem
```

Keep the existing `CLOUD_SECRET_KEY`. The password above is the original password,
not a URL-encoded value. Cloud env files disable variable interpolation so `${...}`
in a password stays literal. Use dotenv quoting/escaping when a password contains
quotes or backslashes. Do not send passwords in chat or put them in frontend files.
Relative CA paths resolve from `backend/`; for example,
`MYSQL_SSL_CA=certs/global-bundle.pem`. `backend/certs/` is ignored by Git.

An existing `CLOUD_DATABASE_URL` is still supported and takes precedence over
the separate fields. Leave it blank when using the fields above. Passwords inside
a URL must be percent-encoded. MySQL connections require an existing CA file and
verify the server identity; they do not fall back to SQLite.

The ignored `frontend/.env.local` uses:

```dotenv
VITE_API_BASE_URL_CLOUD=http://127.0.0.1:8004
VITE_CLOUD_ONLY=true
```

This is the local API address. No MySQL connection information belongs in the
browser. Restart Vite after editing a frontend environment file.

With `VITE_CLOUD_ONLY=true`, the frontend always uses Cloud and hides the
environment selector, including on the local Vite server. A previously saved
SQLite selection is ignored. Set this flag to `false` to restore local database
choices. Port 8004 belongs to the local Django API; port 3306 belongs to MySQL
on AWS. The port number does not make the API itself a hosted service.

For Google sign-in, set `GOOGLE_CLIENT_ID` in `backend/.env.cloud` to the same
value as the frontend's `VITE_GOOGLE_CLIENT_ID`. The Cloud profile loads its own
environment file; it does not inherit `backend/.env`. A running SQLite API on
port 8000 does not start the Cloud API on port 8004.

## Check and start (these commands contact AWS)

Only run these when you intend to access the remote database. From the repository
root, first run the read-only connection check:

```powershell
.\backend\run-cloud-profile.ps1 -CheckConnection
```

The check confirms a selected database and an encrypted MySQL session. It makes
no schema or data changes and hides driver messages that could disclose credentials.
Then start the local Cloud API:

```powershell
.\backend\run-cloud-profile.ps1
```

In another terminal, start the frontend if it is not already running:

```powershell
Set-Location frontend
npm run dev
```

Open the local app, select **Cloud**, and sign in with an account that exists in
the AWS database. App actions in Cloud read and write AWS data. Starting the API
does not migrate the schema or upload the local database.

If the database has not been initialized, review the existing
[AWS MySQL setup guide](AWS-MYSQL-DATABASE-SETUP.md). Schema migrations, account
creation, and starter-data loading change AWS and require separate authorization.

## Troubleshooting

- **Missing configuration:** fill the variable names listed in the startup error.
- **CA error:** check `MYSQL_SSL_CA` points to the trusted AWS RDS bundle on this machine.
- **Timeout:** check endpoint, port, VPN/private route, and security-group access.
- **Access denied:** check the MySQL username, password, and grants for the selected database.
- **Missing tables:** the remote schema needs initialization; local migrations do not transfer local data to AWS.
- **Connection refused on port 8004:** start the local Cloud API and inspect its terminal.
