"""Keep the image tag from the build attempt when a publish job is retried."""

import argparse
import json
from pathlib import Path
import re
import subprocess


TAG = re.compile(r"taskflow-backend:[0-9a-f]{40,64}-[0-9]+-[0-9]+")


def checked_tag(value):
    if not isinstance(value, str) or not TAG.fullmatch(value):
        raise ValueError("The backend artifact contains an invalid build tag.")
    return value


def write_metadata(path, image_tag):
    path.write_text(json.dumps({"version": 1, "image_tag": checked_tag(image_tag)}) + "\n", encoding="utf-8")


def load_artifact(metadata, archive, github_env):
    record = json.loads(metadata.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("version") != 1:
        raise ValueError("Unsupported backend image artifact metadata.")
    image_tag = checked_tag(record.get("image_tag"))
    subprocess.run(["docker", "load", "--input", str(archive)], check=True)
    subprocess.run(["docker", "image", "inspect", image_tag], check=True, stdout=subprocess.DEVNULL)
    with github_env.open("a", encoding="utf-8") as output:
        output.write(f"IMAGE_TAG={image_tag}\n")
    print(f"Loaded tested backend image: {image_tag}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    write = sub.add_parser("write")
    write.add_argument("--image", required=True)
    write.add_argument("--output", type=Path, required=True)
    load = sub.add_parser("load")
    load.add_argument("--metadata", type=Path, required=True)
    load.add_argument("--archive", type=Path, required=True)
    load.add_argument("--github-env", type=Path, required=True)
    args = parser.parse_args()
    if args.operation == "write":
        write_metadata(args.output, args.image)
    else:
        load_artifact(args.metadata, args.archive, args.github_env)


if __name__ == "__main__":
    main()
