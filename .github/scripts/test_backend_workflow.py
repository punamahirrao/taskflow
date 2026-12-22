"""Check release gates and shared backend deployment behavior without AWS."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deploy_frontend as deployment

try:
    import yaml
except ModuleNotFoundError:
    yaml = None


ROOT = Path(__file__).resolve().parents[2]


class BackendWorkflowTests(unittest.TestCase):
    @unittest.skipIf(yaml is None, "PyYAML is installed by the backend CI dependency step")
    def test_backend_uses_the_same_release_triggers_and_jobs_as_frontend(self):
        workflow = yaml.load(
            (ROOT / ".github/workflows/backend-docker.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        frontend = yaml.load(
            (ROOT / ".github/workflows/frontend-docker.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        self.assertEqual(set(workflow["jobs"]), set(frontend["jobs"]))
        self.assertEqual(set(workflow["on"]), set(frontend["on"]))
        self.assertFalse(workflow["on"]["workflow_dispatch"])
        self.assertEqual(workflow["jobs"]["docker"]["env"]["PUBLISH_TO_ECR"], frontend["jobs"]["docker"]["env"]["PUBLISH_TO_ECR"])
        self.assertEqual(workflow["jobs"]["deploy"]["if"], frontend["jobs"]["deploy"]["if"])
        for job in workflow["jobs"].values():
            self.assertNotIn("environment", job)
        docker = workflow["jobs"]["docker"]
        self.assertEqual(docker["env"]["ECR_REPOSITORY"], "taskflow-backend")
        build_step = next(step for step in docker["steps"] if step.get("uses", "").startswith("docker/build-push-action@"))
        push_step = next(step for step in docker["steps"] if step.get("id") == "push")
        self.assertEqual(build_step["with"]["tags"], "${{ env.IMAGE_TAG }}")
        self.assertIn('docker tag "$IMAGE_TAG"', push_step["run"])
        self.assertEqual(push_step["if"], "env.PUBLISH_TO_ECR == 'true'")
        auth = next(step for step in docker["steps"] if step.get("uses", "").startswith("aws-actions/configure-aws-credentials@"))
        self.assertEqual(auth["if"], "env.PUBLISH_TO_ECR == 'true'")
        self.assertEqual(workflow["jobs"]["deploy"]["needs"], "docker")
        self.assertEqual(workflow["jobs"]["deploy"]["env"]["IMAGE_URI"], "${{ needs.docker.outputs.image_uri }}")
        deployment_step = next(step for step in workflow["jobs"]["deploy"]["steps"] if step.get("name") == "Validate backend deployment variables")
        for variable in ("BACKEND_AWS_ROLE_ARN", "BACKEND_ECS_CLUSTER", "BACKEND_ECS_SERVICE", "BACKEND_ECS_CONTAINER_NAME"):
            self.assertIn(variable, deployment_step["run"])
        self.assertFalse(any("artifact@" in step.get("uses", "") for step in docker["steps"]))
        for job in ["build", "test"]:
            self.assertNotIn("id-token", workflow["jobs"][job].get("permissions", {}))

    def test_backend_trust_uses_the_main_branch_like_frontend(self):
        policy = json.loads((ROOT / "deploy/backend/iam-github-oidc-trust.example.json").read_text())
        conditions = policy["Statement"][0]["Condition"]["StringEquals"]
        self.assertEqual(conditions["token.actions.githubusercontent.com:aud"], "sts.amazonaws.com")
        subject = conditions["token.actions.githubusercontent.com:sub"]
        self.assertTrue(subject.endswith(":ref:refs/heads/main"))
        self.assertNotIn(":environment:", subject)

    def test_backend_summary_is_labeled_correctly(self):
        config = {"IMAGE_URI": "example/backend@sha256:example", "ECS_CLUSTER": "cluster", "ECS_SERVICE": "backend"}
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            with patch.dict(os.environ, {
                "GITHUB_STEP_SUMMARY": str(summary), "ECS_APPLICATION_LABEL": "Backend", "ECS_PUBLIC_PORT": "443",
            }), patch("deploy_frontend.print"):
                deployment.record_success(config, "example-task-definition")
            self.assertIn("Backend deployed", summary.read_text())
            self.assertIn("443", summary.read_text())
            self.assertNotIn("Frontend", summary.read_text())

    def test_publishing_policy_covers_manifest_checks_and_scopes_repository_access(self):
        policy = json.loads((ROOT / "deploy/backend/iam-ecr-publish.example.json").read_text())
        grants = [statement for statement in policy["Statement"] if statement["Effect"] == "Allow"]
        repository = next(statement for statement in grants if statement["Sid"] == "PublishOnlyTaskflowBackend")
        required = {
            "ecr:BatchGetImage", "ecr:BatchCheckLayerAvailability",
            "ecr:InitiateLayerUpload", "ecr:UploadLayerPart",
            "ecr:CompleteLayerUpload", "ecr:PutImage",
            "ecr:DescribeRepositories", "ecr:DescribeImages",
        }
        self.assertTrue(required.issubset(set(repository["Action"])))
        self.assertTrue(repository["Resource"].endswith(":repository/taskflow-backend"))
        self.assertNotIn("*", repository["Resource"])
        wildcard = [statement for statement in grants if statement["Resource"] == "*"]
        self.assertEqual(len(wildcard), 1)
        self.assertEqual(wildcard[0]["Action"], "ecr:GetAuthorizationToken")

    def test_backend_https_example_has_no_load_balancer_or_plaintext_secrets(self):
        folder = ROOT / "deploy/backend"
        service = json.loads((folder / "ecs-service.example.json").read_text())
        task = json.loads((folder / "ecs-task-definition.https.example.json").read_text())
        self.assertNotIn("loadBalancers", service)
        self.assertEqual(service["networkConfiguration"]["awsvpcConfiguration"]["assignPublicIp"], "ENABLED")
        backend = next(c for c in task["containerDefinitions"] if c["name"] == "backend")
        env = {item["name"]: item["value"] for item in backend["environment"]}
        self.assertNotIn("CLOUD_MYSQL_PASSWORD", env)
        self.assertNotIn("CLOUD_SECRET_KEY", env)
        self.assertEqual(env["SECURE_SSL_REDIRECT"], "true")
        self.assertIn("/readyz", backend["healthCheck"]["command"])


if __name__ == "__main__":
    unittest.main()
