"""Exercise deployment behavior with local AWS responses; never call AWS."""

import copy
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import deploy_frontend as deployment


CONFIG = {
    "AWS_REGION": "eu-north-1",
    "AWS_ROLE_ARN": "arn:aws:iam::123456789012:role/publisher",
    "ECS_CLUSTER": "test-cluster",
    "ECS_SERVICE": "test-frontend",
    "ECS_CONTAINER_NAME": "frontend",
    "IMAGE_URI": "123456789012.dkr.ecr.eu-north-1.amazonaws.com/frontend:new-image",
}
OLD_ARN = "arn:aws:ecs:eu-north-1:123456789012:task-definition/frontend:1"
NEW_ARN = "arn:aws:ecs:eu-north-1:123456789012:task-definition/frontend:2"


def task_definition():
    return {
        "family": "frontend", "taskDefinitionArn": OLD_ARN, "revision": 1,
        "status": "ACTIVE", "registeredAt": "2026-01-01", "registeredBy": "test",
        "compatibilities": ["FARGATE"], "requiresAttributes": [],
        "networkMode": "awsvpc", "requiresCompatibilities": ["FARGATE"],
        "cpu": "256", "memory": "512",
        "executionRoleArn": "arn:aws:iam::123456789012:role/execution",
        "runtimePlatform": {"cpuArchitecture": "X86_64", "operatingSystemFamily": "LINUX"},
        "volumes": [{"name": "shared"}],
        "containerDefinitions": [
            {"name": "frontend", "image": "old-image", "essential": True,
             "portMappings": [{"containerPort": 8080}],
             "environment": [{"name": "PUBLIC_SETTING", "value": "retained"}],
             "logConfiguration": {"logDriver": "awslogs"},
             "healthCheck": {"command": ["CMD-SHELL", "wget -q localhost:8080/health"]}},
            {"name": "sidecar", "image": "sidecar:stable"},
        ],
    }


