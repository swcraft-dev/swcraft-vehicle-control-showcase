"""The requirements exchange's data: the team's sources, its two deliveries, the import's answers, the links' sources.

``demos/requirements-exchange/`` holds a synthetic requirements team's Sphinx-Needs
project (``team/``) whose two sources ``scripts/generate_requirements_deliveries.py``
writes from one table, and the two ``needs.json`` deliveries ``sphinx-build -b needs``
wrote from them with the team's pinned Sphinx-Needs, committed byte for byte. **No test
runs Sphinx**: these tests hold the committed deliveries to the generator's table, the
team's ``conf.py`` to SWCraft's published declarations, the answer key to delivery 1.0
and the model's elements, and the AI's saved proposals and the person's decisions on them to the key.

The toolchain test imports both deliveries with the installed SWCraft on a temporary copy
of the project, with the answers of ``import-answers.yaml``, and holds the reports' lines and
the answers the import stores in ``swcraft.yaml``. Without the pinned SWCraft on PATH it skips;
``SHOWCASE_REQUIRE_SWCRAFT=1`` makes that a failure (``swcraft_on_path``).
"""

from __future__ import annotations

import contextlib
import functools
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import swcraft_on_path as gate
from test_model_coverage import toolchain

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXCHANGE = PROJECT_ROOT / "demos" / "requirements-exchange"
TEAM = EXCHANGE / "team"
GENERATOR = PROJECT_ROOT / "scripts" / "generate_requirements_deliveries.py"
REQUIREMENTS = PROJECT_ROOT / "model" / "requirements"

REGION_START = "# --- SWCraft's architecture: the need types, fields and link types its needs.json uses ---"
REGION_END = "# --- end of SWCraft's declarations ---"
TARGET_URL = "vscode://swcraft-local.swcraft-vscode/model?path={{need.swcraft_path | urlencode}}"
CONDITIONAL = 'if not (Path(__file__).parent / "swcraft" / "needs.json").is_file(): needs_external_needs = []'

FEATURE_IDS = (
    "REQ_SHOWCASE_BASELINE_001", "REQ_SHOWCASE_BASELINE_002", "REQ_SHOWCASE_FEATURE_001", "REQ_BTP_SAFETY_GOAL",
    "REQ_BTP_DECOMP_MAIN", "REQ_BTP_DECOMP_MONITOR", "REQ_BTP_DIAGNOSTICS",
)
TEST_IDS = ("TC-BRK-001", "TC-THP-001")
SWR_RE = re.compile(r"^SWR-(BRK|THP|DIA|DRV|GEN)-\d{3}$")
#: The acronyms the software requirements' synthetic texts use; any other all-capital
#: word would be a name from outside this showcase's world.
ACRONYMS = {"ASIL", "RAM"}
#: How many requirements the answer key gives no element.
KEY_NO_ELEMENT = 2
#: The requirements the person decides.
DECIDED = {"SWR-BRK-009", "SWR-BRK-010", "SWR-DRV-005", "SWR-GEN-002"}
#: The requirements the AI put in the groups of two elements each.
IN_TWO_GROUPS = {"SWR-BRK-007", "SWR-DIA-008", "SWR-GEN-003", "SWR-GEN-004", "SWR-THP-010"}
#: The element kinds an AI may name; any other element is the person's choice.
PROPOSABLE_KINDS = {"swc", "port", "runnable"}
#: An element's kind -> the model folder of its file; a port or a runnable is in its component's.
MODEL_FOLDERS = {
    "swc": "swc", "port": "swc", "runnable": "swc", "interface": "interfaces", "composition": "compositions",
    "task": "tasks", "partition": "hardware", "core": "hardware", "processor": "hardware", "memory": "hardware",
}
#: The AI's saved run, its answers as they came and each ``token`` a plain number: file name -> SHA-256.
PROPOSALS_SHA256 = {
    "no-document.proposals.json": "6e96978b8a15c619901b7ba1fae68d66bda12e40c5d3e02bbef606d573101bfe",
    "srs-brake-control-5e255eb9.proposals.json": "6977720b6b6aa41d05c7cc414f438c5c9439033aa46d02cba18b614c204e5aa2",
    "srs-diagnostics-c6b59020.proposals.json": "5bf4f8b8a9fc1cc0247c035b7a819e2fe0123b4a1e7494712e7a0f84c6df542d",
    "srs-driver-information-0e0de5fa.proposals.json": "e986e208382df53549bf58045da04be9b74a4c73d21765be8598a1e53f2c4257",
    "srs-thermal-protection-c55cfeb4.proposals.json": "bf554b4c4ca56a0464435ec86dfb266f3501cd8bf4cef53157ff021f20dd5f48",
}

