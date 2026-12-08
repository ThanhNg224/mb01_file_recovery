"""Check local build prerequisites without printing secrets or contacting services."""
from pathlib import Path
import json
import os
import re
import sys


def present_string(value):
    return isinstance(value, str) and bool(value.strip())


def has_firebase_client_fields(info, item):
    keys = item.get("api_key")
    return present_string(info.get("mobilesdk_app_id")) and isinstance(keys, list) and any(
        isinstance(key, dict) and present_string(key.get("current_key")) for key in keys
    )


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
        if not isinstance(clients, list) or any(not isinstance(item, dict) for item in clients):
            raise ValueError("client must be a list of objects")
        android_clients = []
        for item in clients:
            info = item["client_info"]
            if not isinstance(info, dict):
                raise ValueError("client_info must be an object")
            if "android_client_info" not in info:
                continue
            android = info["android_client_info"]
            if not isinstance(android, dict) or not present_string(android.get("package_name")):
                raise ValueError("android_client_info must have a package name")
            if expected and android["package_name"] == expected[1]:
                android_clients.append((info, item))
        if expected and not android_clients:
            errors.append("Firebase config does not contain the configured Android application ID.")
        elif android_clients and not any(has_firebase_client_fields(info, item)
                                         for info, item in android_clients):
            errors.append("Firebase Android client is missing a mobile app ID or API key.")
        elif android_clients:
            project = config.get("project_info")
            if not isinstance(project, dict) or not present_string(project.get("project_id")):
                errors.append("Firebase config is missing a project ID.")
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
