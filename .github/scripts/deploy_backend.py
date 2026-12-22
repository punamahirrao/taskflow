"""Backend entry point for the tested ECS image-update helper; no migrations."""

import os

from deploy_frontend import main


if __name__ == "__main__":
    os.environ.setdefault("ECS_APPLICATION_LABEL", "Backend")
    os.environ.setdefault("ECS_PUBLIC_PORT", "443")
    raise SystemExit(main())