HEADER = "Requirements import: baseline {version} (from the file)"
SUMMARY_1_0 = "Summary: 46 added, 0 changed, 0 removed, 0 stubs created, 7 source updates"
SUMMARY_1_1 = "Summary: 0 added, 1 changed, 1 removed, 0 stubs created, 51 source updates"
NOT_IMPORTED = "Not imported: 2 needs of a type answered not imported (test)"
REMOVED_BY_STATUS = "Removed by status: none, since no status value is answered 'removes'."
ANSWERS_STORED = "Answers: stored in swcraft.yaml under requirements_import."
WITHDRAWN_LINE = "  SWR-BRK-011 (was v1; absent from this delivery)"
#: The team's fields the import offers for an answer: none that only SWCraft's declarations put on the needs.
ANSWERABLE_FIELDS = ["docname", "document", "parent", "rev", "safety", "status"]


GENERATOR_MODULE = gate.load_script("generate_requirements_deliveries")
PREPARED = gate.load_script("generate_requirements_prepared")


def delivery_file(version: str) -> Path:
    return EXCHANGE / "deliveries" / version / "needs.json"


def delivered(version: str) -> tuple[dict, dict[str, dict]]:
    """The delivery's whole document and its selected version's needs."""
    document = json.loads(delivery_file(version).read_text(encoding="utf-8"))
    return document, document["versions"][document["current_version"]]["needs"]


@functools.cache
def answer_key() -> dict[str, Any]:
    """The answer key's whole document, read once."""
    return json.loads((EXCHANGE / "answer-key.json").read_text(encoding="utf-8"))


