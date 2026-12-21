# Frontend Docker image publishing to Amazon ECR

The frontend image was successfully published from GitHub Actions to Amazon ECR.
Publication was confirmed by the user viewing the image in the AWS console.
This document records the completed setup and the authentication issue resolved
along the way. The detailed configuration templates are in the
[ECR setup guide](FRONTEND-ECR.md).

## Final workflow

```mermaid
flowchart LR
    Build --> Test
    Test --> Image
    subgraph Docker[Create Docker Image / Push to ECR]
        Image[Build image] --> Smoke[Smoke-test container]
        Smoke --> OIDC[Authenticate with OIDC]
        OIDC --> ECR[Push to ECR]
    end
    ECR --> Deploy[Deploy to ECS]
```

The workflow is defined in
[frontend-docker.yml](../.github/workflows/frontend-docker.yml). Build, Test, Docker
creation/publishing, and Deploy are separate jobs; container checks,
authentication, and publishing are steps within the Docker job.

## Configuration used

| Setting | Value |
| --- | --- |
| GitHub repository | `punamahirrao/taskflow` |
| Publishing branch | `main` |
| AWS account ID | `742729031868` |
| AWS region | `eu-north-1` |
| ECR repository | `taskflow-frontend` |
| IAM role | `taskflow-frontend-ecr-publisher` |
| IAM role ARN | `arn:aws:iam::742729031868:role/taskflow-frontend-ecr-publisher` |
| OIDC provider URL | `https://token.actions.githubusercontent.com` |
| OIDC audience | `sts.amazonaws.com` |

Image repository URI:

```text
742729031868.dkr.ecr.eu-north-1.amazonaws.com/taskflow-frontend
```

## Steps completed

1. **Containerized the frontend.** Added a multi-stage Dockerfile that installs
   dependencies with `npm ci`, builds the React/TypeScript application, and serves
   the generated files using Nginx on port `8080`. Added a health endpoint, React
   Router fallback, and a Docker ignore file excluding local environment files,
   dependencies, and generated output.

2. **Created the GitHub Actions flow.** Added Build, Test, Docker image creation
   and publishing, and initially a Deploy placeholder. The container smoke check verifies
   the health endpoint, page, deep link, static file, and missing-asset behavior.

3. **Created the private ECR repository.** Used `taskflow-frontend` in
   `eu-north-1` as the destination for the frontend images.

4. **Configured AWS identity and permissions.** Added GitHub's OpenID Connect
   identity provider and created the publishing role. Its permissions allow ECR
   authentication, repository lookup, and image uploads to the frontend
   repository. Its trust relationship permits GitHub's exact repository/branch
   subject to call `sts:AssumeRoleWithWebIdentity`.

5. **Added GitHub repository variables.** In Settings → Secrets and variables →
   Actions → Variables, configured `AWS_REGION`, `AWS_ROLE_ARN`, and
   `ECR_REPOSITORY` with the values above. AWS credentials are obtained through
   OIDC at runtime; long-lived AWS access-key secrets are not used.

6. **Resolved the OIDC trust mismatch.** Added the **Show OIDC identity claims**
   diagnostic step, compared the actual token subject with the IAM trust policy,
   and updated the policy to include GitHub's numeric owner and repository IDs.

7. **Published and verified the image.** After correcting the trust relationship,
   the workflow authenticated to AWS and pushed the tested image to ECR. The
   resulting image was visible under ECR → Private repositories →
   taskflow-frontend → Images.

## Authentication failure and fix

The initial authentication step failed with:

```text
Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity
```

The role initially trusted this name-only subject:

```text
repo:punamahirrao/taskflow:ref:refs/heads/main
```

The diagnostic step showed that GitHub actually issued this immutable subject:

```text
repo:punamahirrao@36664017/taskflow@1395652282:ref:refs/heads/main
```

Updating `token.actions.githubusercontent.com:sub` in the role's trust policy to
the exact value from the log resolved the mismatch. `36664017` is the GitHub owner
ID and `1395652282` is the repository ID; neither is a timestamp.

The working condition is:

```json
"Condition": {
  "StringEquals": {
    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
    "token.actions.githubusercontent.com:sub": "repo:punamahirrao@36664017/taskflow@1395652282:ref:refs/heads/main"
  }
}
```

The diagnostic logs only selected identity metadata, not the token or request
credentials. See [GitHub's OIDC subject reference](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims).

## Behavior for future runs

- Qualifying pushes and manual runs on the repository's default branch publish
  images after the preceding build, tests, and smoke checks succeed.
- Pull requests and other branches build and test without authenticating to AWS
  or publishing images.
- Image tags use `<commit SHA>-<run ID>-<run attempt>`, giving reruns distinct
  versions. The workflow does not delete old image versions.
- The published image URI appears in the job summary and is exposed as the Docker
  job's `image_uri` output.
- GitHub Actions pushes directly to ECR. It does not create an image archive on
  the local computer.
- `VITE_API_BASE_URL_CLOUD` is embedded during the image build. A real backend URL
  is needed for API features; a placeholder build can still be published.

## Current scope

Completed and confirmed by the user: frontend image publishing and an initial
manual ECS Fargate service deployment, accessible through the task's public IP
on port 8080 without a load balancer.

Implemented locally: the Deploy job now updates that existing service from the
published image URI. Configure the additional GitHub variables and scoped IAM
permissions in the [ECS deployment guide](FRONTEND-ECS-DEPLOYMENT.md) before its
first automatic AWS deployment. This job has been validated with local tests,
not an AWS deployment from this workspace.

This flow does not deploy the Django backend, AI estimator, worker, or database.
