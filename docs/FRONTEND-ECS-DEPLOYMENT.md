# Frontend deployment on ECS Fargate without a load balancer

The initial manual ECS service deployment has been confirmed working by the user
in a browser. The GitHub workflow now contains a real Deploy job, prepared
locally. Its first automatic AWS run still requires the variables and role
permissions below. No AWS resources are created by editing these files.

## How the ten setup points connect

| Step | Component | Connection |
| --- | --- | --- |
| 1 | ECR image URI | Identifies the exact frontend image version ECS pulls. |
| 2 | ECS task execution role | Permits Fargate to pull the image and write container logs. |
| 3 | VPC and public subnets | Provide the task's network interfaces, public IP, and internet route. |
| 4 | Security group | Filters network traffic; TCP 8080 from your public IP allows browser access. |
| 5 | CloudWatch log group | Receives the running container's logs. |
| 6 | Task definition | Defines the image, container name, CPU, memory, port, health check, and logging. |
| 7 | ECS cluster | Logically groups the service and its tasks. |
| 8 | ECS service | Maintains the desired number of running tasks using a task definition. |
| 9 | Browser and health check | Access the running container through its public IP on port 8080. |
| 10 | GitHub Deploy job | Registers a new task-definition revision and updates the existing service. |

```mermaid
flowchart TD
    GitHub[GitHub Actions] -->|Build and push| ECR[ECR image]
    GitHub -->|Deploy job updates| Service
    Definition[Task definition] -->|Configuration| Service
    subgraph Cluster[ECS cluster]
        Service[ECS service] -->|Starts and replaces| Task[Fargate task running frontend]
    end
    ECR -->|Image downloaded over the network| Task
    Role[ECS task execution role] -.->|Authorizes image pull and logging| Task
    Network[VPC and public subnet] -.->|Network interface and public IP| Task
    Browser[Your browser] -->|HTTP public-IP:8080| SG[Security group]
    SG -->|Allows your IP on port 8080| Task
    Task -->|Container logs| Logs[CloudWatch log group]
```

The cluster is a logical grouping. It does not itself run the application. The
service maintains Fargate tasks, and each task runs the frontend container.
Downloading an ECR image needs both the execution role's permission and network
connectivity. Security groups filter traffic; they do not supply ECR credentials.

## GitHub repository variables

Under Settings → Secrets and variables → Actions → Variables, add these values.
The names below are the setup examples; use your actual ECS cluster, service, and
container names if they differ:

| Variable | Example |
| --- | --- |
| `ECS_CLUSTER` | `taskflow-cluster` |
| `ECS_SERVICE` | `taskflow-frontend-service` |
| `ECS_CONTAINER_NAME` | `frontend` |

Keep the existing `AWS_REGION`, `AWS_ROLE_ARN`, and `ECR_REPOSITORY` variables.
The Docker job passes its exact published `image_uri` to Deploy automatically.
The container name must match the name inside the task definition, rather than
the ECR repository or task-definition family.

## Additional permissions for the GitHub role

The existing GitHub role's OIDC trust relationship stays the same. Attach an
additional permissions policy to `taskflow-frontend-ecr-publisher`; retain its
existing ECR publishing policy. In IAM → Roles → this role → Permissions, choose
Add permissions → Create inline policy → JSON.

A copyable JSON file is available at
[frontend-ecs-deploy-policy.json](../.github/iam/frontend-ecs-deploy-policy.json).