def key_elements(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """The elements an entry of the answer key names: its targets, or the candidate of each reading."""
    return entry["targets"] + [reading["candidate"] for reading in entry.get("readings", [])]


def component(target: dict[str, Any] | None) -> str | None:
    """The component of a port or a runnable, any other element itself; ``None`` is no element."""
    return None if target is None else target["owner"] or target["name"]


def in_the_model(target: dict[str, Any]) -> bool:
    """Whether the model holds the element *target* addresses, an external stub included."""
    folder = PROJECT_ROOT / "model" / MODEL_FOLDERS[target["kind"]]
    texts = [path.read_text(encoding="utf-8") for path in folder.rglob(f"{component(target)}.yaml")]
    if target["owner"] is None:
        return len(texts) == 1
    return any(gate.yaml_uuids(text, target["name"], f"{target['kind']}s") for text in texts)


def table(version: str) -> dict[str, dict[str, str]]:
    return {need["id"]: need for need in GENERATOR_MODULE.delivery(version)}


def model_requirement(requirement_id: str) -> dict[str, str | list[str]]:
    """The top-level keys of one requirement file, read line by line (stdlib only).

    Enough for the requirement files: plain, single- or double-quoted scalars (quotes
    removed), and block lists (``derived_from``).
    """
    scalars: dict[str, str] = {}
    lists: dict[str, list[str]] = {}
    key = None
    for line in (REQUIREMENTS / f"{requirement_id}.yaml").read_text(encoding="utf-8").splitlines():
        if line.startswith("- ") and key is not None:
            lists.setdefault(key, []).append(line[2:].strip())
            continue
        key, _, raw = line.partition(":")
        raw = raw.strip()
        if raw.startswith("'") and raw.endswith("'"):
            raw = raw[1:-1].replace("''", "'")
        elif raw.startswith('"') and raw.endswith('"'):
            raw = raw[1:-1]
        if raw:
            scalars[key] = raw
    return {**scalars, **lists}


class TestGenerator(unittest.TestCase):
    def test_the_committed_sources_are_the_generators_output(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GENERATOR), "--check"], capture_output=True, text=True, check=False
        )
        self.assertEqual(0, result.returncode, result.stderr)

    def test_check_fails_on_a_difference(self) -> None:
        module = GENERATOR_MODULE
        quiet = contextlib.ExitStack()
        quiet.enter_context(contextlib.redirect_stdout(io.StringIO()))
        quiet.enter_context(contextlib.redirect_stderr(io.StringIO()))
        with tempfile.TemporaryDirectory() as tmp, quiet, mock.patch.object(module, "TEAM_DIR", Path(tmp)):
            self.assertEqual(1, module.main(["--check"]))
            self.assertEqual(0, module.main([]))
            self.assertEqual(0, module.main(["--check"]))
            source = Path(tmp) / "delivery-1.0" / "index.rst"
            source.write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
            self.assertEqual(1, module.main(["--check"]))

    def test_the_table_counts(self) -> None:
        first = GENERATOR_MODULE.delivery("1.0")
        self.assertEqual(55, len(first))
        self.assertEqual(46, sum(1 for need in first if SWR_RE.match(need["id"])))
        self.assertEqual(list(TEST_IDS), [need["id"] for need in first if need["type"] == "test"])
        self.assertEqual(["REQ_BTP_SAFETY_GOAL"], [need["id"] for need in first if need["type"] == "sgoal"])


class TestDeliveries(unittest.TestCase):
    def test_each_delivery_holds_exactly_the_tables_needs(self) -> None:
        for version in GENERATOR_MODULE.VERSIONS:
            with self.subTest(version=version):
                document, needs = delivered(version)
                self.assertEqual(version, document["current_version"])
                self.assertEqual([version], list(document["versions"]))
                self.assertEqual("Vehicle control software requirements (synthetic)", document["project"])
                expected = table(version)
                self.assertEqual(set(expected), set(needs))
                self.assertEqual(len(expected), document["versions"][version]["needs_amount"])
                for need_id, row in expected.items():
                    need = needs[need_id]
                    self.assertEqual(
                        (row["type"], row["title"], row["content"], "approved", row.get("document"), row["rev"],
                         row.get("safety"), [row["parent"]] if "parent" in row else [], False),
                        (need["type"], need["title"], need["content"], need["status"], need["document"], need["rev"],
                         need["safety"], need["parent"], need["is_external"]),
                        need_id,
                    )

    def test_the_deliveries_carry_no_timestamp(self) -> None:
        for version in GENERATOR_MODULE.VERSIONS:
            with self.subTest(version=version):
                document, _ = delivered(version)
                self.assertNotIn("created", document)
                self.assertNotIn("created", document["versions"][version])

    def test_delivery_1_1_changes_one_requirement_and_withdraws_one(self) -> None:
        _, first = delivered("1.0")
        _, second = delivered("1.1")
        self.assertEqual({"SWR-BRK-011"}, set(first) - set(second))
        self.assertEqual(set(), set(second) - set(first))
        # Where a need stands moves: its source line with the withdrawn need above it, its
        # sections with the page title naming the delivery. Nothing else may.
        def placed(need: dict) -> dict:
            return {key: value for key, value in need.items() if key not in {"lineno", "sections"}}

        changed = {need_id for need_id in second if placed(first[need_id]) != placed(second[need_id])}
        self.assertEqual({"SWR-THP-003"}, changed)
        before, after = placed(first["SWR-THP-003"]), placed(second["SWR-THP-003"])
        self.assertEqual(("1", "2"), (before["rev"], after["rev"]))
        self.assertIn("600 degC", before["content"])
        self.assertIn("650 degC", after["content"])
        self.assertEqual({"content", "rev"}, {key for key in before if before[key] != after[key]})

    def test_the_seven_feature_needs_equal_the_models_requirements(self) -> None:
        _, needs = delivered("1.0")
        for requirement_id in FEATURE_IDS:
            with self.subTest(requirement=requirement_id):
                model = model_requirement(requirement_id)
                need = needs[requirement_id]
                self.assertEqual("external", model["source"])
                self.assertEqual(model["title"], need["title"])
                self.assertEqual(model["description"], need["content"])
                self.assertEqual(model.get("document"), need["document"])
                self.assertEqual(model["revision"], need["rev"])
                self.assertEqual(model.get("asil"), need["safety"])
                parents = [parent.partition("@")[0] for parent in model.get("derived_from", [])]
                self.assertEqual(parents, need["parent"])

    def test_no_id_holds_a_dot(self) -> None:
        """Sphinx-Needs 9.2.0 links no id holding ``.``, and ``generate needs`` refuses one."""
        for version in GENERATOR_MODULE.VERSIONS:
            _, needs = delivered(version)
            for need_id, need in needs.items():
                with self.subTest(version=version, need=need_id):
                    self.assertNotIn(".", need_id)
                    for parent in need["parent"]:
                        self.assertNotIn(".", parent)

    def test_the_software_requirements_stay_in_the_synthetic_world(self) -> None:
        for need_id, need in [*table("1.0").items(), *table("1.1").items()]:
            if not SWR_RE.match(need_id):
                continue
            with self.subTest(need=need_id):
                text = f"{need['title']} {need['content']}"
                self.assertNotRegex(text, r"https?://|@|www\.")
                self.assertLessEqual(set(re.findall(r"\b[A-Z]{2,}\b", text)), ACRONYMS)


