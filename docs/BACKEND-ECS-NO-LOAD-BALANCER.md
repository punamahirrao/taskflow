# Deploy the Taskflow backend to ECS without a load balancer

This guide prepares a separate backend deployment beside the existing frontend.
It reuses the working AWS RDS MySQL database. No AWS resources are created by
building the image locally. The commands in the AWS sections are instructions
for a later, explicitly approved deployment.

## Publish the image to the existing taskflow-backend ECR repository

If the private ECR repository already exists, you can publish the image before
creating any ECS service:

1. Configure a GitHub OIDC IAM role allowed to push to `taskflow-backend` in
   `eu-north-1`. The permission example is
   `deploy/backend/iam-ecr-publish.example.json`; replace `YOUR_ACCOUNT_ID` before
   attaching it. Configure the role's trust for this repository's `main` branch
   as explained in step 9 below. The ready-to-copy trust policy is
   `deploy/backend/iam-github-oidc-trust.example.json`.
2. In GitHub **Settings -> Secrets and variables -> Actions -> Variables**, add
   `AWS_REGION=eu-north-1` and `BACKEND_AWS_ROLE_ARN=<your OIDC role ARN>`.
3. Use repository-level GitHub variables, as the frontend does. No GitHub
   environment is needed. If the role previously trusted `backend-production`,
   change its trust to the branch subject before using this updated workflow.
4. Once the local files have been explicitly approved for publishing and made
   available on GitHub's default branch, open **Actions -> Backend CI and ECS
   Deployment -> Run workflow** on that branch.
5. Pushes to the default branch and manual runs on that branch publish and then
   deploy automatically, exactly like the frontend. There are no publish/deploy
   checkboxes. PRs and other branches only build/test.
6. Wait for **Create Docker Image / Push to ECR** to succeed. The image URI/digest
   appears in the job summary. In AWS Console,
   open **ECR -> Private repositories -> taskflow-backend -> Images** to see it.

The publish destination is fixed to `taskflow-backend`; it does not use the
frontend repository variable. Each image gets a unique
`<commit SHA>-<workflow run ID>-<attempt>` tag. No ECS variables, running backend,
or database credentials are required to build/publish. ECS deployment runs after
publication and requires the separate ECS configuration. A deployment failure
does not undo a successful ECR publication. The workflow builds, tests, and
pushes the image; creating the ECR repository alone does not
configure the GitHub role or grant publishing permission.

## Architecture and limitations

```text
Browser -> https://app.YOUR_DOMAIN        (your frontend)
Browser -> https://api.YOUR_DOMAIN:443    (public ECS task)
              Caddy HTTPS container -> Django container :8004 -> RDS MySQL :3306
```

There is no AWS load balancer. Two containers run inside the backend task:
`backend` and `https-proxy`. Caddy obtains/renews the HTTPS certificate and
forwards requests to Gunicorn over the task's local network. The certificate
and uploads are persisted with EFS in the example task definition.

Important operating limits:

- A Fargate task's public IP can change whenever it is replaced. Update the API
  DNS A record after every deployment/replacement. This workflow does not modify
  DNS or the frontend service automatically.
- The example runs one task and stops the old task before starting its replacement.
  Deployments have downtime. It does not provide production high availability.
- Use a domain with valid HTTPS for real sign-ins. An HTTPS frontend cannot call
  an HTTP backend because browsers block mixed content. Gmail sign-in also needs
  an authorized, secure frontend origin; a public-IP HTTP frontend is insufficient.
- Caddy's automatic certificates require the API domain to resolve to the task,
  publicly reachable ports 80/443, and outbound access to certificate authorities.
- There is no separate AI estimator deployment in this workflow.

For availability and a stable ingress address, a managed load balancer or a
different ingress design is a future upgrade. This guide deliberately uses the
requested direct-task design.

## Files