This example uses the previously suggested resource names. Replace the service
ARN, task-definition family ARN, or execution role ARN if your actual names differ:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "ecs:DescribeTaskDefinition",
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": "ecs:RegisterTaskDefinition",
      "Resource": "arn:aws:ecs:eu-north-1:742729031868:task-definition/taskflow-frontend:*"
    },
    {
      "Effect": "Allow",
      "Action": ["ecs:DescribeServices", "ecs:UpdateService"],
      "Resource": "arn:aws:ecs:eu-north-1:742729031868:service/taskflow-cluster/taskflow-frontend-service"
    },
    {
      "Effect": "Allow",
      "Action": "iam:PassRole",
      "Resource": "arn:aws:iam::742729031868:role/ecsTaskExecutionRole",
      "Condition": {
        "StringEquals": {
          "iam:PassedToService": "ecs-tasks.amazonaws.com"
        }
      }
    }
  ]
}
```

`DescribeTaskDefinition` requires `Resource: "*"` because it does not support
resource-level permissions. Registration is restricted to the frontend task
definition family; service updates and role passing are restricted to the named
resources. See the [ECS IAM action reference](https://docs.aws.amazon.com/service-authorization/latest/reference/list_ecs.html).

If the Deploy job authenticates successfully but fails on `ecs:DescribeServices`
with `no identity-based policy allows`, the role has no applicable permission for
the requested service. Verify this policy is attached to the GitHub publishing
role and its service ARN exactly matches the ARN in the error. A policy attached
to the ECS execution role or ECR repository does not grant GitHub these deployment
permissions. Keep the existing ECR policy and OIDC trust relationship.

The first observed failure requested
`arn:aws:ecs:eu-north-1:742729031868:service/taskflow-cluster/taskflow-frontend-service`,
which matches this example. After applying the IAM policy, rerun the failed GitHub
job. No workflow code change is required to resolve this permission denial.

Name it, for example, `taskflow-frontend-ecs-deploy`. If the current task definition
also specifies a task role, include that exact role ARN in the PassRole Resource
list too. The static frontend does not normally need an application task role.
Check `executionRoleArn` and `taskRoleArn` in the active task definition instead
of granting PassRole to every role.

The execution role is used by ECS for image pulling and logging. The GitHub role
uses the permissions above to update deployments. The permission policies and
trust policies serve different purposes.

## What the Deploy job does

1. Validates the GitHub configuration and assumes the existing OIDC role.
2. Describes the existing service and reads its currently configured task definition.
3. Copies that runtime configuration, replaces only the named container's image,
   and removes server-generated fields before registering a new revision.
4. Updates the service to that exact new revision. It preserves the service's
   desired count, security groups, subnets, public-IP setting, and load-balancer
   configuration.
5. Waits for ECS service stability, then polls rollout metadata for up to another
   three minutes to confirm the new revision completed and the expected number
   of tasks is running. A stable rollback to an older revision fails the job
   rather than reporting success. Failures print selected service/deployment
   status, rollout reasons, and recent ECS events.
6. Writes the deployed image and task-definition ARN into the workflow summary.

Publishing and deployment are limited to the repository's default branch. Pull
requests and other branches run validation without AWS publishing or deployment.
Workflow runs for the same branch are serialized to avoid canceling an in-flight
deployment. The helper requires an existing ACTIVE service with an ECS rolling
deployment controller and a desired count above zero; it does not create resources
or start a service that you intentionally scaled to zero.

## Checking the site after a deployment

Retrieve the public IP of the service's new running task from ECS, then open:

```text
http://<TASK_PUBLIC_IP>:8080
http://<TASK_PUBLIC_IP>:8080/health
```

The task's public IP can change after replacement. Keep the existing inbound rule
for TCP 8080 from your own IP. The workflow relies on ECS deployment/container
health status; it does not attempt to open the website from a GitHub runner or
broaden the security group to permit that access.

A reachable backend URL must be configured at frontend image build time for API
features. This deployment updates only the frontend service.

## Verification timing and deployment diagnostics

AWS's `services-stable` waiter checks the number of deployments and the running
task count. It does not explicitly wait for `rolloutState` to become `COMPLETED`.
The original helper checked that state immediately after the waiter and could
fail a deployment while ECS was still finishing its rollout metadata.

During the first automated deployment, the user shared ECS events showing a new
task starting at 15:40, the previous task stopping at 15:41, and deployment
completion/steady state at 15:42 on December 21, 2026 (UTC+1). The GitHub job's
generic final-verification error alone did not identify which field failed;
these successful ECS events support a timing mismatch in the immediate check.

The helper now allows completion metadata to settle. It still requires the exact
registered revision, one completed primary deployment, the desired running count,
and no pending tasks. A failed rollout or persistent revision mismatch fails with
deployment reasons and recent service events, rather than a generic message.
Only selected identity/status fields are printed; the task definition's container
environment and credentials are not dumped.

After updating the helper on GitHub, start a new workflow run to use its revised
verification. Rerunning an older workflow revision uses the older helper.
If the next run fails, share the `ECS deployment diagnostics` output to separate
a genuine task failure from metadata timing. No IAM or security-group change is
needed just to correct this verification timing.

See the [AWS waiter condition](https://docs.aws.amazon.com/cli/latest/reference/ecs/wait/services-stable.html)
and [ECS rollout-state definitions](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Deployment.html).

## Local validation

Deployment tests use fake AWS responses and do not contact AWS:

```powershell
python -m unittest discover -s .github/scripts -p 'test_*.py' -v
```

The helper's `--validate-only` option checks the required environment variables
without AWS requests. Running it without that option performs an AWS deployment
and requires separate authorization under the repository's local-work rules.

References: [ECS service updates](https://docs.aws.amazon.com/cli/latest/reference/ecs/update-service.html),
[service stability waiter](https://docs.aws.amazon.com/cli/latest/reference/ecs/wait/services-stable.html),
[ECS task execution roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html).
