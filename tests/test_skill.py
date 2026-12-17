"""Offline checks for the instructions and the installable plugin."""

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NAME = "intent-interview"
SKILL = (ROOT / "skills" / NAME / "SKILL.md").read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_plugin_points_to_the_installed_skill(self):
        def manifest(file):
            return json.loads((ROOT / ".claude-plugin" / file).read_text(encoding="utf-8"))

        plugin = manifest("plugin.json")
        market = manifest("marketplace.json")
        entry, = market["plugins"]
        self.assertEqual((plugin["name"], market["name"], entry["name"]), (NAME,) * 3)
        self.assertEqual((ROOT / entry["source"]).resolve(), ROOT)
        self.assertEqual(plugin["repository"], f"https://github.com/robfold/{NAME}")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        header = SKILL.split("---\n", 2)[1]
        self.assertIn(f"name: {NAME}\n", header)
        self.assertRegex(header, r"(?m)^description: \S")

    def test_install_commands_and_local_links(self):
        for file in ("README.md", "README.ko.md"):
            text = (ROOT / file).read_text(encoding="utf-8")
            self.assertIn(f"/plugin install {NAME}@{NAME}", text)
            self.assertIn(f"npx skills add robfold/{NAME}", text)
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if "://" not in link and not link.startswith("#"):
                    with self.subTest(file=file, link=link):
                        self.assertTrue((ROOT / link.split("#")[0]).exists())


class InterviewRules(unittest.TestCase):
    def test_four_choices_cover_all_five_axes(self):
        axes = re.findall(r"^- \*\*([^*]+)\*\* —", SKILL, re.M)
        self.assertEqual(axes, ["Outcome", "Reason", "Success", "Limits", "Out of scope"])
        check = SKILL.split("### 6.")[1].split("### 7.")[0]
        menu = re.findall(r"^(\d+)\. (.+)$", check, re.M)
        self.assertEqual(menu, [
            ("1", "Confirm"),
            ("2", "Change the outcome or reason"),
            ("3", "Change the success criterion"),
            ("4", "Change a limit or exclusion"),
        ])
        self.assertIn("one two-choice question", check)
        self.assertIn("wait for fresh confirmation", check)
        self.assertNotIn("one option for each axis", SKILL)

    def test_questions_work_in_a_tool_or_in_chat(self):
        ask = SKILL.split("### 3.")[1].split("### 4.")[0]
        for rule in ("one question per round", "2–4", "single selection",
                     "AskUserQuestion", "number the options in chat", "no recommendation"):
            with self.subTest(rule=rule):
                self.assertIn(rule, ask)

    def test_confirmation_is_limited_to_the_interview(self):
        self.assertIn("Do not ask another question or save an unconfirmed result", SKILL)
        handoff = SKILL.split("### 7.")[1].split("## Credits")[0]
        for rule in ("After confirmation", "**Confirmed**", "**Judgments**", "**Open items**",
                     "return the record in chat", "require separate authorization"):
            with self.subTest(rule=rule):
                self.assertIn(rule, handoff)
