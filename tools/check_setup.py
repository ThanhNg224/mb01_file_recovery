"""Check local build prerequisites without printing secrets or contacting services."""
from pathlib import Path
import json
import os
import re
import sys


def problems(root, environ, gradle_home):
    errors = []
    properties = {}
    try:
        gradle_properties = gradle_home / "gradle.properties"
        if gradle_properties.is_file():
            for line in gradle_properties.read_text(encoding="utf-8").splitlines():
                match = re.fullmatch(r"\s*(gpr\.(?:user|key))\s*[:=]\s*(\S.*?)\s*", line)
                if match:
                    properties[match[1]] = match[2]
    except (OSError, UnicodeError):
        errors.append("Could not read user Gradle properties.")
    if not all(properties.get(key) or environ.get(env, "").strip()
               for key, env in (("gpr.user", "GITHUB_USER"), ("gpr.key", "GITHUB_TOKEN"))):
        errors.append("Configure authorized GitHub Maven credentials (see README).")

    try:
        app_manifest = (root / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        expected = re.search(r'(?m)^\s*applicationId\s*=\s*"([^"]+)"\s*$', app_manifest)
    except (OSError, UnicodeError):
        expected = None
    if expected is None:
        errors.append("Could not read applicationId from app/build.gradle.kts.")
    try:
        config = json.loads((root / "app" / "google-services.json").read_text(encoding="utf-8"))
        clients = config["client"]
        if not isinstance(clients, list):
            raise ValueError("client must be a list")
        packages = {item["client_info"]["android_client_info"]["package_name"]
                    for item in clients if "android_client_info" in item["client_info"]}
        if expected and expected[1] not in packages:
            errors.append("Firebase config does not contain the configured Android application ID.")
    except FileNotFoundError:
        errors.append("Provide authorized app/google-services.json (see README).")
    except (OSError, UnicodeError, ValueError, KeyError, TypeError):
        errors.append("Firebase config is not readable or has an unexpected format.")
    return errors


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    gradle_home = Path(os.environ.get("GRADLE_USER_HOME") or Path.home() / ".gradle")
    failures = problems(root, os.environ, gradle_home)
    if failures:
        for failure in failures:
            print(failure, file=sys.stderr)
        sys.exit(1)
    print("Local configuration is present. Dependency access and build are not yet verified.")