| File | Purpose |
| --- | --- |
| `backend/Dockerfile` | Linux/amd64 production image, Gunicorn, non-root runtime, public RDS CA, collected static files |
| `backend/.dockerignore` | Excludes env files, databases, backups, media, virtual environments, private keys |
| `backend/scripts/build-docker-image.ps1` | Local build, smoke checks, optional image archive |
| `.github/workflows/backend-docker.yml` | Frontend-style Build -> Test -> Create Docker Image / Push to ECR -> Deploy to ECS |
| `.github/scripts/deploy_backend.py` | Backend entry point to the existing tested ECS deployment helper |
| `deploy/backend/ecs-task-definition.https.example.json` | Backend + Caddy + Secrets Manager + EFS example |
| `deploy/backend/ecs-service.example.json` | Public-subnet, single-task Fargate service with no load balancer |

The examples contain placeholders. Do not register them until every placeholder
has been replaced. Keep actual secret values out of the examples and Git.

## 1. Build and verify the image locally

Start Docker Desktop with Linux containers. From the repository root:

```powershell
.\backend\scripts\build-docker-image.ps1
```

The image is named `taskflow-backend:local`. To also export a timestamped archive:

```powershell
.\backend\scripts\build-docker-image.ps1 -Export
```

Archives go to `C:\MyProject\tf_docker_images` by default. Import an archive with
`docker load --input PATH_TO_ARCHIVE`.

The smoke check starts a temporary local container on an automatically selected
loopback port, so it does not conflict with the local Cloud API on 8004. It uses
dummy credentials pointing at an unavailable loopback database, never your RDS
credentials. It checks liveness, API validation, CORS, Django admin static files,
readiness failure when the DB is unavailable, non-root execution, and exclusion
of local/private files. The temporary container is removed afterward.

Image builds do not run migrations, load starter data, or copy a local database.

## 2. Create the backend ECR repository

In AWS Console, select `eu-north-1`, then **ECR -> Private repositories -> Create**:

```text
Repository: taskflow-backend
Tag mutability: Immutable
```

Enable image scanning as appropriate for the account and set a lifecycle policy
that retains rollback versions. Keep this repository separate from
`taskflow-frontend`.

To bootstrap the first image manually, follow ECR's **View push commands** for
this repository. These commands contact AWS and publish an image:

```powershell
$backendRegistry = 'YOUR_ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com'
aws ecr get-login-password --region eu-north-1 | docker login --username AWS --password-stdin $backendRegistry
docker tag taskflow-backend:local "$backendRegistry/taskflow-backend:bootstrap-001"
docker push "$backendRegistry/taskflow-backend:bootstrap-001"
docker logout $backendRegistry
```

Alternatively, after the workflow is approved and available on GitHub, run it
on the default branch. The image is published before ECS deployment is attempted.
If the backend ECS service is not configured yet, that final job will fail with a
configuration error; the image remains available in ECR for service creation.
This route also makes ECR publishing independent of the developer machine's AWS
credentials.

## 3. Prepare runtime secrets and IAM roles

Create a Secrets Manager JSON secret, for example `taskflow/backend/runtime`,
with these keys. Enter the actual values in Secrets Manager, not this file:

```json
{
  "CLOUD_MYSQL_PASSWORD": "YOUR_APPLICATION_DATABASE_PASSWORD",
  "CLOUD_SECRET_KEY": "YOUR_PERSISTENT_PRODUCTION_SIGNING_KEY"
}
```

Use a dedicated application DB account with the required data permissions.
Reserve an account with schema permissions for separately approved migrations.
Keep the signing key consistent across task replacements. Updating an injected
secret requires a new ECS task to receive the new value.

Create these IAM roles with a trust principal of `ecs-tasks.amazonaws.com`:

| Role | Permissions |
| --- | --- |
| `taskflow-backend-execution` | `AmazonECSTaskExecutionRolePolicy`, `secretsmanager:GetSecretValue` for this runtime secret, and `kms:Decrypt` for its customer-managed key if applicable |
| `taskflow-backend-task` | EFS client mount/write access restricted to the filesystem/access points used below |

The execution role retrieves secrets for ECS. It is not the GitHub publishing
role. Neither task role needs general administrator access.

## 4. Set up network access and persistent storage

Use the existing RDS VPC. Choose a **public subnet** whose route table sends
`0.0.0.0/0` to an internet gateway. The backend task needs **Assign public IP:
Enabled**. The database can remain in its private subnets.

