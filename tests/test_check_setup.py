"""Offline preflight tests; no SDK, network or service account needed."""
import json
import unittest
from tools.check_setup import problems


class MemoryPath:
    def __init__(self, files, path=""):
        self.files = files
        self.path = path

    def __truediv__(self, name):
        return MemoryPath(self.files, f"{self.path}/{name}")

    def is_file(self):
        return self.path in self.files

    def read_text(self, **_):
        if not self.is_file():
            raise FileNotFoundError(self.path)
        return self.files[self.path]


class SetupTest(unittest.TestCase):
    def setUp(self):
        self.files = {"/repo/app/build.gradle.kts": 'applicationId = "com.example.fixture"'}
        self.env = {"GITHUB_USER": "sample-user", "GITHUB_TOKEN": "fake-test-value"}
        self.root = MemoryPath(self.files, "/repo")
        self.gradle = MemoryPath(self.files, "/gradle")

    def scan(self, env=None):
        return problems(self.root, self.env if env is None else env, self.gradle)

    def config(self, package="com.example.fixture", mobile="synthetic-app-id", key="fake-key"):
        self.files["/repo/app/google-services.json"] = json.dumps({"project_info": {"project_id": "sample-project"}, "client": [{
            "client_info": {"android_client_info": {"package_name": package}, "mobilesdk_app_id": mobile},
            "api_key": [{"current_key": key}],
        }]})

    def test_missing_config_and_credentials(self):
        result = self.scan({})
        self.assertEqual(2, len(result))
        self.assertIn("credentials", result[0])
        self.assertIn("google-services.json", result[1])

    def test_valid_config_from_environment(self):
        self.config()
        self.assertEqual([], self.scan())

    def test_valid_config_from_user_gradle_properties(self):
        self.files["/gradle/gradle.properties"] = "gpr.user = test-user\ngpr.key: test-key"
        self.config()
        self.assertEqual([], self.scan({}))

    def test_wrong_android_client(self):
        self.config(package="com.example.other")
        self.assertEqual(["Firebase config does not contain the configured Android application ID."], self.scan())

    def test_malformed_android_client(self):
        self.files["/repo/app/google-services.json"] = '{"client":[{"client_info":{"android_client_info":[]}}]}'
        self.assertEqual(["Firebase config is not readable or has an unexpected format."], self.scan())

    def test_partial_client_does_not_pass(self):
        for mobile, key in (("", "fake-key"), ("synthetic-app-id", "")):
            with self.subTest(mobile=mobile, key=key):
                self.config(mobile=mobile, key=key)
                self.assertEqual(["Firebase Android client is missing a mobile app ID or API key."], self.scan())


    def test_missing_project_id(self):
        self.config()
        path = "/repo/app/google-services.json"
        config = json.loads(self.files[path])
        del config["project_info"]
        self.files[path] = json.dumps(config)
        self.assertEqual(["Firebase config is missing a project ID."], self.scan())


if __name__ == "__main__":
    unittest.main()
