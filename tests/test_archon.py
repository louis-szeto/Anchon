#!/usr/bin/env python3
"""End-to-end automated test suite verifying Archon's CLI, hooks, guardrails,
codebase cartography, /no-comments ratchet, pre-compact handoff, and 0-100 scorecard.

Run via:
    ./archon test
    python3 -m unittest discover -s tests -v
"""

import json
import os
import pathlib
import re
import py_compile
import subprocess
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCHON_BIN = str(REPO_ROOT / "archon")
HOOKS_DIR = REPO_ROOT / "hooks" / "scripts"
SCRIPTS_DIR = REPO_ROOT / "scripts"


def clean_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k != "BASH_ENV"}
    if extra:
        env.update(extra)
    return env


def run_cmd(
    args: list[str],
    cwd: pathlib.Path,
    stdin_text: str | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    return subprocess.run(
        args,
        cwd=cwd,
        env=clean_env(extra_env),
        input=stdin_text,
        text=True,
        capture_output=True,
    )


def init_git_repo(path: pathlib.Path) -> None:
    run_cmd(["git", "init", "-q"], cwd=path)
    run_cmd(["git", "config", "user.email", "boss@example.com"], cwd=path)
    run_cmd(["git", "config", "user.name", "Boss"], cwd=path)


class TestRepoIntegrity(unittest.TestCase):
    def test_all_json_files_valid(self):
        json_files = list(REPO_ROOT.rglob("*.json"))
        self.assertGreaterEqual(len(json_files), 4)
        for jf in json_files:
            with self.subTest(file=str(jf.relative_to(REPO_ROOT))):
                data = json.loads(jf.read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)

        plugin = json.loads((REPO_ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "archon")
        self.assertEqual(plugin["version"], "1.8.0")

    def test_all_shell_scripts_syntax_and_executable(self):
        scripts = list((REPO_ROOT / "hooks/scripts").glob("*.sh")) + [
            REPO_ROOT / "archon",
            REPO_ROOT / "install.sh",
        ]
        for sp in scripts:
            with self.subTest(script=str(sp.relative_to(REPO_ROOT))):
                self.assertTrue(os.access(sp, os.X_OK), f"{sp} is not executable")
                res = run_cmd(["bash", "-n", str(sp)], cwd=REPO_ROOT)
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_all_python_scripts_compile(self):
        for pp in SCRIPTS_DIR.glob("*.py"):
            with self.subTest(script=pp.name):
                py_compile.compile(str(pp), doraise=True)


    def test_no_dangling_skill_references(self):
        pat = re.compile(r"(?<!\.claude/)(?<!\.codex/)(?<!\.agents/)(skills/[a-z0-9-]+/SKILL\.md|playbooks/[a-z0-9-]+/SKILL\.md)")
        missing = []
        for subdir in ("skills", "playbooks", "commands", "hooks", "templates"):
            for p in sorted((REPO_ROOT / subdir).rglob("*")):
                if not p.is_file() or p.suffix not in (".md", ".sh", ".py"):
                    continue
                for m in pat.findall(p.read_text(encoding="utf-8", errors="ignore")):
                    if not (REPO_ROOT / m).exists():
                        missing.append((str(p.relative_to(REPO_ROOT)), m))
        self.assertEqual(missing, [], f"Dangling skill/playbook references: {missing}")

    def test_all_skills_and_commands_have_valid_frontmatter(self):
        skills = sorted(REPO_ROOT.glob("skills/*/SKILL.md"))
        self.assertEqual(len(skills), 6)
        for sp in skills:
            txt = sp.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("---\n"), f"Missing frontmatter in {sp}")
            self.assertIn("name:", txt)
            self.assertIn("description:", txt)

        commands = sorted(REPO_ROOT.glob("commands/*.md"))
        self.assertGreaterEqual(len(commands), 7)
        for cp in commands:
            txt = cp.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("---\n"), f"Missing frontmatter in {cp}")
            self.assertIn("description:", txt)