Create a backend-task security group:

| Inbound destination | Source |
| --- | --- |
| TCP 80 | Internet, for HTTP redirect/certificate validation |
| TCP 443 | Intended browser users; normally internet for a public application |
| TCP 8004 | No public inbound rule; Caddy uses the task-local connection |

On the existing **RDS security group**, allow TCP 3306 from the backend-task
security group, not from the internet. Browser API requests originate from the
user's browser, so restricting port 443 to the frontend task security group would
prevent normal users from reaching the API.

Create an encrypted EFS filesystem with mount targets reachable from the chosen
task subnet. Allow TCP 2049 on its security group from the backend-task group.
Create two access points:

- Uploads root, for example `/taskflow/uploads`, enforced POSIX UID/GID `10001`,
  directory owner `10001:10001`, permissions `0770`. Create it through the access
  point's root-directory creation settings. Application subdirectories are made
  by the backend when files are uploaded.
- Proxy root, for example `/taskflow/proxy`, with an appropriate enforced POSIX
  identity and writable root. Keep it separate from application uploads. This
  persists Caddy's certificate/account data across releases.

The task role and EFS resource policy must permit these access points. The task
example uses EFS IAM authorization and encrypted transit. Do not deploy the
example without configuring these volumes; otherwise files or certificate state
would be lost when tasks are replaced.

Create CloudWatch log group `/ecs/taskflow-backend` with a chosen retention period.

## 5. Register the backend task definition

Open `deploy/backend/ecs-task-definition.https.example.json` and prepare a local
copy. Replace:

1. The placeholder account ID and both role ARNs.
2. The backend image URI with the bootstrap image or published image digest.
3. RDS endpoint, database, and application username.
4. Both runtime-secret references with the actual ARN plus the JSON-key suffix.
5. `api.example.com` everywhere with your API domain.
6. `https://app.example.com` with the actual HTTPS frontend origin.
7. `GOOGLE_CLIENT_ID` with the frontend's Google client ID.
8. EFS filesystem/access-point IDs.

Review/pin the public Caddy image to a tested digest for repeatable releases.
The backend workflow updates the `backend` image only; it retains the proxy,
environment settings, secret references, volumes, and health checks already
configured on the service.

In **ECS -> Task definitions -> Create new task definition -> JSON**, register
the completed definition. It uses Linux X86_64, Fargate, 0.5 vCPU, 1 GiB memory,
Gunicorn on 8004, and Caddy on 80/443. Measure memory/CPU and adjust for workload.

Keep `SECURE_SSL_REDIRECT=true` and `TASKFLOW_TRUST_HTTPS_PROXY=true` for Caddy.
Never expose port 8004 publicly in this mode: Django trusts the proxy header
because only the task-local proxy should reach the application port.

`/healthz` is a lightweight process check; `/readyz` runs `SELECT 1` against the
configured database. Probes reveal no credentials and avoid authentication and
HTTPS redirect loops. The task definition explicitly registers the readiness
check with ECS; ECS does not automatically adopt a Dockerfile HEALTHCHECK.

## 6. Create the ECS backend service without a load balancer

Use your existing ECS cluster or create a Fargate cluster. Create a service with:

```text
Task definition: taskflow-backend:<registered revision>
Service: taskflow-backend-service
Launch type: Fargate, Linux platform 1.4.0 or later
Desired tasks: 1
Subnet: selected public subnet
Security group: backend-task group
Assign public IP: Enabled
Load balancer: None
Deployment controller: ECS rolling update
Deployment circuit breaker / rollback: Enabled
Minimum healthy percent: 0
Maximum percent: 100
```

The last two settings deliberately stop the previous task first. With one public
DNS target and no load balancer, updates have downtime; do not describe them as
zero-downtime deployments. The equivalent service template is
`deploy/backend/ecs-service.example.json`.

The workflow updates an **existing** service. It does not create one, modify
security groups, run migrations, change the desired count, or attach a load balancer.
If the backend service has not been created, complete steps 3–6 before enabling
deployment. The job reports the exact `BACKEND_ECS_*` variables that are missing;
it must not be pointed at the frontend service to bypass this configuration.

