# Publish the frontend image from GitHub Actions to Amazon ECR

The workflow builds and tests the frontend, smoke-tests the Docker container,
and pushes that exact image from the GitHub runner to a private ECR repository.
No image archive is saved to your computer. The Deploy job updates an existing ECS
service after the additional [ECS deployment setup](FRONTEND-ECS-DEPLOYMENT.md).
For the completed setup, confirmed configuration, and the OIDC issue resolved
during the first successful publication, see the
[setup summary](FRONTEND-ECR-SETUP-SUMMARY.md).
The following AWS and GitHub setup steps must be completed separately; editing
the local workflow does not create resources, publish images, or trigger a run.

## 1. Create a private ECR repository

In the [ECR console](https://console.aws.amazon.com/ecr/repositories), select your
AWS region, choose Private repositories → Create repository, and name it
`taskflow-frontend`. Choose immutable tags to prevent existing versions being
overwritten. Record the region and repository ARN. The workflow expects this
repository to exist; it has no permission to create repositories.

See [AWS repository creation instructions](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-create.html).

## 2. Configure GitHub's OIDC provider in IAM

In IAM → Identity providers, add an OpenID Connect provider if it does not already
exist in the account:

- Provider URL: `https://token.actions.githubusercontent.com`
- Audience: `sts.amazonaws.com`

Create an IAM role named, for example, `taskflow-frontend-ecr-publisher`. Its trust
policy must allow `sts:AssumeRoleWithWebIdentity` from this provider and require
both the expected audience and the exact GitHub repository/default-branch subject.
For `punamahirrao/taskflow`, the diagnostic log confirmed the immutable subject
below. This example uses the AWS account and subject from the successful setup:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::742729031868:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:punamahirrao@36664017/taskflow@1395652282:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

For another account or repository, replace the provider ARN and subject with its
actual values. Copy the subject from the workflow's **Show OIDC identity claims**
step, including numeric IDs if present. A name-only subject did not match this
repository's token and caused the initial authentication failure. If the default
branch changes, update the IAM trust policy too.

See [GitHub's AWS OIDC guide](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws).

## 3. Give the role permission to publish to this repository

Attach this policy after replacing `REGION` and `ACCOUNT_ID`. If you chose a
different repository name, replace `taskflow-frontend` as well:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "ecr:GetAuthorizationToken",
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecr:DescribeRepositories",
        "ecr:BatchCheckLayerAvailability",
        "ecr:BatchGetImage",
        "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload",
        "ecr:PutImage"
      ],
      "Resource": "arn:aws:ecr:REGION:ACCOUNT_ID:repository/taskflow-frontend"
    }
  ]
}
```

`DescribeRepositories` lets the workflow discover the repository URI, including
the correct registry endpoint. The remaining permissions authenticate Docker
and upload the image. ECS, IAM administration, and repository creation permissions
are not required. These templates use the standard `aws` partition; adjust ARNs
for other AWS partitions.

See [AWS image-push permissions](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html).

## 4. Set GitHub repository variables

In the repository, open Settings → Secrets and variables → Actions → Variables:

| Name | Example | Required |
| --- | --- | --- |
| `AWS_REGION` | `eu-north-1` | Yes |
| `AWS_ROLE_ARN` | `arn:aws:iam::123456789012:role/taskflow-frontend-ecr-publisher` | Yes |
| `ECR_REPOSITORY` | `taskflow-frontend` | Defaults to `taskflow-frontend` |
| `VITE_API_BASE_URL_CLOUD` | `https://api.example.com` | For working API features |
| `VITE_GOOGLE_CLIENT_ID` | Your public Google client ID | Optional |
| `VITE_MICROSOFT_CLIENT_ID` | Your public Microsoft client ID | Optional |

Do not add AWS access keys. The workflow exchanges GitHub's OIDC token for
temporary role credentials. Frontend variables are public and embedded at build
time. Without a real API URL, the build uses `https://api.example.invalid` and can
still be published for validation, but API-backed features will not work.

## 5. Publish and verify

After the workflow changes have been reviewed and separately approved for pushing,
place them on the repository's default branch. A qualifying push triggers the
workflow; alternatively use Actions → Frontend CI → Run workflow on that branch.
Pull requests and other branches do not publish or authenticate to AWS.

Successful runs publish an image such as:

```text
123456789012.dkr.ecr.eu-north-1.amazonaws.com/taskflow-frontend:COMMIT_SHA-RUN_ID-RUN_ATTEMPT
```

The full URI is printed in the job summary. Verify the tag under ECR → Private
repositories → taskflow-frontend → Images. A rerun gets a different run-attempt
suffix, preserving earlier tags. Consider a separate ECR lifecycle policy when
you decide how many old versions to retain; this workflow does not delete images.

Publishing alone stores an image. The separate Deploy job then updates the
configured ECS service and verifies the new task-definition revision. The initial
service must exist, and its GitHub variables and deployment permissions must be
configured as described in the [ECS deployment guide](FRONTEND-ECS-DEPLOYMENT.md).

## Troubleshoot OIDC role-assumption failures

`Not authorized to perform sts:AssumeRoleWithWebIdentity` means AWS rejected the
role-assumption request. Check the role ARN and trust relationship before changing
ECR upload permissions. Repeated `Assuming role with OIDC` messages are retries.

The workflow's **Show OIDC identity claims** step prints only selected identity
metadata. It never prints the token or the request credentials. Compare its output
with the IAM role's trust policy:

- `iss` must match the configured GitHub OIDC provider URL.
- `aud` must be `sts.amazonaws.com` in both the token and trust policy, and be an
  audience configured on the IAM identity provider.
- `sub` must exactly match the trusted subject. Use the actual claim from the log,
  including numeric IDs if present, instead of guessing the repository's format.
- `ref` should identify the branch you intended to publish from.

In GitHub's repository variables, confirm `AWS_ROLE_ARN` is the ARN of the same IAM
role whose trust policy you inspected. The Federated principal must identify the
GitHub OIDC provider in that role's AWS account. Do not broaden the subject to `*`
or add administrator permissions to resolve a subject mismatch.

If the role ARN, provider, audience, and subject all match and AWS still denies
the request, inspect the failed STS event in AWS CloudTrail and check organization
service control policies or other applicable explicit denies.