class TestToggleLifecycle(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_on_seeds_all_artifacts_and_cross_harness_links(self):
        st_before = run_cmd([ARCHON_BIN, "status"], cwd=self.proj)
        self.assertEqual(st_before.returncode, 0)
        self.assertIn("OFF", st_before.stdout)

        res = run_cmd([ARCHON_BIN, "on", "--mode", "brownfield"], cwd=self.proj)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("ENABLED", res.stdout)

        expected_files = [
            "AGENTS.md",
            "CLAUDE.md",
            "GLOSSARY.md",
            "DONE.md",
            "REVIEW.md",
            "VERIFY.md",
            "docs/PRODUCT.md",
            "docs/DESIGN.md",
            "docs/SECURITY.md",
            "docs/memory/MEMORY.md",
            ".archon/config.json",
            ".archon/SCORE_RUBRIC.json",
            ".archon/tools/REGISTRY.md",
            ".archon/verifiers/README.md",
            ".archon/dead-ends.md",
            ".github/workflows/cyber-first-ci.yml",
            ".claude/settings.local.json",
        ]
        for rel in expected_files:
            self.assertTrue((self.proj / rel).exists(), f"Missing {rel}")

        self.assertTrue((self.proj / "CLAUDE.md").is_symlink())

        settings = json.loads((self.proj / ".claude/settings.local.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "40")
        for hook_name in ("SessionStart", "PreToolUse", "PostToolUse", "PreCompact"):
            self.assertIn(hook_name, settings["hooks"])

        for harness_dir in (".claude/skills", ".codex/skills", ".agents/skills"):
            linked = sorted((self.proj / harness_dir).iterdir())
            self.assertEqual(len(linked), 6, f"Expected 6 lean core skills in {harness_dir}")

        linked_cmds = sorted((self.proj / ".claude/commands").glob("*.md"))
        self.assertGreaterEqual(len(linked_cmds), 7)

    def test_on_does_not_overwrite_existing_user_docs(self):
        (self.proj / "docs").mkdir(parents=True, exist_ok=True)
        (self.proj / "docs/PRODUCT.md").write_text("# Custom Boss Product Principles\n", encoding="utf-8")
        (self.proj / "AGENTS.md").write_text("# Custom Constitution\n", encoding="utf-8")

        res = run_cmd([ARCHON_BIN, "on", "--mode", "greenfield"], cwd=self.proj)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual((self.proj / "docs/PRODUCT.md").read_text(encoding="utf-8"), "# Custom Boss Product Principles\n")
        self.assertEqual((self.proj / "AGENTS.md").read_text(encoding="utf-8"), "# Custom Constitution\n")

        cfg = json.loads((self.proj / ".archon/config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["mode"], "greenfield")
        self.assertTrue(cfg["enabled"])

    def test_off_turns_all_hooks_into_silent_noops(self):
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)
        off = run_cmd([ARCHON_BIN, "off"], cwd=self.proj)
        self.assertEqual(off.returncode, 0)
        self.assertIn("DISABLED", off.stdout)

        s = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertEqual(s.returncode, 0)
        self.assertEqual(s.stdout.strip(), "")

        danger = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push --force"}})
        p = run_cmd([str(HOOKS_DIR / "pre-tool-use.sh")], cwd=self.proj, stdin_text=danger)
        self.assertEqual(p.returncode, 0)

        c = run_cmd([str(HOOKS_DIR / "pre-compact-handoff.sh")], cwd=self.proj)
        self.assertEqual(c.returncode, 0)
        self.assertFalse((self.proj / ".archon/handoff-latest.md").exists())


class TestKillSwitch(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_stop_blocks_all_writes_until_resume(self):
        st = run_cmd([ARCHON_BIN, "stop"], cwd=self.proj)
        self.assertEqual(st.returncode, 0)
        self.assertTrue((self.proj / ".archon/STOP_ALL_WRITES").exists())

        ss = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertIn("KILL SWITCH ACTIVE", ss.stdout)

        benign = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "src/hello.ts", "content": "export const x = 1;"}})
        blocked = run_cmd([str(HOOKS_DIR / "pre-tool-use.sh")], cwd=self.proj, stdin_text=benign)
        self.assertEqual(blocked.returncode, 2)
        self.assertIn("kill switch", blocked.stderr.lower())

        rs = run_cmd([ARCHON_BIN, "resume"], cwd=self.proj)
        self.assertEqual(rs.returncode, 0)
        self.assertFalse((self.proj / ".archon/STOP_ALL_WRITES").exists())

        allowed = run_cmd([str(HOOKS_DIR / "pre-tool-use.sh")], cwd=self.proj, stdin_text=benign)
        self.assertEqual(allowed.returncode, 0)


class TestPreToolUseGuardrails(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)
        self.hook = str(HOOKS_DIR / "pre-tool-use.sh")

    def tearDown(self):
        self.td.cleanup()

    def test_blocks_destructive_bash_allows_safe_bash(self):
        for cmd in (
            "git push origin main --force",
            "git reset --hard HEAD~1",
            "git clean -fdx",
            "git branch -D main",
            "rm -rf /",
        ):
            with self.subTest(cmd=cmd):
                payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
                res = run_cmd([self.hook], cwd=self.proj, stdin_text=payload)
                self.assertEqual(res.returncode, 2, f"Should have blocked: {cmd}")

        for safe in ("git status", "python3 -m unittest", "npm test"):
            with self.subTest(safe=safe):
                payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": safe}})
                res = run_cmd([self.hook], cwd=self.proj, stdin_text=payload)
                self.assertEqual(res.returncode, 0, f"Should have allowed: {safe}")

    def test_verifier_and_governance_immutability_and_boss_override(self):
        protected_paths = [
            ".archon/verifiers/perf.py",
            ".archon/SCORE_RUBRIC.json",
            ".archon/config.json",
            "scripts/score_repo.py",
            "evals/heldout/case1.json",
            "benchmarks/latency.py",
            ".github/workflows/cyber-first-ci.yml",
            "AGENTS.md",
            "infra/iam/admin.tf",
        ]
        for path in protected_paths:
            with self.subTest(path=path):
                payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": path}})
                res = run_cmd([self.hook], cwd=self.proj, stdin_text=payload)
                self.assertEqual(res.returncode, 2, f"Should have blocked edit to {path}")

                approved = run_cmd(
                    [self.hook],
                    cwd=self.proj,
                    stdin_text=payload,
                    extra_env={"ARCHON_BOSS_APPROVED": "1"},
                )
                self.assertEqual(approved.returncode, 0, f"Boss override failed for {path}")

    def test_memory_secret_guard(self):
        secrets = [
            "aws_key = AKIAIOSFODNN7EXAMPLE",
            "openai = sk-abcdefghijklmnopqrstuvwxyz1234",
            "token = ghp_abcdefghijklmnopqrstuvwxyz1234",
            "-----BEGIN RSA PRIVATE KEY-----\nMIIE...",
            "password = supersecretvalue123",
        ]
        for secret in secrets:
            with self.subTest(secret=secret[:20]):
                payload = json.dumps({
                    "tool_name": "Write",
                    "tool_input": {"file_path": "docs/memory/creds.md", "content": secret},
                })
                res = run_cmd([self.hook], cwd=self.proj, stdin_text=payload)
                self.assertEqual(res.returncode, 2, "Should have blocked secret write in docs/memory/")

        clean_fact = json.dumps({
            "tool_name": "Write",
            "tool_input": {
                "file_path": "docs/memory/auth-invariant.md",
                "content": "# Auth Invariant\nAll tenant queries require org_id RLS predicate.\n",
            },
        })
        ok = run_cmd([self.hook], cwd=self.proj, stdin_text=clean_fact)
        self.assertEqual(ok.returncode, 0)


class TestNoCommentsEnforcement(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on", "--mode", "brownfield"], cwd=self.proj)
        self.checker = str(SCRIPTS_DIR / "no_comments_check.py")

    def tearDown(self):
        self.td.cleanup()

    def test_all_mode_flags_comments_and_respects_allowlist(self):
        (self.proj / "src").mkdir()
        (self.proj / "src/clean.py").write_text(
            "#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\ndef add(a, b):\n    return a + b\n",
            encoding="utf-8",
        )
        ok = run_cmd(["python3", self.checker, "--all"], cwd=self.proj)
        self.assertEqual(ok.returncode, 0, ok.stderr)

        (self.proj / "src/bad.ts").write_text("// redundant comment\nexport const x = 1;\n", encoding="utf-8")
        fail = run_cmd(["python3", self.checker, "--all"], cwd=self.proj)
        self.assertEqual(fail.returncode, 1)
        self.assertIn("src/bad.ts:1", fail.stderr)

    def test_diff_mode_brownfield_ratchet(self):
        (self.proj / "src").mkdir()
        legacy = self.proj / "src/legacy.ts"
        legacy.write_text("// pre-existing legacy comment\nexport const a = 1;\n", encoding="utf-8")
        run_cmd(["git", "add", "src/legacy.ts"], cwd=self.proj)
        run_cmd(["git", "commit", "-q", "-m", "legacy"], cwd=self.proj)

        # Clean edit preserves legacy comment without failing --diff
        legacy.write_text("// pre-existing legacy comment\nexport const a = 2;\n", encoding="utf-8")
        ok = run_cmd(["python3", self.checker, "--diff"], cwd=self.proj)
        self.assertEqual(ok.returncode, 0, ok.stderr)

        # Adding a new comment trips --diff
        legacy.write_text("// pre-existing legacy comment\n// newly added comment\nexport const a = 2;\n", encoding="utf-8")
        fail = run_cmd(["python3", self.checker, "--diff"], cwd=self.proj)
        self.assertEqual(fail.returncode, 1)
        self.assertIn("newly added comment", fail.stderr)


class TestPreCompactHandoff(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        (self.proj / "README.md").write_text("# Demo\n", encoding="utf-8")
        run_cmd(["git", "add", "README.md"], cwd=self.proj)
        run_cmd(["git", "commit", "-q", "-m", "initial"], cwd=self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_writes_lossless_handoff_snapshot(self):
        res = run_cmd([str(HOOKS_DIR / "pre-compact-handoff.sh")], cwd=self.proj)
        self.assertEqual(res.returncode, 0)
        handoff = self.proj / ".archon/handoff-latest.md"
        self.assertTrue(handoff.exists())
        text = handoff.read_text(encoding="utf-8")
        self.assertIn("40% context threshold", text)
        self.assertIn("initial", text)
        self.assertIn(".archon/dead-ends.md", text)


class TestCodebaseCartography(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_detects_memory_systems_and_skips_tests(self):
        (self.proj / ".code-graph").mkdir()
        (self.proj / ".obsidian").mkdir()
        (self.proj / "services/billing").mkdir(parents=True)
        (self.proj / "services/billing/stripe.ts").write_text("export function charge() { return true; }\n", encoding="utf-8")
        (self.proj / "services/billing/stripe.test.ts").write_text("test('charge', () => {});\n", encoding="utf-8")
        (self.proj / "services/billing/__tests__").mkdir()
        (self.proj / "services/billing/__tests__/spec.ts").write_text("expect(1).toBe(1);\n", encoding="utf-8")

        detect = run_cmd([ARCHON_BIN, "map", "--detect-only"], cwd=self.proj)
        self.assertEqual(detect.returncode, 0, detect.stderr)
        ddata = json.loads(detect.stdout)
        self.assertIn("code-graph", ddata["detected"])
        self.assertIn("obsidian", ddata["detected"])
        self.assertFalse((self.proj / "docs/context/SYSTEM_MAP.md").exists())

        mapped = run_cmd([ARCHON_BIN, "map"], cwd=self.proj)
        self.assertEqual(mapped.returncode, 0, mapped.stderr)
        mdata = json.loads(mapped.stdout)
        self.assertEqual(mdata["summary"]["non_test_code_files_scanned"], 1)
        self.assertGreaterEqual(mdata["summary"]["test_files_skipped"], 1)
        dep_raw = (self.proj / "docs/context/DEPENDENCY_GRAPH.json").read_text(encoding="utf-8")
        self.assertIn("stripe.ts", dep_raw)
        self.assertNotIn("stripe.test.ts", dep_raw)
        self.assertNotIn("spec.ts", dep_raw)
        self.assertTrue((self.proj / "docs/context/SYSTEM_MAP.md").exists())
        self.assertTrue((self.proj / "docs/context/DEPENDENCY_GRAPH.json").exists())


class TestDeterministicScorecard(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on", "--mode", "brownfield"], cwd=self.proj)
        (self.proj / "src").mkdir()
        (self.proj / "src/app.ts").write_text("export const ok = true;\n", encoding="utf-8")
        run_cmd([ARCHON_BIN, "map"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_score_progression_and_prod_swarm_gate(self):
        r1 = run_cmd([ARCHON_BIN, "score"], cwd=self.proj)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        s1 = json.loads(r1.stdout)
        self.assertEqual(s1["max_score"], 100)
        self.assertEqual(s1["total_score"], 80)
        self.assertFalse(s1["prod_swarm_unlocked"])

        # Add verified API service standard + ADR -> reaches 100 and unlocks prod swarm
        (self.proj / "docs/standards/services/aws.md").write_text("# AWS SDK v3 Verified Standard\n", encoding="utf-8")
        (self.proj / "docs/adrs/0001-stack.md").write_text("# ADR 0001\n", encoding="utf-8")
        r2 = run_cmd([ARCHON_BIN, "score"], cwd=self.proj)
        s2 = json.loads(r2.stdout)
        self.assertEqual(s2["total_score"], 100)
        self.assertTrue(s2["prod_swarm_unlocked"])

        # Optional Lean 4 kernel with `sorry` drops score by 10
        (self.proj / "kernel-lean").mkdir()
        (self.proj / "kernel-lean/Main.lean").write_text("theorem t : True := by sorry\n", encoding="utf-8")
        r3 = run_cmd([ARCHON_BIN, "score"], cwd=self.proj)
        s3 = json.loads(r3.stdout)
        self.assertEqual(s3["total_score"], 90)

        (self.proj / "kernel-lean/Main.lean").write_text("theorem t : True := by trivial\n", encoding="utf-8")
        r4 = run_cmd([ARCHON_BIN, "score"], cwd=self.proj)
        s4 = json.loads(r4.stdout)
        self.assertEqual(s4["total_score"], 100)




class TestDoctorAndDryRun(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_dry_run_makes_no_writes_and_hosts_filter_works(self):
        dr = run_cmd([ARCHON_BIN, "on", "--dry-run", "--hosts", "claude"], cwd=self.proj)
        self.assertEqual(dr.returncode, 0, dr.stderr)
        self.assertIn("dry-run", dr.stdout)
        self.assertFalse((self.proj / ".archon/config.json").exists())

        on = run_cmd([ARCHON_BIN, "on", "--hosts", "claude"], cwd=self.proj)
        self.assertEqual(on.returncode, 0, on.stderr)
        self.assertTrue((self.proj / ".claude/skills").exists())
        self.assertFalse((self.proj / ".codex/skills").exists())
        self.assertFalse((self.proj / ".agents/skills").exists())

        doc = run_cmd([ARCHON_BIN, "doctor"], cwd=self.proj)
        self.assertEqual(doc.returncode, 0, doc.stderr)
        ddata = json.loads(doc.stdout)
        self.assertTrue(ddata["enabled"])
        self.assertEqual(ddata["claude_autocompact_pct"], "40")


class TestBossCryptographicAuth(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_ed25519_signed_approval_and_pretooluse_enforcement(self):
        key_dir = self.proj / "tmp_keys"
        key_dir.mkdir()
        priv = key_dir / "boss_ed25519"
        pub = key_dir / "boss_ed25519.pub"
        kg = run_cmd(["ssh-keygen", "-t", "ed25519", "-N", "", "-f", str(priv), "-q"], cwd=self.proj)
        self.assertEqual(kg.returncode, 0, kg.stderr)

        en = run_cmd([ARCHON_BIN, "enroll-key", str(pub)], cwd=self.proj)
        self.assertEqual(en.returncode, 0, en.stderr)

        hook = str(HOOKS_DIR / "pre-tool-use.sh")
        target = ".archon/verifiers/perf.py"
        payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": target}})

        env_only = run_cmd([hook], cwd=self.proj, stdin_text=payload, extra_env={"ARCHON_BOSS_APPROVED": "1"})
        self.assertEqual(env_only.returncode, 2)

        unsigned = run_cmd([ARCHON_BIN, "approve", "protected-edit", target], cwd=self.proj)
        self.assertNotEqual(unsigned.returncode, 0)

        msg_file = key_dir / "payload.txt"
        msg_file.write_text(f"protected-edit:{target}:", encoding="utf-8")
        sg = run_cmd(["ssh-keygen", "-Y", "sign", "-f", str(priv), "-n", "archon-boss-approval", str(msg_file)], cwd=self.proj)
        self.assertEqual(sg.returncode, 0, sg.stderr)
        sig_file = key_dir / "payload.txt.sig"

        ap = run_cmd([ARCHON_BIN, "approve", "protected-edit", target, "--sig", str(sig_file)], cwd=self.proj)
        self.assertEqual(ap.returncode, 0, ap.stderr)

        allowed = run_cmd([hook], cwd=self.proj, stdin_text=payload)
        self.assertEqual(allowed.returncode, 0, allowed.stderr)


class TestSwarmLeases(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_disjoint_leases_overlap_refusal_and_cap(self):
        c1 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w1", "--paths", "services/billing"], cwd=self.proj)
        self.assertEqual(c1.returncode, 0, c1.stderr)

        overlap = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w2", "--paths", "services/billing/stripe.ts"], cwd=self.proj)
        self.assertNotEqual(overlap.returncode, 0)
        self.assertIn("overlap", overlap.stderr.lower())

        c2 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w2", "--paths", "services/auth"], cwd=self.proj)
        c3 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w3", "--paths", "services/notify"], cwd=self.proj)
        self.assertEqual(c2.returncode, 0)
        self.assertEqual(c3.returncode, 0)

        c4 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w4", "--paths", "services/search"], cwd=self.proj)
        self.assertNotEqual(c4.returncode, 0)
        self.assertIn("cap", c4.stderr.lower())

        rel = run_cmd([ARCHON_BIN, "lease", "release", "--worker", "w1"], cwd=self.proj)
        self.assertEqual(rel.returncode, 0)
        c4_ok = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "w4", "--paths", "services/search"], cwd=self.proj)
        self.assertEqual(c4_ok.returncode, 0, c4_ok.stderr)


class TestDecisionMatrix(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def test_weighted_scoring_veto_and_sensitivity(self):
        spec = {
            "weights": {"security": 40, "cost": 35, "speed": 25},
            "options": [
                {"name": "OptionA", "scores": {"security": 5, "cost": 3, "speed": 4}},
                {"name": "OptionB", "scores": {"security": 3, "cost": 5, "speed": 4}},
                {"name": "OptionBad", "hard_vetoes": ["No tenant RLS"], "scores": {"security": 5, "cost": 5, "speed": 5}},
            ],
        }
        sp = self.proj / "options.json"
        sp.write_text(json.dumps(spec), encoding="utf-8")
        res = run_cmd([ARCHON_BIN, "decide", str(sp)], cwd=self.proj)
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["recommended"], "OptionA")
        self.assertEqual(len(data["disqualified"]), 1)
        self.assertEqual(data["disqualified"][0]["name"], "OptionBad")
        self.assertTrue(any(f["new_winner"] == "OptionB" for f in data["sensitivity_flips"]))


class TestLeanHoleAudit(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def test_rejects_axiom_and_accepts_clean_tenant_kernel(self):
        (self.proj / "kernel-lean").mkdir()
        (self.proj / "kernel-lean/Tenant.lean").write_text(
            (REPO_ROOT / "templates/lean/Tenant.lean").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        ok = run_cmd([ARCHON_BIN, "lean-check"], cwd=self.proj)
        self.assertEqual(ok.returncode, 0, ok.stdout)

        (self.proj / "kernel-lean/Cheat.lean").write_text("axiom fake : False\n", encoding="utf-8")
        bad = run_cmd([ARCHON_BIN, "lean-check"], cwd=self.proj)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("axiom", bad.stdout)


class TestArchonIgnoreAndTraceInvalidation(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_archonignore_excludes_private_vault_and_tracks_changes(self):
        (self.proj / ".archonignore").write_text("private_vault/\n", encoding="utf-8")
        (self.proj / "private_vault").mkdir()
        (self.proj / "private_vault/notes.ts").write_text("export const secret = 1;\n", encoding="utf-8")
        (self.proj / "src").mkdir()
        (self.proj / "src/app.ts").write_text("export const v = 1;\n", encoding="utf-8")

        m1 = run_cmd([ARCHON_BIN, "map"], cwd=self.proj)
        self.assertEqual(m1.returncode, 0, m1.stderr)
        g1 = json.loads((self.proj / "docs/context/DEPENDENCY_GRAPH.json").read_text(encoding="utf-8"))
        self.assertIn("src/app.ts", g1["file_hashes"])
        self.assertNotIn("private_vault/notes.ts", g1["file_hashes"])

        (self.proj / "src/app.ts").write_text("export const v = 2;\n", encoding="utf-8")
        m2 = run_cmd([ARCHON_BIN, "map"], cwd=self.proj)
        self.assertEqual(m2.returncode, 0, m2.stderr)
        g2 = json.loads((self.proj / "docs/context/DEPENDENCY_GRAPH.json").read_text(encoding="utf-8"))
        self.assertIn("src/app.ts", g2["changed_since_last_map"])


class TestReadOnlyMcpServer(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_mcp_initialize_list_and_call_status(self):
        reqs = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "archon_status"}}),
        ]) + "\n"
        res = run_cmd([ARCHON_BIN, "mcp-serve"], cwd=self.proj, stdin_text=reqs)
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = [json.loads(l) for l in res.stdout.strip().splitlines()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "archon-readonly-mcp")
        self.assertEqual(len(lines[1]["result"]["tools"]), 4)
        status_payload = json.loads(lines[2]["result"]["content"][0]["text"])
        self.assertTrue(status_payload["configured"])
        self.assertTrue(status_payload["config"]["enabled"])



class TestTodoBoardAndManualTrigger(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_unconfigured_project_is_default_off(self):
        st = run_cmd([ARCHON_BIN, "status"], cwd=self.proj)
        self.assertEqual(st.returncode, 0)
        self.assertIn("OFF", st.stdout)
        ss = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertEqual(ss.returncode, 0)
        self.assertEqual(ss.stdout.strip(), "")

    def test_import_todo_board_and_manual_single_task_trigger(self):
        run_cmd([ARCHON_BIN, "on", "--task-trigger", "manual"], cwd=self.proj)

        md_board = self.proj / "backlog.md"
        md_board.write_text(
            "# Backlog\n- [ ] Add Stripe webhook idempotency\n- [x] Legacy done item\n- [ ] Add tenant RLS tests\n",
            encoding="utf-8",
        )
        imp = run_cmd([ARCHON_BIN, "todo", "import", str(md_board)], cwd=self.proj)
        self.assertEqual(imp.returncode, 0, imp.stderr)
        idata = json.loads(imp.stdout)
        self.assertEqual(idata["imported_count"], 3)
        self.assertTrue((self.proj / "TODO_BOARD.md").exists())

        # Re-importing same board deduplicates
        imp2 = run_cmd([ARCHON_BIN, "todo", "import", str(md_board)], cwd=self.proj)
        self.assertEqual(json.loads(imp2.stdout)["imported_count"], 0)

        # Before triggering any task, session-start tells agent to wait
        ss0 = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertIn("NO ACTIVE TASK TRIGGERED", ss0.stdout)

        # Manually trigger T-001
        r1 = run_cmd([ARCHON_BIN, "todo", "run", "T-001"], cwd=self.proj)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(json.loads(r1.stdout)["triggered"], "T-001")

        # Trying to trigger T-003 while T-001 is active is refused without --force
        r_conflict = run_cmd([ARCHON_BIN, "todo", "run", "T-003"], cwd=self.proj)
        self.assertNotEqual(r_conflict.returncode, 0)

        # SessionStart now locks agent onto ONLY T-001
        ss1 = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertIn("ACTIVE TASK: T-001", ss1.stdout)
        self.assertIn("STOP", ss1.stdout)

        # Completing T-001 clears active_task so agent does NOT auto-start T-003
        dn = run_cmd([ARCHON_BIN, "todo", "done", "T-001"], cwd=self.proj)
        self.assertEqual(dn.returncode, 0, dn.stderr)
        ss2 = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.proj)
        self.assertIn("NO ACTIVE TASK TRIGGERED", ss2.stdout)



class TestOrcaWorktreeSharedState(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.base = pathlib.Path(self.td.name)
        self.main_repo = self.base / "main"
        self.main_repo.mkdir()
        init_git_repo(self.main_repo)
        (self.main_repo / "README.md").write_text("# SaaS\n", encoding="utf-8")
        run_cmd(["git", "add", "README.md"], cwd=self.main_repo)
        run_cmd(["git", "commit", "-q", "-m", "init"], cwd=self.main_repo)
        run_cmd([ARCHON_BIN, "on", "--task-trigger", "manual"], cwd=self.main_repo)

        self.wt1 = self.base / "wt-worker-1"
        self.wt2 = self.base / "wt-worker-2"
        run_cmd(["git", "worktree", "add", "-q", "-b", "feat/w1", str(self.wt1)], cwd=self.main_repo)
        run_cmd(["git", "worktree", "add", "-q", "-b", "feat/w2", str(self.wt2)], cwd=self.main_repo)

    def tearDown(self):
        run_cmd(["git", "worktree", "remove", "--force", str(self.wt1)], cwd=self.main_repo)
        run_cmd(["git", "worktree", "remove", "--force", str(self.wt2)], cwd=self.main_repo)
        self.td.cleanup()

    def test_worktrees_share_leases_kill_switch_and_todo_lock(self):
        # Sync wt1 host adapters
        sync = run_cmd([ARCHON_BIN, "worktree-sync"], cwd=self.wt1)
        self.assertEqual(sync.returncode, 0, sync.stderr)
        self.assertTrue((self.wt1 / ".claude/settings.local.json").exists())
        self.assertTrue((self.wt1 / ".claude/skills/swarm-orchestrator").exists())

        # wt1 claims services/billing -> wt2 MUST be refused on overlapping path
        c1 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "orca-w1", "--paths", "services/billing"], cwd=self.wt1)
        self.assertEqual(c1.returncode, 0, c1.stderr)
        c2 = run_cmd([ARCHON_BIN, "lease", "claim", "--worker", "orca-w2", "--paths", "services/billing/stripe.ts"], cwd=self.wt2)
        self.assertNotEqual(c2.returncode, 0)
        self.assertIn("overlap", c2.stderr.lower())

        # Main repo triggers T-001 -> wt1 SessionStart sees ACTIVE TASK: T-001
        run_cmd([ARCHON_BIN, "todo", "add", "Migrate billing webhooks"], cwd=self.main_repo)
        run_cmd([ARCHON_BIN, "todo", "run", "T-001"], cwd=self.main_repo)
        ss = run_cmd([str(HOOKS_DIR / "session-start.sh")], cwd=self.wt1)
        self.assertIn("ACTIVE TASK: T-001", ss.stdout)

        # Main repo engages kill switch -> wt1 PreToolUse blocks benign write immediately
        run_cmd([ARCHON_BIN, "stop"], cwd=self.main_repo)
        benign = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "src/a.ts", "content": "export const a=1;"}})
        blk = run_cmd([str(HOOKS_DIR / "pre-tool-use.sh")], cwd=self.wt1, stdin_text=benign)
        self.assertEqual(blk.returncode, 2)
        run_cmd([ARCHON_BIN, "resume"], cwd=self.main_repo)
        ok = run_cmd([str(HOOKS_DIR / "pre-tool-use.sh")], cwd=self.wt1, stdin_text=benign)
        self.assertEqual(ok.returncode, 0)


class TestModelRouting(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_cross_model_routing_and_independence_check(self):
        chk = run_cmd([ARCHON_BIN, "route", "check"], cwd=self.proj)
        self.assertEqual(chk.returncode, 0, chk.stdout)

        rev = run_cmd([ARCHON_BIN, "route", "for", "adversarial_reviewer"], cwd=self.proj)
        self.assertEqual(rev.returncode, 0, rev.stderr)
        self.assertEqual(json.loads(rev.stdout)["effort"], "xhigh")

        # Mutate adversarial_reviewer to same model family as worker_build -> check MUST fail
        rf = self.proj / ".archon/MODEL_ROUTING.json"
        data = json.loads(rf.read_text(encoding="utf-8"))
        data["roles"]["adversarial_reviewer"]["model_family"] = data["roles"]["worker_build"]["model_family"]
        rf.write_text(json.dumps(data, indent=2), encoding="utf-8")
        bad = run_cmd([ARCHON_BIN, "route", "check"], cwd=self.proj)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("must use a different model family", bad.stdout)



class TestPromptAuditAndPyramidV2(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(dir=REPO_ROOT.parent)
        self.proj = pathlib.Path(self.td.name)
        init_git_repo(self.proj)
        run_cmd([ARCHON_BIN, "on"], cwd=self.proj)

    def tearDown(self):
        self.td.cleanup()

    def test_archon_repo_passes_own_prompt_audit(self):
        res = run_cmd([ARCHON_BIN, "prompt-audit", "--root", str(REPO_ROOT)], cwd=REPO_ROOT)
        self.assertEqual(res.returncode, 0, res.stdout)
        data = json.loads(res.stdout)
        self.assertEqual(data["skill_count"], 6)
        self.assertTrue(data["pass"])

    def test_prompt_audit_flags_platitudes_and_seeds_goals_and_feature_map(self):
        self.assertTrue((self.proj / "docs/GOALS.md").exists())
        self.assertTrue((self.proj / "docs/verification/FEATURE_MAP.md").exists())
        self.assertTrue((self.proj / ".claude/commands/in-your-own-words.md").exists())
        self.assertTrue((self.proj / ".claude/commands/no-prose.md").exists())
        self.assertTrue((self.proj / ".claude/commands/create-verification-skill.md").exists())
        self.assertTrue((self.proj / ".claude/commands/maintain-verification-skill.md").exists())
        self.assertTrue((self.proj / ".claude/commands/archon-cleanup.md").exists())

        task_cmd = (self.proj / ".claude/commands/archon-task.md").read_text(encoding="utf-8")
        self.assertIn("/in-your-own-words", task_cmd)
        self.assertIn("--quick", task_cmd)

        (self.proj / "AGENTS.md").write_text("# Rules\nAlways write clean code and follow best practices.\n", encoding="utf-8")
        bad = run_cmd([ARCHON_BIN, "prompt-audit"], cwd=self.proj)
        self.assertEqual(bad.returncode, 1)
        bdata = json.loads(bad.stdout)
        self.assertGreaterEqual(bdata["platitude_hits"], 2)




class TestUpdateSourcesAndUpgradeClean(unittest.TestCase):
    def test_update_sources_registry_valid(self):
        reg_path = REPO_ROOT / "templates/UPDATE_SOURCES.json"
        self.assertTrue(reg_path.exists())
        data = json.loads(reg_path.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 1)
        repo_names = [r["name"] for r in data.get("repos", [])]
        for expected in ("mattpocock/skills", "cursor/plugins/tree/main/pstack", "obra/superpowers"):
            self.assertIn(expected, repo_names)
        self.assertTrue(data.get("discover_new_sources", {}).get("required"))
        self.assertGreaterEqual(len(data["discover_new_sources"].get("queries", [])), 3)

    def test_install_sh_cleans_stale_skills_on_upgrade(self):
        with tempfile.TemporaryDirectory(dir=REPO_ROOT.parent) as td:
            fake_home = pathlib.Path(td)
            archon_home = fake_home / ".archon"
            stale_skill = archon_home / "skills/old-removed-skill"
            stale_skill.mkdir(parents=True)
            (stale_skill / "SKILL.md").write_text("---\nname: old\n---\n", encoding="utf-8")
            stale_cmd = archon_home / "commands/old-cmd.md"
            stale_cmd.parent.mkdir(parents=True)
            stale_cmd.write_text("# old\n", encoding="utf-8")

            env = os.environ.copy()
            env["HOME"] = str(fake_home)
            env["ARCHON_HOME"] = str(archon_home)
            res = subprocess.run(["bash", str(REPO_ROOT / "install.sh")], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse(stale_skill.exists())
            self.assertFalse(stale_cmd.exists())
            skill_dirs = [p for p in (archon_home / "skills").iterdir() if p.is_dir()]
            self.assertEqual(len(skill_dirs), 6)


if __name__ == "__main__":
    unittest.main()
