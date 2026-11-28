import importlib.util
import os
import shutil
import subprocess
import sys
import unittest
import uuid
from contextlib import contextmanager
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import apcp_core_files as core_files  # noqa: E402


def load_script_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextmanager
def temporary_project():
    parent = Path(os.environ.get("APCP_TEST_TMPDIR", ROOT / "tmp"))
    parent.mkdir(parents=True, exist_ok=True)
    path = parent / f"apcp-test-{uuid.uuid4().hex}"
    path.mkdir()
    try:
        yield str(path)
    finally:
        shutil.rmtree(path, ignore_errors=True)


class ApcpToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gather = load_script_module("apcp_gather", SCRIPTS / "apcp-gather.py")

    def write_profile_files(self, root, profile):
        for relative in core_files.get_profile_files(profile):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {relative}\n", encoding="utf-8")

    def test_all_profile_files_exist_in_repository(self):
        for profile in core_files.available_profiles():
            with self.subTest(profile=profile):
                for relative in core_files.get_profile_files(profile):
                    self.assertTrue((ROOT / relative).is_file(), relative)

    def test_default_gather_uses_core_profile(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")
            ai_main = root / "rules" / "AI_MAIN.md"
            ai_main.write_text(
                "# rules/AI_MAIN.md  \n\n\nBody line   \n",
                encoding="utf-8",
            )

            result = self.gather.gather_context(caveman_mode=True, root=root)

            self.assertEqual(result, 0)
            bundle = (root / "PROMPT_READY.txt").read_text(encoding="utf-8")
            self.assertIn("Profile: core", bundle)
            self.assertIn(
                "Compaction: whitespace-trimmed, repeated blank lines collapsed",
                bundle,
            )
            self.assertIn("=== START OF FILE: rules/AI_MAIN.md ===", bundle)
            self.assertIn("# rules/AI_MAIN.md\n\nBody line\n", bundle)
            self.assertNotIn("# rules/AI_MAIN.md  \n\n\nBody line   \n", bundle)
            self.assertNotIn(
                "=== START OF FILE: templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md ===",
                bundle,
            )

    def test_gather_fails_when_selected_file_is_missing(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")
            (root / "rules" / "AI_MAIN.md").unlink()

            result = self.gather.gather_context(caveman_mode=True, root=root)

            self.assertEqual(result, 1)
            self.assertFalse((root / "PROMPT_READY.txt").exists())

    def test_profile_config_can_include_and_exclude_known_files(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "web")
            config = root / "apcp-profile.json"
            config.write_text(
                '{\n'
                '  "profile": "web",\n'
                '  "include": ["rules/MACP_IMPLEMENTATION_GUIDE.md"],\n'
                '  "exclude": ["templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md"]\n'
                '}\n',
                encoding="utf-8",
            )
            macp = root / "rules" / "MACP_IMPLEMENTATION_GUIDE.md"
            macp.parent.mkdir(parents=True, exist_ok=True)
            macp.write_text("# rules/MACP_IMPLEMENTATION_GUIDE.md\n", encoding="utf-8")

            result = self.gather.gather_context(caveman_mode=False, root=root)

            self.assertEqual(result, 0)
            bundle = (root / "PROMPT_READY.txt").read_text(encoding="utf-8")
            self.assertIn("Profile: web", bundle)
            self.assertIn("=== START OF FILE: rules/MACP_IMPLEMENTATION_GUIDE.md ===", bundle)
            self.assertNotIn(
                "=== START OF FILE: templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md ===",
                bundle,
            )

    def test_installer_dry_run_does_not_write_target_files(self):
        with temporary_project() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "apcp-install.py"),
                    "--target",
                    directory,
                    "--profile",
                    "cli",
                    "--dry-run",
                ],
                cwd=ROOT,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=30,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("Installing Nexus-APCP profile: cli", result.stdout)
            self.assertFalse((Path(directory) / "apcp-profile.json").exists())

    def test_validator_supports_named_checks(self):
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "validate-repo.py"),
                "--only",
                "required-files",
            ],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=30,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("OK: required files", result.stdout)

    def test_ponytail_files_in_core_and_specialized_lists(self):
        self.assertIn(
            "rules/PONYTAIL_LAZY_DEV_PROTOCOL.md",
            core_files.BASE_CONTEXT_FILES,
        )
        self.assertIn(
            "rules/PONYTAIL_REVIEW_PROTOCOL.md",
            core_files.SPECIALIZED_CONTEXT_FILES,
        )
        self.assertIn(
            "rules/PONYTAIL_LAZY_DEV_PROTOCOL.md",
            core_files.CORE_FILES,
        )

    def test_ponytail_off_excludes_ponytail_files_from_bundle(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")
            config = root / "apcp-profile.json"
            config.write_text(
                '{\n'
                '  "profile": "core",\n'
                '  "ponytail": "off",\n'
                '  "include": [],\n'
                '  "exclude": []\n'
                '}\n',
                encoding="utf-8",
            )

            result = self.gather.gather_context(caveman_mode=False, root=root)

            self.assertEqual(result, 0)
            bundle = (root / "PROMPT_READY.txt").read_text(encoding="utf-8")
            self.assertIn("Ponytail Mode: off", bundle)
            self.assertNotIn("PONYTAIL_LAZY_DEV_PROTOCOL", bundle)

    def test_ponytail_full_includes_ponytail_files_in_bundle(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")

            result = self.gather.gather_context(caveman_mode=False, root=root)

            self.assertEqual(result, 0)
            bundle = (root / "PROMPT_READY.txt").read_text(encoding="utf-8")
            self.assertIn("Ponytail Mode: full", bundle)
            self.assertIn("PONYTAIL_LAZY_DEV_PROTOCOL", bundle)

    def test_installer_config_includes_ponytail_field(self):
        with temporary_project() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "apcp-install.py"),
                    "--target",
                    directory,
                    "--profile",
                    "core",
                ],
                cwd=ROOT,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=30,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            import json
            config = json.loads(
                (Path(directory) / "apcp-profile.json").read_text(encoding="utf-8")
            )
            self.assertEqual(config.get("ponytail"), "full")

    def test_core_profile_is_lean_and_excludes_specialized_guides(self):
        core_list = core_files.get_profile_files("core")
        total_bytes = sum((ROOT / rel).stat().st_size for rel in core_list)
        self.assertLess(total_bytes, 30 * 1024)
        self.assertNotIn("rules/DOMAIN_SPECIFIC_GITIGNORE_PROTOCOLS.md", core_list)
        self.assertIn("rules/CAVEMAN_RULES.md", core_list)
        self.assertIn("rules/EMOJI_POLICY.md", core_list)

    def test_new_profiles_resolve_valid_files(self):
        for profile in ("skills", "security", "design", "content"):
            files = core_files.get_profile_files(profile)
            self.assertTrue(files)
            for rel in files:
                self.assertTrue((ROOT / rel).is_file(), rel)

    def test_gather_omits_absolute_path_and_supports_new_targets(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")
            for target_name, marker in (
                ("codex", "## FILE: rules/AI_MAIN.md"),
                ("antigravity", '<context_file path="rules/AI_MAIN.md">'),
            ):
                result = self.gather.gather_context(
                    caveman_mode=True,
                    target=target_name,
                    ponytail="off",
                    root=root,
                )
                self.assertEqual(result, 0)
                bundle = (root / "PROMPT_READY.txt").read_text(encoding="utf-8")
                self.assertNotIn(str(root), bundle)
                self.assertIn(f"Project: {root.name}", bundle)
                self.assertIn("Ponytail Mode: off", bundle)
                self.assertIn(marker, bundle)
                self.assertIn("Follow rules in rules/CAVEMAN_RULES.md.", bundle)

    def test_gather_rejects_invalid_ponytail_mode(self):
        with temporary_project() as directory:
            root = Path(directory)
            self.write_profile_files(root, "core")
            result = self.gather.gather_context(ponytail="invalid", root=root)
            self.assertEqual(result, 1)

    def test_installer_persists_stack_field(self):
        with temporary_project() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "apcp-install.py"),
                    "--target",
                    directory,
                    "--profile",
                    "skills",
                    "--stack",
                    "python",
                ],
                cwd=ROOT,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            import json
            config = json.loads(
                (Path(directory) / "apcp-profile.json").read_text(encoding="utf-8")
            )
            self.assertEqual(config.get("profile"), "skills")
            self.assertEqual(config.get("stack"), "python")

    def test_validator_runs_personal_and_mojibake_checks(self):
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "validate-repo.py"),
                "--only",
                "no-personal-attribution",
                "--only",
                "no-mojibake",
                "--only",
                "skill-bundle",
            ],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_skill_bundle_validator_passes(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_skill.py")],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("references=13", result.stdout)

    def test_game_profile_includes_unity_protocol(self):
        game_files = core_files.get_profile_files("game")
        self.assertIn("templates/GAME_UNITY_ENGINEERING_PROTOCOL.md", game_files)


if __name__ == "__main__":
    unittest.main()