## 7. Point the API domain at the task and verify HTTPS

Open **ECS -> Cluster -> Service -> Tasks -> running task -> Networking** and copy
its public IPv4 address. Create/update an A record for `api.YOUR_DOMAIN` to that IP.
Use a short DNS TTL appropriate for this manual single-task setup.

Once DNS resolves and ports 80/443 are reachable, Caddy obtains a certificate.
Inspect the `proxy` log stream if validation is pending. Verify in a browser:

```text
https://api.YOUR_DOMAIN/healthz
https://api.YOUR_DOMAIN/readyz
```

Both should return `{"status":"ok"}`. An empty JSON POST to
`/accounts/google/` should return a normal 400 credential-validation response,
not an unreachable-network error. Do not submit a real login token to HTTP.

If the schema needs an update, back up RDS and run a separately approved one-off
migration task with the migration account. Neither the image entry point nor the
deployment workflow automatically changes the schema.

## 8. Link the frontend and Google login

Set the frontend build variable to the new stable API hostname:

```dotenv
VITE_API_BASE_URL_CLOUD=https://api.YOUR_DOMAIN
```

Rebuild/redeploy the frontend once to embed that URL. Keep the frontend and
backend Google client IDs identical, and authorize `https://app.YOUR_DOMAIN`
in the Google OAuth client. The frontend itself must also be served through
HTTPS. If the existing frontend is still a task public IP on HTTP port 8080,
provide it with its own HTTPS domain/ingress before expecting public Gmail login
to work. The backend proxy in this example does not automatically secure the
separate frontend service.

For an existing frontend ECS service without a load balancer, the equivalent
HTTPS setup is to add a Caddy sidecar to **that frontend task definition**, with
this command:

```text
caddy reverse-proxy --from https://app.YOUR_DOMAIN --to 127.0.0.1:8080
```

Keep its frontend container on 8080, expose only proxy ports 80/443 publicly,
persist the frontend proxy's `/data` separately, and point the app domain's A
record at the frontend task's public IP. Update that A record after frontend
task replacements too. Adding the sidecar is a separate frontend deployment;
this backend workflow does not modify the frontend service.

Future backend task IP changes require updating the API DNS record, rather than
rebuilding the frontend, as long as the API hostname remains unchanged.

## 9. Configure the separate backend GitHub workflow

After the files are explicitly approved for publishing, add these repository
variables in GitHub (Settings -> Secrets and variables -> Actions -> Variables):

| Variable | Example / source |
| --- | --- |
| `AWS_REGION` | `eu-north-1` |
| `BACKEND_AWS_ROLE_ARN` | Dedicated backend GitHub OIDC publishing/deployment role |
| ECR destination (fixed in workflow) | `taskflow-backend`; no repository variable needed |
| `BACKEND_ECS_CLUSTER` | Your cluster name |
| `BACKEND_ECS_SERVICE` | `taskflow-backend-service` |
| `BACKEND_ECS_CONTAINER_NAME` | `backend` |
| `BACKEND_PUBLIC_PORT` | `443` |

There is no GitHub environment on either release job, matching the frontend.
An existing `backend-production` environment can remain unused. Move any backend
variables stored only in that environment to repository variables.

Create a dedicated GitHub OIDC IAM role whose trust matches the `main` branch.
Use `deploy/backend/iam-github-oidc-trust.example.json`, which matches the
documented account/repository IDs from the frontend setup. Verify the account
and repository details before applying it. The subject is:

```text
repo:punamahirrao@36664017/taskflow@1395652282:ref:refs/heads/main
```

If the existing role only trusts `:environment:backend-production`, update its
trust in AWS before running the new workflow. Keep its publishing permissions,
including `ecr:BatchGetImage`, and add the ECS permissions below when configuring
deployment. Editing the local JSON example does not update AWS. Do not use
long-lived access-key secrets or allow unrelated repositories.

Scope the role's permissions to:

- `ecr:GetAuthorizationToken` on `*` (the operation does not support repository scoping).
- ECR repository lookup/image lookup and upload operations for `taskflow-backend`:
  `DescribeRepositories`, `DescribeImages`, `BatchGetImage`, `BatchCheckLayerAvailability`,
  `InitiateLayerUpload`, `UploadLayerPart`, `CompleteLayerUpload`, `PutImage`.