def service(arn=OLD_ARN):
    return {
        "status": "ACTIVE", "taskDefinition": arn, "desiredCount": 1,
        "runningCount": 1, "pendingCount": 0,
        "deploymentController": {"type": "ECS"},
        "networkConfiguration": {"awsvpcConfiguration": {"assignPublicIp": "ENABLED"}},
        "deployments": [{"status": "PRIMARY", "taskDefinition": arn, "rolloutState": "COMPLETED"}],
    }


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        sleep = patch.object(deployment.time, "sleep")
        self.addCleanup(sleep.stop)
        self.sleep = sleep.start()
        output = patch("deploy_frontend.print")
        self.addCleanup(output.stop)
        self.output = output.start()

    def test_only_target_image_changes_and_runtime_configuration_survives(self):
        original = task_definition()
        result = deployment.prepare_task_definition(original, "frontend", CONFIG["IMAGE_URI"])
        expected = copy.deepcopy(original)
        for field in deployment.READ_ONLY_FIELDS:
            expected.pop(field, None)
        expected["containerDefinitions"][0]["image"] = CONFIG["IMAGE_URI"]
        self.assertEqual(result, expected)
        self.assertEqual(original["containerDefinitions"][0]["image"], "old-image")

    def test_missing_or_duplicate_container_is_rejected(self):
        with self.assertRaises(ValueError):
            deployment.prepare_task_definition(task_definition(), "wrong-name", "new")
        source = task_definition()
        source["containerDefinitions"].append({"name": "frontend", "image": "duplicate"})
        with self.assertRaises(ValueError):
            deployment.prepare_task_definition(source, "frontend", "new")

    def test_missing_configuration_fails_before_aws_is_called(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaisesRegex(ValueError, "ECS_SERVICE"):
            deployment.load_config()

    def run_deployment(self, initial=None, final=None):
        initial = service() if initial is None else initial
        final = service(NEW_ARN) if final is None else final
        calls = []
        definitions = []

        def fake_ecs(config, operation, *arguments):
            calls.append((operation, arguments))
            if operation == "describe-services":
                count = sum(name == operation for name, _ in calls)
                return {"services": [initial if count == 1 else final]}
            if operation == "describe-task-definition":
                return {"taskDefinition": task_definition()}
            if operation == "register-task-definition":
                path = arguments[1].removeprefix("file://")
                definitions.append(json.loads(Path(path).read_text(encoding="utf-8")))
                return {"taskDefinition": {"taskDefinitionArn": NEW_ARN}}
            if operation in {"update-service", "wait"}:
                return {}
            self.fail(f"Unexpected operation: {operation}")

        return fake_ecs, calls, definitions

    def test_deploys_registered_revision_and_preserves_service_network_and_count(self):
        fake, calls, definitions = self.run_deployment()
        with patch.object(deployment, "ecs", side_effect=fake), patch.object(deployment, "record_success") as success:
            self.assertEqual(deployment.deploy(CONFIG), NEW_ARN)
            success.assert_called_once_with(CONFIG, NEW_ARN)
        self.assertEqual(definitions[0]["containerDefinitions"][0]["image"], CONFIG["IMAGE_URI"])
        update = next(arguments for name, arguments in calls if name == "update-service")
        self.assertEqual(update, ("--cluster", "test-cluster", "--service", "test-frontend",
                                  "--task-definition", NEW_ARN))
        self.assertEqual([name for name, _ in calls][-2:], ["wait", "describe-services"])

    def test_stable_rollback_is_reported_as_failure(self):
        fake, _, _ = self.run_deployment(final=service(OLD_ARN))
        with patch.object(deployment, "ecs", side_effect=fake), patch.object(deployment, "record_success") as success:
            with self.assertRaisesRegex(RuntimeError, "rolled back"):
                deployment.deploy(CONFIG)
            success.assert_not_called()

    def test_incomplete_rollout_is_reported_as_failure(self):
        final = service(NEW_ARN)
        final["deployments"][0]["rolloutState"] = "IN_PROGRESS"
        fake, _, _ = self.run_deployment(final=final)
        with patch.object(deployment, "ecs", side_effect=fake), self.assertRaises(RuntimeError):
            deployment.deploy(CONFIG)

    def test_in_progress_metadata_is_retried_until_completed(self):
        progress = service(NEW_ARN)
        progress["deployments"][0]["rolloutState"] = "IN_PROGRESS"
        with patch.object(deployment, "read_service", side_effect=[progress, service(NEW_ARN)]):
            result = deployment.wait_for_revision(CONFIG, NEW_ARN, max_attempts=2, interval=1)
        self.assertEqual(result["taskDefinition"], NEW_ARN)
        self.sleep.assert_called_once_with(1)

    def test_missing_metadata_is_retried_but_not_silently_accepted(self):
        missing = service(NEW_ARN)
        missing["deployments"][0].pop("rolloutState")
        with patch.object(deployment, "read_service", return_value=missing):
            with self.assertRaisesRegex(RuntimeError, "not reported"):
                deployment.wait_for_revision(CONFIG, NEW_ARN, max_attempts=2, interval=1)

    def test_failed_rollout_reports_reason_and_service_events(self):
        failed = service(NEW_ARN)
        failed["deployments"][0].update(
            rolloutState="FAILED", rolloutStateReason="Container health checks failed",
        )
        failed["events"] = [{"message": "Task failed container health checks"}]
        with patch.object(deployment, "read_service", return_value=failed):
            with self.assertRaisesRegex(RuntimeError, "Container health checks failed"):
                deployment.wait_for_revision(CONFIG, NEW_ARN)
        self.assertTrue(any("Task failed container health checks" in str(call)
                            for call in self.output.call_args_list))

    def test_failed_rollout_without_reason_is_handled(self):
        failed = service(NEW_ARN)
        failed["deployments"][0].update(rolloutState="FAILED", rolloutStateReason=None)
        with patch.object(deployment, "read_service", return_value=failed):
            with self.assertRaisesRegex(RuntimeError, "no reason reported"):
                deployment.wait_for_revision(CONFIG, NEW_ARN)

    def test_waiter_failure_reports_service_state_and_keeps_job_failed(self):
        fake, _, _ = self.run_deployment()

        def fail_wait(config, operation, *arguments):
            if operation == "wait":
                raise subprocess.CalledProcessError(255, ["aws", "ecs", "wait"], stderr="Waiter timed out")
            return fake(config, operation, *arguments)

        with patch.object(deployment, "ecs", side_effect=fail_wait), patch.object(deployment, "record_success") as success:
            with self.assertRaises(subprocess.CalledProcessError):
                deployment.deploy(CONFIG)
            success.assert_not_called()
        self.assertTrue(any("ECS deployment diagnostics" in str(call)
                            for call in self.output.call_args_list))

    def test_one_stale_service_read_is_tolerated(self):
        with patch.object(deployment, "read_service", side_effect=[service(), service(NEW_ARN)]):
            result = deployment.wait_for_revision(CONFIG, NEW_ARN, max_attempts=2, interval=1)
        self.assertEqual(result["taskDefinition"], NEW_ARN)

    def test_pending_tasks_are_not_reported_as_success(self):
        pending = service(NEW_ARN)
        pending["pendingCount"] = 1
        with patch.object(deployment, "read_service", return_value=pending):
            with self.assertRaisesRegex(RuntimeError, "Timed out"):
                deployment.wait_for_revision(CONFIG, NEW_ARN, max_attempts=1)

    def test_diagnostics_do_not_dump_container_settings(self):
        current = service(NEW_ARN)
        current["containerDefinitions"] = [{"environment": [{"value": "secret-marker"}]}]
        deployment.report_service_state(current, NEW_ARN)
        printed = str(self.output.call_args_list)
        self.assertNotIn("secret-marker", printed)
        self.assertIn("expectedTaskDefinition", printed)

    def test_scaled_to_zero_service_is_not_started_or_updated(self):
        initial = service()
        initial["desiredCount"] = 0
        fake, calls, _ = self.run_deployment(initial=initial)
        with patch.object(deployment, "ecs", side_effect=fake), self.assertRaisesRegex(RuntimeError, "scaled to zero"):
            deployment.deploy(CONFIG)
        self.assertEqual([name for name, _ in calls], ["describe-services"])

    def test_other_deployment_controller_is_rejected_without_writes(self):
        initial = service()
        initial["deploymentController"]["type"] = "CODE_DEPLOY"
        fake, calls, _ = self.run_deployment(initial=initial)
        with patch.object(deployment, "ecs", side_effect=fake), self.assertRaises(RuntimeError):
            deployment.deploy(CONFIG)
        self.assertEqual([name for name, _ in calls], ["describe-services"])

    def test_unknown_service_is_rejected(self):
        with patch.object(deployment, "ecs", return_value={"services": [], "failures": [{"reason": "MISSING"}]}):
            with self.assertRaisesRegex(RuntimeError, "could not be found"):
                deployment.deploy(CONFIG)


if __name__ == "__main__":
    unittest.main()
