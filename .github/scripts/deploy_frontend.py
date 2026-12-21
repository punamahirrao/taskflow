"""Update an existing ECS service using the image published by this workflow."""

import argparse
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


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
    if summary:
        with Path(summary).open("a", encoding="utf-8") as report:
            report.write(
                "### Frontend deployed to ECS\n\n"
                f"- Image: `{config['IMAGE_URI']}`\n"
                f"- Cluster: `{config['ECS_CLUSTER']}`\n"
                f"- Service: `{config['ECS_SERVICE']}`\n"
                f"- Task definition: `{task_definition_arn}`\n\n"
                "Open the running task's current public IP on port 8080. "
                "Task replacement can change that IP.\n"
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
    ecs(config, "update-service", "--cluster", config["ECS_CLUSTER"],
        "--service", config["ECS_SERVICE"], "--task-definition", new_arn)
    ecs(config, "wait", "services-stable", "--cluster", config["ECS_CLUSTER"],
        "--services", config["ECS_SERVICE"])

    # A rollback can also produce a stable service. Verify the intended revision.
    deployed = read_service(config)
    deployments = deployed.get("deployments", [])
    if (deployed.get("taskDefinition") != new_arn or len(deployments) != 1
            or deployments[0].get("taskDefinition") != new_arn
            or deployments[0].get("rolloutState") != "COMPLETED"
            or deployed.get("desiredCount", 0) < 1
            or deployed.get("runningCount") != deployed.get("desiredCount")
            or deployed.get("pendingCount", 0) != 0):
        raise RuntimeError(
            "The expected ECS revision did not complete deployment; "
            "the service may have rolled back or been updated elsewhere."
        )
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