- ECS `DescribeServices`, `DescribeTaskDefinition`, `RegisterTaskDefinition`, and
  `UpdateService`, scoped wherever the operation supports it to the backend
  cluster/service/task-definition family. `RegisterTaskDefinition` needs `*`.
- `iam:PassRole` only for the backend task/execution roles, conditioned on
  `iam:PassedToService=ecs-tasks.amazonaws.com`.

The existing frontend variables/service are not reused for the backend target.
The backend entry point reuses the tested ECS update implementation; it preserves
sidecars, runtime settings, mounts, secret references, and the existing network.

## 10. Run a release deliberately

In **GitHub -> Actions -> Backend CI and ECS Deployment -> Run workflow**:

1. Select the default branch. A qualifying push to that branch starts the same flow.
2. The jobs run in order: Build and check -> Test -> Create Docker Image / Push
   to ECR -> Deploy to ECS.
3. No extra GitHub environment or input checkbox is required.
4. Ensure the role trusts `main`, backend repository variables are configured,
   and the existing backend ECS service is ready for updates.
5. Wait for the deployment job to verify the **new** ECS revision completed. A
   rollback to a stable old revision is reported as failure, not success.
6. Obtain the replacement task IP and update the API DNS record.
7. Check HTTPS, readiness, Google login, and an authorized application operation.
8. Verify uploaded files still exist after the task replacement.

Like the frontend, qualifying pushes/manual runs on the default branch publish
and deploy. PRs and other branches only run checks/builds and do not authenticate
to AWS. ECR publishing/deployment uses GitHub OIDC; database credentials stay in
ECS Secrets Manager references.

Building and publishing happen in the same Docker job on the same runner, using
one image tag. There is no separate Publish job or image-artifact handoff, so
the previous cross-attempt `-1` versus `-2` mismatch is eliminated. The deployment
job consumes the published ECR digest. Retrying deployment alone reuses that
output; retrying the Docker job rebuilds and publishes its own tagged image.

## Release checks and recovery

- Inspect ECS service events and the backend/proxy CloudWatch streams.
- If an old run has a separate manual Publish job or asks for an image with the
  wrong retry suffix, start a fresh run after the frontend-style workflow update
  is available on GitHub. Re-running an old run uses its original workflow revision.
- If ECR login succeeds and all layers upload but a HEAD request to
  `/manifests/<tag>` returns 403, verify the publishing role has
  `ecr:BatchGetImage` on `taskflow-backend`. The earlier publishing-policy example
  omitted this action; use the corrected `iam-ecr-publish.example.json`. AWS's
  [required push permissions](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html)
  include manifest access. Update the IAM permission policy attached to the role;
  OIDC trust is already working if role assumption succeeded. The workflow now
  checks this permission before uploading image layers. If the permission is
  allowed and the failure persists, check for explicit denies in the repository
  policy, permission boundary, or organization policies.
- A failed DB readiness check usually means credentials, TLS, database routing,
  or security-group access needs attention.
- A certificate error usually means DNS still points at the previous task or
  ports 80/443 are not reachable.
- A browser CORS error usually means the production frontend origin differs
  from `CORS_ALLOWED_ORIGINS`.
- To roll back, select the previous task-definition revision and deploy it;
  update DNS again if the task IP changes. Image rollback does not undo a schema
  migration.
- Configure RDS backups, EFS backups, log retention, and CloudWatch alarms before
  relying on this setup for important data. Public IPs, Fargate, EFS, logs, and
  RDS all contribute to cost even without a load balancer.

## Official references

- [Fargate public-subnet networking](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/networking-outbound.html)
- [ECS container health checks](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/healthcheck.html)
- [ECS Secrets Manager injection](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html)
- [ECS deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)
- [Caddy reverse proxy and automatic HTTPS](https://caddyserver.com/docs/command-line#caddy-reverse-proxy)
- [GitHub OIDC subject formats](https://docs.github.com/en/actions/reference/security/oidc)