class TestAnswerKey(unittest.TestCase):
    def setUp(self) -> None:
        self.document = answer_key()
        self.key = self.document["requirements"]

    def test_the_key_names_exactly_delivery_1_0s_software_requirements(self) -> None:
        _, needs = delivered("1.0")
        software = {need_id for need_id in needs if SWR_RE.match(need_id)}
        self.assertEqual(46, len(software))
        self.assertEqual(software, set(self.key))
        for need_id, entry in self.key.items():
            with self.subTest(need=need_id):
                self.assertNotIn(".", need_id)
                self.assertLessEqual({"document", "targets"}, set(entry))
                self.assertEqual(needs[need_id]["document"], entry["document"])

    def test_each_element_is_an_address_in_the_model(self) -> None:
        for need_id, entry in self.key.items():
            for target in key_elements(entry):
                with self.subTest(need=need_id, target=target):
                    self.assertEqual({"kind", "owner", "name"}, set(target))
                    self.assertTrue(in_the_model(target))
                    self.assertEqual(target["kind"] in {"port", "runnable"}, target["owner"] is not None)

    def test_each_outcome_names_what_it_says(self) -> None:
        """Targets for an element, two readings or more for a text that leaves it open, neither for no element."""
        for need_id, entry in self.key.items():
            with self.subTest(need=need_id):
                targets, readings = len(entry["targets"]), len(entry.get("readings", []))
                holds = {
                    "element": targets > 0 and readings == 0,
                    "several readings": targets == 0 and readings > 1,
                    "no element": targets == readings == 0,
                }
                self.assertTrue(holds[entry["outcome"]])
                self.assertTrue(entry["reason"])
        self.assertEqual(KEY_NO_ELEMENT, sum(not key_elements(entry) for entry in self.key.values()))

    def test_the_description_names_the_exchange(self) -> None:
        self.assertIn("delivery 1.0", self.document["description"])
        self.assertNotIn("trace link", self.document["description"])


