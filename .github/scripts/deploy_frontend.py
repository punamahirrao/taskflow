"""Update an existing ECS service using the image published by this workflow."""

import argparse
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


REQUIRED_VARIABLES = (
    "AWS_REGION", "AWS_ROLE_ARN", "ECS_CLUSTER", "ECS_SERVICE",
    "ECS_CONTAINER_NAME", "IMAGE_URI",
)
READ_ONLY_FIELDS = {
    "taskDefinitionArn", "revision", "status", "requiresAttributes",
    "compatibilities", "registeredAt", "registeredBy", "deregisteredAt",
}


def load_config():
    config = {name: os.environ.get(name, "").strip() for name in REQUIRED_VARIABLES}
    missing = [name for name, value in config.items() if not value]
    if missing:
        raise ValueError("Set the required deployment variables: " + ", ".join(missing))
    return config


def ecs(config, operation, *arguments):
    result = subprocess.run(
        ["aws", "ecs", operation, *arguments, "--region", config["AWS_REGION"],
         "--output", "json", "--no-cli-pager"],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else {}


def read_service(config):
    response = ecs(config, "describe-services", "--cluster", config["ECS_CLUSTER"],
                   "--services", config["ECS_SERVICE"])
    services = response.get("services", [])
    if response.get("failures") or len(services) != 1:
        raise RuntimeError("The configured ECS service could not be found in this cluster.")
    service = services[0]
    if service.get("status") != "ACTIVE":
        raise RuntimeError("The configured ECS service is not ACTIVE.")
    return service


def prepare_task_definition(source, container_name, image_uri):
    definition = copy.deepcopy(source)
    matches = [container for container in definition.get("containerDefinitions", [])
               if container.get("name") == container_name]
    if len(matches) != 1:
        raise ValueError("ECS_CONTAINER_NAME must match exactly one container in the task definition.")
    matches[0]["image"] = image_uri
    for field in READ_ONLY_FIELDS:
        definition.pop(field, None)
    return definition


def record_success(config, task_definition_arn):
    print(f"Deployed {config['IMAGE_URI']} to {config['ECS_CLUSTER']}/{config['ECS_SERVICE']}.")
    print(f"Active task definition: {task_definition_arn}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    label = os.environ.get("ECS_APPLICATION_LABEL", "Frontend")
    public_port = os.environ.get("ECS_PUBLIC_PORT", "8080")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as report:
            report.write(
                f"### {label} deployed to ECS\n\n"
                f"- Image: `{config['IMAGE_URI']}`\n"
                f"- Cluster: `{config['ECS_CLUSTER']}`\n"
                f"- Service: `{config['ECS_SERVICE']}`\n"
                f"- Task definition: `{task_definition_arn}`\n\n"
                f"Configured public port: {public_port}. "
                "Task replacement can change the public IP. Update DNS or frontend configuration as required.\n"
            )


def report_service_state(service, expected_arn):
    """Log deployment metadata without dumping container settings or credentials."""
    snapshot = {
        "expectedTaskDefinition": expected_arn,
        **{key: service.get(key) for key in (
            "serviceArn", "taskDefinition", "desiredCount", "runningCount", "pendingCount",
        )},
        "deployments": [
            {key: item.get(key) for key in (
                "id", "status", "taskDefinition", "rolloutState", "rolloutStateReason",
                "desiredCount", "runningCount", "pendingCount", "failedTasks",
            )}
            for item in service.get("deployments", [])
        ],
        "recentEvents": [
            {key: event.get(key) for key in ("createdAt", "message")}
            for event in service.get("events", [])[:5]
        ],
    }
    print("ECS deployment diagnostics:\n" + json.dumps(snapshot, indent=2))


def wait_for_revision(config, expected_arn, max_attempts=36, interval=5):
    """Allow rollout metadata to settle after the task-count stability waiter."""
    mismatches = 0
    previous_state = None
    for attempt in range(max_attempts):
        service = read_service(config)
        deployments = service.get("deployments", [])
        expected = next((item for item in deployments
                         if item.get("taskDefinition") == expected_arn), None)
        primary = next((item for item in deployments if item.get("status") == "PRIMARY"), None)
        state = expected.get("rolloutState") if expected else None
        current_state = (service.get("taskDefinition"), state, service.get("desiredCount"),
                         service.get("runningCount"), service.get("pendingCount"))
        if current_state != previous_state:
            print(f"Waiting for {expected_arn}: current={current_state[0]}, "
                  f"rollout={state or 'not yet reported'}, "
                  f"desired={current_state[2]}, running={current_state[3]}, pending={current_state[4]}")
            previous_state = current_state

        failure = None
        if expected and state == "FAILED":
            failure = "ECS marked the new deployment FAILED: " + (expected.get("rolloutStateReason") or "no reason reported")
        elif service.get("desiredCount", 0) < 1:
            failure = "The ECS service was scaled to zero during deployment."

        matches = (service.get("taskDefinition") == expected_arn
                   and primary is not None and primary.get("taskDefinition") == expected_arn)
        if matches:
            mismatches = 0
        else:
            # Briefly tolerate stale reads, but never accept a stable older revision.
            mismatches += 1
            if mismatches >= 3 and not failure:
                failure = (f"Expected {expected_arn}, but the service now selects "
                           f"{service.get('taskDefinition')}. It may have rolled back "
                           "or been updated by another deployment.")

        if failure:
            report_service_state(service, expected_arn)
            raise RuntimeError(failure)

        if (matches and len(deployments) == 1 and state == "COMPLETED"
                and service.get("runningCount") == service.get("desiredCount")
                and service.get("pendingCount", 0) == 0):
            return service
        if attempt + 1 < max_attempts:
            time.sleep(interval)

    report_service_state(service, expected_arn)
    raise RuntimeError(
        f"Timed out waiting for {expected_arn} to report a completed rollout. "
        f"Last rollout state: {state or 'not reported'}. See ECS deployment diagnostics above."
    )


def deploy(config):
    service = read_service(config)
    if service.get("desiredCount", 0) < 1:
        raise RuntimeError("The service is scaled to zero. Set its desired count before deploying.")
    if service.get("deploymentController", {}).get("type", "ECS") != "ECS":
        raise RuntimeError("This workflow requires an ECS rolling-update deployment controller.")

    source = ecs(config, "describe-task-definition", "--task-definition",
                 service["taskDefinition"])["taskDefinition"]
    definition = prepare_task_definition(
        source, config["ECS_CONTAINER_NAME"], config["IMAGE_URI"],
    )
    with tempfile.TemporaryDirectory(prefix="frontend-ecs-") as temporary_directory:
        definition_path = Path(temporary_directory) / "task-definition.json"
        definition_path.write_text(json.dumps(definition), encoding="utf-8")
        registered = ecs(config, "register-task-definition", "--cli-input-json",
                         f"file://{definition_path.as_posix()}")
    new_arn = registered["taskDefinition"]["taskDefinitionArn"]
    print(f"Registered new task definition: {new_arn}")
    ecs(config, "update-service", "--cluster", config["ECS_CLUSTER"],
        "--service", config["ECS_SERVICE"], "--task-definition", new_arn)
    try:
        ecs(config, "wait", "services-stable", "--cluster", config["ECS_CLUSTER"],
            "--services", config["ECS_SERVICE"])
    except subprocess.CalledProcessError:
        try:
            report_service_state(read_service(config), new_arn)
        except (subprocess.CalledProcessError, RuntimeError) as diagnostic_error:
            print(f"Unable to read additional ECS diagnostics: {diagnostic_error}", file=sys.stderr)
        raise

    wait_for_revision(config, new_arn)
    record_success(config, new_arn)
    return new_arn


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    arguments = parser.parse_args()
    try:
        config = load_config()
        if arguments.validate_only:
            print("Deployment configuration is present; no AWS requests were made.")
        else:
            deploy(config)
    except subprocess.CalledProcessError as error:
        print(error.stderr or str(error), file=sys.stderr)
        return 1
    except (ValueError, RuntimeError, KeyError) as error:
        print(f"Deployment failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
