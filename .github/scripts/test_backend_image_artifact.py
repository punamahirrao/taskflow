"""Regression tests for publishing an image built during an earlier run attempt."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import backend_image_artifact as artifact


class ImageArtifactTests(unittest.TestCase):
    def test_failed_job_retry_uses_the_built_attempt_not_the_current_attempt(self):
        original_tag = "taskflow-backend:" + "a" * 40 + "-51107565368-1"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            metadata, archive, github_env = root / "image.json", root / "image.tar", root / "github-env"
            artifact.write_metadata(metadata, original_tag)
            with patch.dict(os.environ, {"GITHUB_RUN_ATTEMPT": "2"}), patch.object(artifact.subprocess, "run") as docker:
                artifact.load_artifact(metadata, archive, github_env)
            self.assertEqual(docker.call_args_list[1].args[0], ["docker", "image", "inspect", original_tag])
            self.assertEqual(github_env.read_text(), f"IMAGE_TAG={original_tag}\n")

    def test_missing_image_is_not_exported_for_publishing(self):
        tag = "taskflow-backend:" + "a" * 40 + "-1-1"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            metadata, github_env = root / "image.json", root / "github-env"
            artifact.write_metadata(metadata, tag)
            with patch.object(artifact.subprocess, "run", side_effect=[None, subprocess.CalledProcessError(1, ["docker", "image", "inspect"])]):
                with self.assertRaises(subprocess.CalledProcessError):
                    artifact.load_artifact(metadata, root / "image.tar", github_env)
            self.assertFalse(github_env.exists())

    def test_invalid_metadata_cannot_inject_github_environment_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            metadata = root / "image.json"
            metadata.write_text(json.dumps({"version": 1, "image_tag": "tag\nOTHER_VARIABLE=value"}))
            with patch.object(artifact.subprocess, "run") as docker:
                with self.assertRaises(ValueError):
                    artifact.load_artifact(metadata, root / "image.tar", root / "github-env")
            docker.assert_not_called()


if __name__ == "__main__":
    unittest.main()