class TestProposalsAndDecisions(unittest.TestCase):
    """The AI's saved run, as it came, and the person's decisions on it."""

    def setUp(self) -> None:
        self.files = {path.name: path for path in (EXCHANGE / "proposals").glob("*.proposals.json")}
        documents = [json.loads(path.read_text(encoding="utf-8")) for path in self.files.values()]
        self.proposals: dict[str, list[dict[str, Any]]] = {}
        for proposal in (proposal for document in documents for proposal in document["proposals"]):
            self.proposals.setdefault(proposal["requirement"], []).append(proposal)
        self.models = {part["model"] for document in documents for part in document["parts"]}
        self.decisions = json.loads((EXCHANGE / "decisions.json").read_text(encoding="utf-8"))["decisions"]

    def test_the_saved_run_stays_byte_for_byte(self) -> None:
        digests = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in self.files.items()}
        self.assertEqual(PROPOSALS_SHA256, digests)

    def test_each_software_requirement_is_proposed_once_or_once_per_group(self) -> None:
        software = {need_id for need_id in delivered("1.0")[1] if SWR_RE.match(need_id)}
        self.assertEqual(software, set(self.proposals))
        several = {need_id: found for need_id, found in self.proposals.items() if len(found) > 1}
        self.assertEqual(IN_TWO_GROUPS, set(several))
        for need_id, found in several.items():
            with self.subTest(need=need_id):
                elements = {json.dumps(proposal["group"]["target"], sort_keys=True) for proposal in found}
                self.assertEqual((2, 2), (len(found), len(elements)))

    def test_the_ai_names_only_components_ports_and_runnables(self) -> None:
        for need_id, found in self.proposals.items():
            for entry in (entry for proposal in found for entry in proposal.get("unclear") or [proposal["group"]]):
                with self.subTest(need=need_id):
                    self.assertTrue(entry["target"] is None or entry["target"]["kind"] in PROPOSABLE_KINDS)

    def test_the_readme_names_the_runs_model(self) -> None:
        (model,) = self.models
        self.assertIn(f"`{model}`", (EXCHANGE / "proposals" / "README.md").read_text(encoding="utf-8"))

    def test_each_decision_changes_a_proposal_or_settles_an_unclear_one(self) -> None:
        self.assertEqual(DECIDED, set(self.decisions))
        for need_id, decision in self.decisions.items():
            with self.subTest(need=need_id):
                self.assertRegex(decision["reason"], r"^\S.*\.$")
                self.assertTrue(in_the_model(decision["target"]))
                for proposal in self.proposals[need_id]:
                    if "group" in proposal:
                        self.assertNotEqual(proposal["group"]["target"], decision["target"])
                    else:
                        self.assertGreater(len(proposal["unclear"]), 1)

    def test_each_link_names_a_component_the_answer_key_names(self) -> None:
        """A proposal approved as it stands and a decision alike; no element only where the key has none."""
        for need_id, links in PREPARED.approved_links().items():
            named = {component(element) for element in key_elements(answer_key()["requirements"][need_id])}
            for link in links:
                with self.subTest(need=need_id):
                    self.assertIn(component(link["target"]), named or {None})


