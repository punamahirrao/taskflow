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
    def test_remote_jobs_require_explicit_manual_inputs_and_environment(self):
        workflow = yaml.load(
            (ROOT / ".github/workflows/backend-docker.yml").read_text(),
            Loader=yaml.BaseLoader,
        )
        inputs = workflow["on"]["workflow_dispatch"]["inputs"]
        self.assertEqual(inputs["publish_image"]["default"], "true")
        self.assertEqual(inputs["deploy_backend"]["default"], "false")
        for job in ["publish", "deploy"]:
            self.assertIn("workflow_dispatch", workflow["jobs"][job]["if"])
            self.assertIn("inputs.publish_image", workflow["jobs"][job]["if"])
            self.assertEqual(workflow["jobs"][job]["environment"], "backend-production")
        self.assertIn("inputs.deploy_backend", workflow["jobs"]["deploy"]["if"])
        self.assertEqual(workflow["jobs"]["publish"]["env"]["ECR_REPOSITORY"], "taskflow-backend")
        self.assertNotIn("IMAGE_TAG", workflow["jobs"]["publish"]["env"])
        for job in ["build", "test", "docker"]:
            self.assertNotIn("id-token", workflow["jobs"][job].get("permissions", {}))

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