class TestTeamProject(unittest.TestCase):
    def setUp(self) -> None:
        self.lines = (TEAM / "conf.py").read_text(encoding="utf-8").splitlines()

    def region(self) -> list[str]:
        return self.lines[self.lines.index(REGION_START) : self.lines.index(REGION_END)]

    def test_the_region_links_into_vs_code_and_names_the_handover_path(self) -> None:
        region = self.region()
        self.assertIn(f'        "target_url": "{TARGET_URL}",', region)
        self.assertIn('        "json_path": "swcraft/needs.json",', region)
        self.assertEqual(4, sum(line.count('"parse_conditions": False') for line in region))
        self.assertEqual(6, sum(line.count('"parse_dynamic_functions": False') for line in region))
        self.assertEqual(2, sum(line.count('"allow_dead_links": True') for line in region))

    def test_the_region_declares_the_uuid_field_as_text(self) -> None:
        """SWCraft 0.25.0 writes ``uuid`` on every element need; undeclared, a ``-W`` build fails."""
        region = self.region()
        fields = region[region.index("needs_fields = {") : region.index("needs_links = {")]
        start = fields.index('    "uuid": {')
        entry = fields[start : fields.index("    },", start) + 1]
        self.assertTrue(any('"nullable": True' in line for line in entry), entry)
        self.assertTrue(any('"parse_dynamic_functions": False' in line for line in entry), entry)
        # No ``type``: Sphinx-Needs then reads the field as a string, as SWCraft's guide declares it.
        self.assertFalse(any('"type"' in line for line in entry), entry)

    def test_the_conditional_follows_the_region(self) -> None:
        tail = self.lines[self.lines.index(REGION_END) + 1 :]
        self.assertIn(CONDITIONAL, tail)
        self.assertEqual(1, sum(1 for line in self.lines if "needs_external_needs = []" in line))
        self.assertIn("needs_reproducible_json = True", tail)

    def test_requirements_pin_the_oracles_versions(self) -> None:
        pins = [
            line.strip() for line in (TEAM / "requirements.txt").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        self.assertEqual(["sphinx-needs==9.2.0", "sphinx==9.0.4", "ub-needs-exchange==1.1.0", "docutils==0.22.4"], pins)

    def test_the_handover_folder_is_git_ignored_and_absent_from_the_commit(self) -> None:
        ignored = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("demos/requirements-exchange/team/swcraft/", ignored)
        # The commit: a checkout has git and .git (the CI runner checks out); a kit has
        # no .git, and there only this half skips.
        with self.subTest("git ls-files"):
            git = shutil.which("git")
            if git is None or not (PROJECT_ROOT / ".git").exists():
                self.skipTest("no git or no .git: the commit's file list cannot be read")
            listed = subprocess.run(
                [git, "-C", str(PROJECT_ROOT), "ls-files", "--", "demos/requirements-exchange/team/swcraft"],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )
            self.assertEqual(0, listed.returncode, listed.stderr)
            self.assertEqual("", listed.stdout, "the handover folder's files are committed")


class TestTheImport(unittest.TestCase):
    """Both deliveries through the installed SWCraft's import, on a temporary copy."""

    def test_the_two_deliveries(self) -> None:
        tools = toolchain()
        with tempfile.TemporaryDirectory() as tmp:
            stage = PREPARED.Stage(Path(tmp), str(tools.swcraft), PROJECT_ROOT)
            questions = json.loads(stage.import_delivery("1.0", "--questions"))
            self.assertEqual(ANSWERABLE_FIELDS, [field["key"] for field in questions["fields"]])

            shipped = gate.read_yaml(tools, stage.manifest)
            stage.answer()
            dry = stage.import_delivery("1.0", "--dry-run").splitlines()
            self.assertEqual(HEADER.format(version="1.0"), dry[0])
            for line in (NOT_IMPORTED, REMOVED_BY_STATUS, SUMMARY_1_0):
                self.assertIn(line, dry)
            applied = stage.import_delivery("1.0").splitlines()
            self.assertIn(ANSWERS_STORED, applied)
            self.assertIn(SUMMARY_1_0, applied)

            # The import stores the answers of import-answers.yaml and the delivery's file name, nothing else.
            answers = gate.read_yaml(tools, EXCHANGE / "import-answers.yaml")
            (source,) = answers["requirements_import"]["sources"].values()
            self.assertNotIn("file", source)
            source["file"] = "needs.json"
            stored = gate.read_yaml(tools, stage.manifest)
            self.assertEqual({**shipped, **answers}, stored)

            second = stage.import_delivery("1.1").splitlines()
            self.assertEqual(HEADER.format(version="1.1"), second[0])
            self.assertIn(SUMMARY_1_1, second)
            self.assertIn(WITHDRAWN_LINE, second)
            self.assertEqual(stored, gate.read_yaml(tools, stage.manifest))


if __name__ == "__main__":
    unittest.main()
