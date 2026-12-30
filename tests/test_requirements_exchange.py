"""The requirements exchange: the shipped state, the ready-made sites, and the scenario walked on the command line.

``demos/requirements-exchange.md`` walks *import delivery 1.0 -> link -> build ->
import delivery 1.1 -> confirm -> start over* on the model this repository ships. Held here:

* **the shipped state**: the model before delivery 1.0, with no ``SWR-*`` requirement or link,
  no answers of an import in ``swcraft.yaml``, no store of links, and the seven external
  requirements at the team's earlier delivery ``0.9``;
* **the ready-made sites**: each shows the needs file it was built from (its links are held by
  ``tests/test_requirements_sites.py``), no file names a local path, and
  ``scripts/generate_requirements_prepared.py --check`` finds the three needs files current;
* **the walk**, with the installed SWCraft on temporary copies (without it the tests skip;
  ``SHOWCASE_REQUIRE_SWCRAFT=1`` makes that a failure). The AI's saved proposals are copied into
  the link store, and the approvals are written as the generator writes them, from those
  proposals and the person's decisions, because approving has no command;
* **the page**: its command-line Build, its counts, its table of the person's decisions, its limits, the
  need ids it and the deck quote, and, by the walk, every ``swcraft`` command and output line it quotes.

What this does not reach: the editor's panel and its *Link Requirements* tab, an AI assistant
making proposals, and the team's Sphinx (the generator builds the sites on the maintainer's machine).
``SHOWCASE_EXCHANGE_WALK_RECORD`` names a file the walk writes its observations to;
``SHOWCASE_EXCHANGE_WALK_KEEP`` names a directory the walk copies the project into at each of
the sites' three states.
"""

from __future__ import annotations

import collections
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import swcraft_on_path as gate
from test_model_coverage import STALE_HOLDERS, STALE_REQUIREMENT, expected_warnings, toolchain, warning_lines
from test_requirements_deliveries import (
    ANSWERS_STORED,
    EXCHANGE,
    FEATURE_IDS,
    HEADER,
    NOT_IMPORTED,
    REMOVED_BY_STATUS,
    REQUIREMENTS,
    SUMMARY_1_0,
    SUMMARY_1_1,
    WITHDRAWN_LINE,
    delivered,
    model_requirement,
)

PROJECT_ROOT = gate.PROJECT_ROOT
RECORD_ENV = "SHOWCASE_EXCHANGE_WALK_RECORD"
KEEP_ENV = "SHOWCASE_EXCHANGE_WALK_KEEP"
STUB = "HAZ_BTP_BRAKE_FADE"
WITHDRAWN = "SWR-BRK-011"
PREPARED_SCRIPT = PROJECT_ROOT / "scripts" / "generate_requirements_prepared.py"
#: What the import asks at the first delivery: the topics with no answer yet.
OPEN_TOPICS = ["types", "asil", "parent", "status"]
#: The totals of the links: the requirements linked, those of no element, the links written, the
#: elements they are on and the files they are written into.
LINKED, OF_NO_ELEMENT, LINKS, LINKED_ELEMENTS, LINKED_FILES = 44, 2, 49, 27, 8
#: The warnings and the needs of ``dist/needs.json`` at each step of the walk: as shipped, after the
#: import of 1.0, with the links, after the import of 1.1 and once its changed link is confirmed.
WARNINGS = (4, 50, 6, 6, 5)
NEEDS = (30, 30, 43, 43, 43)
#: The refusal of an Apply bound to a plan that is no longer the plan.
PLAN_CHANGED = "the plan changed since the dry run"
#: *Start over* from git: the shipped state again, whatever the walk wrote.
START_OVER = [
    "git restore --source=HEAD --staged --worktree -- model swcraft.yaml",
    "git clean -f -- model/requirements",
    "rm -rf requirement-links demos/requirements-exchange/team/swcraft",
    "swcraft clean-outputs --project swcraft.yaml",
]
#: What a site file must not hold: a path of the machine it was built on.
LOCAL_PATH_RE = re.compile(r"/(?:Users|home|private|tmp)/|/var/folders/|[A-Z]:\\Users\\")
UNALLOCATED_WARNING = (
    "WARNING: Requirement '{id}' is satisfied by no element: add `satisfies: [{id}@1]` on the component, "
    "port, runnable, composition, interface, task or hardware element that realizes it."
)
PAGE = PROJECT_ROOT / "demos" / "requirements-exchange.md"
#: The page's § 0: the kit's command-line Build, ``clean-outputs`` first as the panel's Build runs it
#: (``vscode_extension/src/commandCore.ts`` at the pinned release, ``BUILD_STEP_SUBCOMMANDS``).
SETUP_COMMANDS = [
    ["swcraft", *command.split(), "--project", "swcraft.yaml"]
    for command in ("clean-outputs", "validate", "generate diagrams", "generate needs", "generate trace")
]
#: The programs of the page's commands that are not SWCraft's: a shell's, git's and the site's own build.
OTHER_PROGRAMS = ("mkdir", "cp", "git", "rm", "python3.11", "<venv>/bin/pip", "<venv>/bin/sphinx-build")
#: A plan's digest, which the page writes as ``sha256:…``.
DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}")
#: A requirement's state on the traceability page.
TRACE_STATE_RE = re.compile(r'"state": "(linked|confirm-again|not-linked)"')
#: The extension's notification for a model link in a window with no SWCraft project
#: (``vscode_extension/src/helpLinks.ts`` at the pinned release).
NO_PROJECT_NOTIFICATION = "SWCraft: a model link was not opened — no SWCraft project is open in this window."
#: The page's limits sentence, case by case (whitespace folded).
LINK_LIMITS = (
    "In a window with no SWCraft project it opens nothing and shows one notification",
    "In another SWCraft project it opens that project's file of the same name, if the project has one",
    "otherwise opens nothing and leaves one line in the **SWCraft** output channel",
)
#: A component member kind -> its need id prefix; every other kind -> its layer's prefix.
MEMBER_PREFIX = {"port": "PORT", "runnable": "RUN"}
#: A component member kind -> the list of its component file that holds it.
MEMBER_LIST = {"port": "ports", "runnable": "runnables"}
LAYER_PREFIX = {
    "swc": "SWC",
    "interface": "IF",
    "composition": "COMP",
    "task": "TASK",
    "core": "HW",
    "partition": "HW",
    "processor": "HW",
    "memory": "HW",
}
#: The prefixes whose needs keep a name-form id and no ``uuid`` field: hardware holds no UUID, and a
#: task's is a model identity its need does not publish.
NAME_FORM_PREFIXES = {"TASK", "HW"}


PREPARED = gate.load_script("generate_requirements_prepared")
CHANGED = PREPARED.CHANGED


def handover_file(state: str) -> Path:
    """The needs file the committed site of *state* was built from."""
    return EXCHANGE / PREPARED.SITES_NAME / f"{state}.needs.json"


#: Requirement id -> its links as the walkthrough approves them, read once.
approved = functools.cache(PREPARED.approved_links)


def approved_elements(need_id: str) -> list[dict[str, Any]]:
    """The elements the walkthrough links *need_id* to; empty: no element."""
    return [link["target"] for link in approved()[need_id] if link["target"] is not None]


def changed_holder() -> dict[str, Any]:
    """The element whose link to ``CHANGED`` turns unconfirmed at delivery 1.1, as a link's target addresses it."""
    (holder,) = approved_elements(CHANGED)
    return holder


def delivery_ids(version: str) -> list[str]:
    return list(delivered(version)[1])


def project_relative(path: Path, root: Path = PROJECT_ROOT) -> str:
    """*path* relative to the project (*root*), so that in the walk it names the copy's file."""
    return path.relative_to(root).as_posix()


def with_unallocated(by_design: list[str], need_ids: list[str]) -> list[str]:
    """The warnings by design and one *satisfied by no element* warning per requirement of *need_ids*."""
    return sorted([*by_design, *(UNALLOCATED_WARNING.format(id=need_id) for need_id in need_ids)])


def need_prefix_and_title(target: dict[str, Any]) -> tuple[str, str]:
    """The need id prefix of a link target's kind and the title of its need, the element's dotted name
    (``owner.name`` for a port or a runnable, ``name`` otherwise)."""
    if target["kind"] in MEMBER_PREFIX:
        return MEMBER_PREFIX[target["kind"]], f"{target['owner']}.{target['name']}"
    return LAYER_PREFIX[target["kind"]], target["name"]


def need_id_by(prefix: str, title: str, needs: dict[str, Any]) -> str:
    """The one need of *needs* whose id has *prefix* and whose title is *title*."""
    found = [need_id for need_id, need in needs.items() if need_id.startswith(f"{prefix}-") and need["title"] == title]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} needs of prefix {prefix}- titled {title!r}, expected one: {found}")
    return found[0]


def element_need_id(target: dict[str, Any], needs: dict[str, Any]) -> str:
    """The id SWCraft's needs file *needs* gives the element a link's target addresses.

    An element holding a UUID is published as ``<PREFIX>-<uuid>`` (SWCraft 0.25.0), so the id is
    looked up by the kind's prefix and the element's title, not built; :meth:`TestTheWalk.check_needs`
    and :class:`TestQuotedNeedIds` hold the id's UUID part against the model.
    """
    return need_id_by(*need_prefix_and_title(target), needs)


def uuid_need_id(prefix: str, uuid: str) -> str:
    """The need id SWCraft 0.25.0 gives an element holding *uuid*: the kind's *prefix* and the UUID with
    a ``DCE:`` prefix dropped, lowercase; the need's ``uuid`` field keeps the model's spelling."""
    bare = uuid[len("DCE:"):] if uuid.upper().startswith("DCE:") else uuid
    return f"{prefix}-{bare.lower()}"


def model_uuid(path: Path, member: tuple[str, str] | None = None) -> str | None:
    """The ``uuid`` line of the element YAML file at *path*, or of its *member* ``(list, name)``
    (``("ports", "pPermittedBrakeAction")``); None when it holds none."""
    text = path.read_text(encoding="utf-8")
    found = gate.yaml_uuids(text) if member is None else gate.yaml_uuids(text, member[1], member[0])
    if len(found) > 1:
        raise AssertionError(f"{path.name}: {len(found)} uuid lines for {member or 'the element'}: {found}")
    return found[0] if found else None


def element_model_uuid(path: Path, kind: str, title: str) -> str | None:
    """The ``uuid`` line the model file at *path* holds for the element of *kind* titled *title*
    (every other kind is its own file)."""
    if kind in MEMBER_LIST:
        return model_uuid(path, (MEMBER_LIST[kind], title.partition(".")[2]))
    return model_uuid(path)


def satisfying_sites(links: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Member (``<id>@<version>``) -> the sites whose ``satisfies`` lists it."""
    sites: dict[str, list[dict[str, Any]]] = {}
    for entry in links["links"]:
        for member in entry["members"]:
            sites.setdefault(member, []).append(entry["site"])
    return sites


class Walk(PREPARED.Stage):
    """The project copied into a temporary directory, and the walkthrough's steps on it."""

    def __init__(self, root: Path) -> None:
        super().__init__(root, str(toolchain().swcraft), PROJECT_ROOT)
        self.store = root / PREPARED.LINKS_STORE
        #: Every command run, without ``--project swcraft.yaml`` and with its digest folded; every line printed.
        self.commands: list[set[str]] = []
        self.printed: set[str] = set()

    def run(self, *args: str, expect: int = 0) -> subprocess.CompletedProcess[str]:
        completed = super().run(*args, expect=expect)
        self.commands.append({DIGEST_RE.sub("sha256:…", arg) for arg in args})
        self.printed.update(line.strip() for line in (completed.stdout + completed.stderr).splitlines())
        return completed

    def output(self, *args: str, expect: int = 0) -> str:
        """What ``swcraft`` with *args* prints, standard output first."""
        completed = self.run(*args, expect=expect)
        return completed.stdout + completed.stderr

    def open_topics(self, version: str) -> list[str]:
        """The topics delivery *version* still asks about."""
        questions = json.loads(self.import_delivery(version, "--questions"))
        return [question["topic"] for question in questions["openQuestions"]]

    def links_view(self) -> tuple[dict[str, int], list[str], list[str]]:
        """The documents' counts added up, the problems, and the lines ``swcraft links view`` prints."""
        view = json.loads(self.run("links", "view", "--format", "json").stdout)
        names = ("approved", "proposed", "unclear")
        counts = {name: sum(document["counts"][name] for document in view["documents"]) for name in names}
        return counts, view["problems"], self.output("links", "view").splitlines()

    def write(self) -> str:
        """The dry run, then the run bound to its plan, as the tab's **Write**; the second's report."""
        return self.output("links", "apply", "--expect-plan", plan_digest(self.output("links", "apply", "--dry-run")))

    def warnings(self) -> list[str]:
        return sorted(warning_lines(self.output("check-model")))

    def links(self) -> dict[str, Any]:
        return gate.model_links(toolchain(), self.root / "model")

    def needs_file(self) -> dict[str, Any]:
        return json.loads(self.generate_needs())

    def needs_count(self) -> int:
        """How many needs ``dist/needs.json`` holds, generated from the model as it stands."""
        document = self.needs_file()
        return len(document["versions"][document["current_version"]]["needs"])

    def files(self) -> dict[str, bytes]:
        """Every file of the copy but git's own, by its relative path."""
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in self.root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }

    def keep(self, name: str) -> None:
        """Copy the project as it stands, ``dist/needs.json`` included, into the keep directory."""
        keep_dir = os.environ.get(KEEP_ENV)
        if keep_dir:
            shutil.copytree(self.root, Path(keep_dir) / name)


def plan_digest(report: str) -> str:
    """The digest on a dry run's ``Plan:`` line."""
    plan = re.search(r"^Plan: (sha256:[0-9a-f]{64})$", report, re.MULTILINE)
    assert plan is not None, report
    return plan.group(1)


def report_lines(output: str, *starts: str) -> list[str]:
    """An import report's lines above its first section, and the later lines that begin with one of *starts*."""
    lines = output.splitlines()
    end = lines.index("")
    return lines[:end] + [line for line in lines[end:] if line.startswith(starts)]


def summary(*, written: int = 0, confirmed: int = 0, done: int = 0, stale: int = 0, files: int = 0) -> str:
    """The *Summary:* line of an Apply with these counts and nothing else."""
    return (
        f"Summary: {written} written, {confirmed} confirmed, 0 rejected, {done} already done, {stale} stale, "
        f"0 not written, 0 undecided; {files} files"
    )


def apply_summary(output: str) -> str:
    """An Apply report's *Summary:* line."""
    return next(line for line in output.splitlines() if line.startswith("Summary: "))


class TestShippedState(unittest.TestCase):
    """The model the repository ships is the state before delivery 1.0."""

    def test_no_software_requirement_no_answers_and_no_link_store(self) -> None:
        self.assertEqual([], sorted(path.name for path in REQUIREMENTS.glob("SWR-*")))
        self.assertNotIn("requirements_import", gate.MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse((PROJECT_ROOT / PREPARED.LINKS_STORE).exists())
        holding = [
            path.relative_to(PROJECT_ROOT).as_posix()
            for path in sorted((PROJECT_ROOT / "model").rglob("*.yaml"))
            if "SWR-" in path.read_text(encoding="utf-8")
        ]
        self.assertEqual([], holding)

    def test_the_seven_externals_are_at_the_earlier_delivery(self) -> None:
        externals = sorted(
            path.stem
            for path in REQUIREMENTS.glob("*.yaml")
            if model_requirement(path.stem).get("source") == "external" and path.stem != STUB
        )
        self.assertEqual(sorted(FEATURE_IDS), externals)
        for need_id in FEATURE_IDS:
            with self.subTest(need_id=need_id):
                self.assertEqual("0.9", model_requirement(need_id).get("baseline"))

    def test_no_link_names_a_software_requirement(self) -> None:
        links = gate.model_links(toolchain())
        members = sorted(member for entry in links["links"] for member in entry["members"])
        self.assertEqual([], [member for member in members if member.startswith("SWR-")])


class TestPreparedFiles(unittest.TestCase):
    """The ready-made sites and their needs files, as committed."""

    def test_each_site_shows_the_needs_file_it_was_built_from(self) -> None:
        for state, version in PREPARED.STATES.items():
            with self.subTest(state=state):
                handover = json.loads(handover_file(state).read_text(encoding="utf-8"))
                self.assertEqual(version, handover["current_version"])
                page = (EXCHANGE / PREPARED.SITES_NAME / state / "index.html").read_text(encoding="utf-8")
                self.assertIn(f"delivery {version}", page)
                for need_id in handover["versions"][version]["needs"]:
                    self.assertIn(f">{need_id}<", page, need_id)
        unconfirmed = (EXCHANGE / PREPARED.SITES_NAME / "1.1-unconfirmed" / "index.html").read_text(encoding="utf-8")
        confirmed = (EXCHANGE / PREPARED.SITES_NAME / "1.1-confirmed" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(1, unconfirmed.count("satisfied by (unconfirmed)"))
        self.assertEqual(0, confirmed.count("satisfied by (unconfirmed)"))

    def test_the_prepared_files_name_no_local_path(self) -> None:
        """Every file under ``sites/``: no path of the machine it was made on."""
        sites = EXCHANGE / PREPARED.SITES_NAME
        files = [path for path in sorted(sites.rglob("*")) if path.is_file()]
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(EXCHANGE).as_posix()):
                self.assertIsNone(LOCAL_PATH_RE.search(path.read_bytes().decode("utf-8", errors="replace")))
                self.assertNotIn(path.name, PREPARED.SITE_REFUSED_NAMES)

    def test_the_committed_files_are_the_generators_output(self) -> None:
        """The three needs files; the sites' HTML only on the maintainer's machine (Sphinx)."""
        tools = toolchain()
        result = subprocess.run(
            [sys.executable, str(PREPARED_SCRIPT), "--check"],
            capture_output=True, text=True, encoding="utf-8", check=False, timeout=gate.COMMAND_TIMEOUT,
            env={**os.environ, "PATH": os.pathsep.join([str(tools.swcraft.parent), os.environ.get("PATH", "")])},
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)


def page_section(start: str = "", end: str | None = None) -> str:
    """The page's text from its heading *start* to its heading *end*; without them, the whole page."""
    text = PAGE.read_text(encoding="utf-8")
    return text[text.index(start) : None if end is None else text.index(end)]


def folded(text: str) -> str:
    """*text* with every run of whitespace as one space, as a reader sees a paragraph."""
    return " ".join(text.split())


def blocks(text: str) -> list[list[str]]:
    """The lines of each ``text`` block of *text*, a block inside a list item included, without empty lines."""
    found = re.findall(r"^ *```text\n(.*?)^ *```$", text, re.DOTALL | re.MULTILINE)
    return [[line for line in textwrap.dedent(block).splitlines() if line.strip()] for block in found]


def setup_commands() -> list[list[str]]:
    """The command block of the page's § 0: the kit's command-line Build, one argv per line."""
    return [line.split() for line in blocks(page_section("## 0. Setup", "## 1. "))[0]]


class TestThePage(unittest.TestCase):
    """What the page says of the kit's command-line Build, of the links and of the site's link."""

    def test_the_page_states_the_walks_counts(self) -> None:
        text = folded(page_section())
        warnings = [int(count) for count in re.findall(r"\*\*(\d+) warnings\*\*", text)]
        self.assertEqual([WARNINGS[0], *WARNINGS], warnings, "the shipped model's twice, then step by step")
        for statement in (
            f"**Write {LINKS} approved to the model…**",
            f"*{LINKS} links for {LINKED_ELEMENTS} elements*",
            f"*{LINKS} links written for {LINKED_ELEMENTS} elements*",
            f"{LINKED} requirements are linked now",
            f"holds {NEEDS[2]} needs",
        ):
            with self.subTest(statement=statement):
                self.assertIn(statement, text)

    def test_the_page_names_the_requirements_of_two_elements_and_of_none(self) -> None:
        text = folded(page_section("### Approve, group by group", "### Decide what the AI left open"))
        two, none = text.split("The group *No element*")
        listed = re.findall(r"`(SWR-[A-Z]+-\d+)`", two[two.index("A requirement that obliges two elements") :])
        self.assertEqual(sorted(need_id for need_id in approved() if len(approved_elements(need_id)) == 2), listed)
        confirmed = re.findall(r"`(SWR-[A-Z]+-\d+)`", none.split("In *No document*")[0])
        self.assertEqual(sorted(need_id for need_id in approved() if not approved_elements(need_id)), confirmed)

    def test_the_table_of_decisions_is_the_decisions_file(self) -> None:
        """One row per decision: the requirement's text as delivered, then the element the person chooses."""
        decisions = json.loads((PROJECT_ROOT / PREPARED.DECISIONS).read_text(encoding="utf-8"))["decisions"]
        needs = delivered("1.0")[1]
        table = page_section("### Decide what the AI left open", "### Write")
        rows = {match.group(1): match.group(0) for match in re.finditer(r"^\| \**`(SWR-[^`]+)`.*$", table, re.MULTILINE)}
        self.assertEqual(sorted(decisions), sorted(rows))
        for need_id, decision in decisions.items():
            requirement, _, chosen, _ = rows[need_id].strip("| ").split(" | ")
            with self.subTest(need_id=need_id):
                self.assertIn(f'"{needs[need_id]["content"]}"', requirement)
                self.assertIn(f"`{need_prefix_and_title(decision['target'])[1]}`", chosen)

    def test_start_over_is_the_pages_block(self) -> None:
        self.assertEqual([START_OVER], blocks(page_section("## 6. Start over", "## What this does not show")))

    def test_the_kits_command_line_build_empties_the_outputs_first(self) -> None:
        self.assertEqual(SETUP_COMMANDS, setup_commands())

    def test_the_kits_command_line_build_empties_dist_and_keeps_the_approvals(self) -> None:
        """On a copy, the page's commands remove what an earlier run left in ``dist/``, never the link store."""
        toolchain()
        with tempfile.TemporaryDirectory() as tmp:
            walk = Walk(Path(tmp))
            left_over = walk.root / "dist" / "left-over.json"
            approvals = walk.store / "no-document.approvals.json"
            for path in (left_over, approvals):
                path.parent.mkdir()
                path.write_text("{}\n", encoding="utf-8", newline="\n")
            for argv in setup_commands():
                self.assertEqual(["--project", "swcraft.yaml"], argv[-2:], argv)
                walk.run(*argv[1:-2])
            self.assertFalse(left_over.exists())
            self.assertTrue(approvals.is_file())
            self.assertTrue((walk.root / "dist" / "model.arxml").is_file())
            self.assertTrue(walk.needs_path.is_file())

    def test_the_links_limits_name_each_case_of_another_folder(self) -> None:
        text = folded(page_section())
        for sentence in (*LINK_LIMITS, NO_PROJECT_NOTIFICATION):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)


#: The deck's Markdown sources, the one for the room and the public one.
DECK_SOURCES = tuple(
    PROJECT_ROOT / "demos" / f"requirements-exchange-presentation{audience}.md" for audience in ("", "-public")
)
#: The page, which quotes a UUID-form need id, and the deck's sources and HTML copies, which may.
QUOTING_FILES = (PAGE, *DECK_SOURCES, *(source.with_suffix(".html") for source in DECK_SOURCES))
#: The need id prefixes of the elements that hold a UUID.
UUID_PREFIXES = sorted({*MEMBER_PREFIX.values(), *LAYER_PREFIX.values()} - NAME_FORM_PREFIXES)
#: A need id of an element holding a UUID, as a page quotes it.
UUID_NEED_ID_RE = re.compile(
    rf"\b(?P<prefix>{'|'.join(UUID_PREFIXES)})"
    r"-[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\b"
)
#: A need id prefix of a component member -> its kind.
MEMBER_KIND = {prefix: kind for kind, prefix in MEMBER_PREFIX.items()}


class TestQuotedNeedIds(unittest.TestCase):
    """The UUID-form ids the page and the deck quote are the model's: a renewed UUID fails here."""

    def setUp(self) -> None:
        self.needs = json.loads(handover_file("1.0").read_text(encoding="utf-8"))["versions"]["1.0"]["needs"]

    def test_each_quoted_id_is_a_need_of_the_site_with_the_models_uuid(self) -> None:
        for path in QUOTING_FILES:
            text = path.read_text(encoding="utf-8")
            quoted = {match.group(0): match.group("prefix") for match in UUID_NEED_ID_RE.finditer(text)}
            if path == PAGE:
                self.assertTrue(quoted, project_relative(path))
            for need_id, prefix in sorted(quoted.items()):
                with self.subTest(file=project_relative(path), need=need_id):
                    self.assertIn(need_id, self.needs)
                    need = self.needs[need_id]
                    self.assertEqual(uuid_need_id(prefix, need["uuid"]), need_id)
                    kind = MEMBER_KIND.get(prefix, "")
                    model_file = PROJECT_ROOT / "model" / need["swcraft_path"]
                    self.assertEqual(element_model_uuid(model_file, kind, need["title"]), need["uuid"])

    def test_the_quoted_component_member_is_the_changed_holder(self) -> None:
        holder = element_need_id(changed_holder(), self.needs)
        for path in QUOTING_FILES:
            text = path.read_text(encoding="utf-8")
            members = {match.group(0) for match in UUID_NEED_ID_RE.finditer(text) if match.group("prefix") in MEMBER_KIND}
            with self.subTest(file=project_relative(path)):
                self.assertLessEqual(members, {holder})


class TestTheWalk(unittest.TestCase):
    """``demos/requirements-exchange.md`` on the command line, on a temporary copy."""

    maxDiff = None

    def assert_linked_exactly(self, sites: dict[str, list[dict[str, Any]]], need_id: str, version: int) -> None:
        """*need_id* is satisfied by exactly its approved elements, at *version* and at no other."""
        found = {member: listed for member, listed in sites.items() if member.split("@")[0] == need_id}
        self.assertEqual([f"{need_id}@{version}"], list(found))
        self.assertCountEqual(approved_elements(need_id), found[f"{need_id}@{version}"])

    def assert_the_page_quotes(self, walk: Walk) -> None:
        """Each ``swcraft`` command of the page was run by *walk*, and each other line of a block was printed.

        A command quoted in a sentence may leave out arguments. A command of another program is only
        recognised, not run here.
        """
        text = page_section()
        lines = [line for block in blocks(text) for line in block]
        prose = re.sub(r"^ *```text\n.*?^ *```$", "", text, flags=re.DOTALL | re.MULTILINE)
        quoted = [folded(span) for span in re.findall(r"`(swcraft [^`]+)`", prose)]
        for line in [line for line in lines if line.startswith("swcraft ")]:
            with self.subTest(command=line):
                self.assertIn(" --project swcraft.yaml", line)
                self.assertIn(set(line.replace(" --project swcraft.yaml", "").split()[1:]), walk.commands)
        for span in quoted:
            with self.subTest(command=span):
                words = set(span.replace(" --project swcraft.yaml", "").split()[1:])
                self.assertTrue(any(words <= command for command in walk.commands))
        for line in lines:
            if not line.startswith("swcraft ") and line.split()[0] not in OTHER_PROGRAMS:
                with self.subTest(line=line):
                    self.assertIn(line.strip(), walk.printed)

    def test_the_requirements_exchange(self) -> None:
        toolchain()
        started = time.monotonic()
        links = approved()
        unlinked = sorted(need_id for need_id in links if not approved_elements(need_id))
        with_element = sorted(set(links) - set(unlinked))
        self.assertEqual((LINKED, OF_NO_ELEMENT), (len(with_element), len(unlinked)))
        targets = [target for need_id in with_element for target in approved_elements(need_id)]
        elements = {json.dumps(target, sort_keys=True) for target in targets}
        self.assertEqual((LINKS, LINKED_ELEMENTS), (len(targets), len(elements)))
        by_design = expected_warnings()
        record: dict[str, Any] = {}
        with tempfile.TemporaryDirectory() as tmp:
            walk = Walk(Path(tmp))
            self.assertEqual(by_design, walk.warnings())
            needs_counts = [walk.needs_count()]

            # 1. Delivery 1.0: refused with nothing written until its questions are answered.
            shipped = walk.files()
            refused = walk.import_delivery("1.0", expect=3)
            self.assertIn("Nothing was written.", refused.splitlines())
            self.assertEqual(shipped, walk.files())
            self.assertEqual(OPEN_TOPICS, walk.open_topics("1.0"))
            walk.answer()
            self.assertEqual([], walk.open_topics("1.0"))
            dry = walk.import_delivery("1.0", "--dry-run")
            imported = walk.import_delivery("1.0", "--expect-plan", plan_digest(dry))
            lines = report_lines(imported)
            self.assertEqual(
                [HEADER.format(version="1.0"), NOT_IMPORTED, REMOVED_BY_STATUS, ANSWERS_STORED, SUMMARY_1_0], lines
            )
            after_import = walk.warnings()
            self.assertEqual(with_unallocated(by_design, list(links)), after_import)
            needs_counts.append(walk.needs_count())
            record.update({"importReport1.0": lines, "warningsAfterImport1.0": len(after_import)})

            # 2. Every saved proposal stands. A plan is refused once another approval joins it; then all are written.
            walk.propose()
            counts, problems, proposed_view = walk.links_view()
            self.assertEqual([], problems)
            self.assertEqual((0, len(links)), (counts["approved"], counts["proposed"] + counts["unclear"]))
            walk.approve(links, [CHANGED])
            earlier_plan = plan_digest(walk.output("links", "apply", "--dry-run"))
            walk.approve(links, links)
            before = walk.files()
            refused = walk.output("links", "apply", "--expect-plan", earlier_plan, expect=1)
            self.assertIn(PLAN_CHANGED, refused)
            self.assertEqual(before, walk.files())
            written = apply_summary(walk.write())
            self.assertEqual(summary(written=LINKS, files=LINKED_FILES), written)
            again = walk.output("links", "apply")
            self.assertEqual(summary(done=LINKS), apply_summary(again))
            self.assertIn("No change.", again.splitlines())
            self.assertEqual("*\n", (walk.store / ".gitignore").read_text(encoding="utf-8"))
            counts, problems, applied_view = walk.links_view()
            self.assertEqual([], problems)
            self.assertEqual({"approved": len(links), "proposed": 0, "unclear": 0}, counts)
            linked = walk.warnings()
            self.assertEqual(with_unallocated(by_design, unlinked), linked)
            sites = satisfying_sites(walk.links())
            for need_id in with_element:
                with self.subTest(need_id=need_id):
                    self.assert_linked_exactly(sites, need_id, 1)
            for need_id in unlinked:
                self.assertFalse(any(member.split("@")[0] == need_id for member in sites), need_id)
            record.update(
                {
                    "linksViewProposed": proposed_view,
                    "links": written,
                    "linksAgain": apply_summary(again),
                    "linksViewApplied": applied_view,
                    "warningsAfterLinking": len(linked),
                }
            )

            # 3. The build: the traceability page's counts as the page quotes them, then the needs file:
            # delivery 1.0, the linked elements, the stale case.
            for argv in SETUP_COMMANDS:
                walk.run(*argv[1:-2])
            trace = (walk.root / "dist" / "trace.html").read_text(encoding="utf-8")
            states = collections.Counter(TRACE_STATE_RE.findall(trace))
            total, off = sum(states.values()), states["not-linked"]
            page = folded(page_section("## 3. Build", "## 4. "))
            for statement in (
                f"*{total - off} of {total} requirements are linked to the architecture*",
                f"*{states['linked']} Linked*, *{states['confirm-again']} Confirm again*, *{off} Not linked*",
            ):
                self.assertIn(statement, page)
            needs_file = walk.needs_file()
            self.assertEqual("1.0", needs_file["current_version"])
            needs = needs_file["versions"]["1.0"]["needs"]
            self.check_needs(walk, needs, with_element, delivery_ids("1.0"))
            self.assertIn(CHANGED, needs[element_need_id(changed_holder(), needs)].get("satisfies", []))
            needs_counts.append(len(needs))
            walk.keep("1.0")
            self.assert_handover(walk, "1.0")

            # 5, import: delivery 1.1 asks nothing; one requirement changed, one withdrawn.
            self.assertEqual([], walk.open_topics("1.1"))
            walk.import_delivery("1.1", "--dry-run")
            imported = walk.import_delivery("1.1")
            lines = report_lines(imported, f"  {CHANGED} v", f"  {WITHDRAWN} (")
            self.assertEqual(
                [
                    HEADER.format(version="1.1"),
                    NOT_IMPORTED,
                    REMOVED_BY_STATUS,
                    SUMMARY_1_1,
                    f"  {CHANGED} v1 → v2 (description, baseline, delivered.rev)",
                    WITHDRAWN_LINE,
                ],
                lines,
            )
            self.assertFalse((walk.root / "model" / "requirements" / f"{WITHDRAWN}.yaml").exists())
            unconfirmed = walk.warnings()
            expected_left = with_unallocated(by_design, [need_id for need_id in unlinked if need_id != WITHDRAWN])
            awaiting = [line for line in unconfirmed if line not in expected_left]
            self.assertEqual(1, len(awaiting), awaiting)
            self.assertIn(f"'{CHANGED}@1'", awaiting[0])
            self.assertIn(f"'{changed_holder()['name']}'", awaiting[0])
            self.assertEqual(expected_left, sorted(line for line in unconfirmed if line != awaiting[0]))
            _, problems, changed_view = walk.links_view()
            self.assertTrue(problems)
            self.assertTrue(all(f"'{CHANGED}'" in line or f"'{WITHDRAWN}'" in line for line in problems), problems)
            record.update(
                {
                    "importReport1.1": lines,
                    "linksViewAfterImport1.1": changed_view,
                    "warningsAfterImport1.1": len(unconfirmed),
                    "awaitingConfirmation": awaiting[0],
                }
            )
            needs_file = walk.needs_file()
            self.assertEqual("1.1", needs_file["current_version"])
            needs = needs_file["versions"]["1.1"]["needs"]
            holder = needs[element_need_id(changed_holder(), needs)]
            self.assertIn(CHANGED, holder.get("satisfies_unconfirmed", []))
            self.assertNotIn(CHANGED, holder.get("satisfies", []))
            self.assertFalse(any(WITHDRAWN in json.dumps(need) for need in needs.values()))
            needs_counts.append(len(needs))
            walk.keep("1.1-unconfirmed")
            self.assert_handover(walk, "1.1-unconfirmed")

            # 5, confirmation: the requirement approved again as it reads now, the link moved to version 2.
            walk.approve(links, [CHANGED])
            confirm = apply_summary(walk.write())
            self.assertEqual(summary(confirmed=1, done=LINKS - 1, files=1), confirm)
            confirmed = walk.warnings()
            self.assertEqual(expected_left, confirmed)
            counted = tuple(len(lines) for lines in (by_design, after_import, linked, unconfirmed, confirmed))
            self.assertEqual(WARNINGS, counted)
            record.update(
                {
                    "confirm": confirm,
                    "linksViewConfirmed": walk.links_view()[2],
                    "warningsAfterConfirmation": len(confirmed),
                }
            )
            self.assert_linked_exactly(satisfying_sites(walk.links()), CHANGED, 2)
            needs_file = walk.needs_file()
            self.assertEqual("1.1", needs_file["current_version"])
            needs = needs_file["versions"]["1.1"]["needs"]
            holder = needs[element_need_id(changed_holder(), needs)]
            self.assertIn(CHANGED, holder.get("satisfies", []))
            self.assertNotIn(CHANGED, holder.get("satisfies_unconfirmed", []))
            self.check_needs(walk, needs, with_element, delivery_ids("1.1"))
            needs_counts.append(len(needs))
            self.assertEqual(NEEDS, tuple(needs_counts))
            record["needs"] = needs_counts
            walk.keep("1.1-confirmed")
            self.assert_handover(walk, "1.1-confirmed")
            self.assert_the_page_quotes(walk)

        record["seconds"] = round(time.monotonic() - started, 1)
        record_path = os.environ.get(RECORD_ENV)
        if record_path:
            Path(record_path).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")

    def test_an_approval_of_a_text_that_changed_since_is_stale(self) -> None:
        """Approved at 1.0 and not written: after 1.1 the view names it, and Apply marks it and links nothing."""
        toolchain()
        with tempfile.TemporaryDirectory() as tmp:
            walk = Walk(Path(tmp))
            walk.answer()
            walk.import_delivery("1.0")
            walk.approve(approved(), [CHANGED])
            walk.import_delivery("1.1")
            (problem,) = json.loads(walk.run("links", "view", "--format", "json").stdout)["problems"]
            self.assertIn(CHANGED, problem)
            self.assertIn("changed since you approved it", problem)
            self.assertEqual(summary(stale=1), apply_summary(walk.write()))
            (path,) = walk.store.glob("*.approvals.json")
            (approval,) = json.loads(path.read_text(encoding="utf-8"))["approvals"]
            self.assertIn("changed since you approved it", approval["stale"])
            self.assertEqual([], [m for m in satisfying_sites(walk.links()) if m.startswith(f"{CHANGED}@")])

    @unittest.skipIf(os.name == "nt", "Start over's commands are a POSIX shell's")
    def test_start_over_gives_the_shipped_state(self) -> None:
        """The walk's end in a git repository of its own, then :data:`START_OVER`: every file as committed."""
        toolchain()
        environment = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        with tempfile.TemporaryDirectory() as tmp:
            walk = Walk(Path(tmp))

            def git(*args: str) -> str:
                completed = gate.PINNED.run_command(["git", *args], f"git {args[0]}", cwd=walk.root, env=environment)
                self.assertEqual(0, completed.returncode, completed.stderr)
                return completed.stdout

            shutil.copy2(PROJECT_ROOT / ".gitignore", walk.root / ".gitignore")
            git("init", "--quiet")
            git("add", "--all")
            git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "shipped")
            shipped = walk.files()

            walk.answer()
            walk.import_delivery("1.0")
            walk.propose()
            self.assertNotIn(PREPARED.LINKS_STORE, git("status", "--porcelain"))
            walk.approve(approved(), approved())
            walk.write()
            handed_over = walk.root / PREPARED.EXCHANGE / "team" / "swcraft" / "needs.json"
            handed_over.parent.mkdir()
            handed_over.write_bytes(walk.generate_needs())
            walk.import_delivery("1.1")
            walk.approve(approved(), [CHANGED])
            walk.write()
            left = git("status", "--porcelain", "--ignored").splitlines()
            ignored = ("dist/", "requirement-links/", "demos/requirements-exchange/team/swcraft/")
            for line in (" M swcraft.yaml", *(f"!! {name}" for name in ignored)):
                self.assertIn(line, left)

            for command in START_OVER:
                program, *args = command.split()
                if program == "swcraft":
                    walk.run(*args[:-2])
                else:
                    completed = gate.PINNED.run_command([program, *args], command, cwd=walk.root, env=environment)
                    self.assertEqual(0, completed.returncode, completed.stderr)
            self.assertEqual("", git("status", "--porcelain", "--ignored"))
            self.assertEqual(shipped, walk.files())

    def assert_handover(self, walk: Walk, state: str) -> None:
        """The walk's ``dist/needs.json`` at *state* is the one the committed site of *state* was built from."""
        self.assertEqual(
            handover_file(state).read_bytes(),
            walk.needs_path.read_bytes(),
            f"{project_relative(handover_file(state))} differs from the page's steps: "
            "run scripts/generate_requirements_prepared.py with --sphinx-build",
        )

    def check_needs(
        self,
        walk: Walk,
        needs: dict[str, Any],
        with_element: list[str],
        incoming: list[str],
    ) -> None:
        """Every linked element a need satisfying its requirement, with its file; the stale case; no incoming need."""
        for need_id, target in ((need_id, target) for need_id in with_element for target in approved_elements(need_id)):
            element = element_need_id(target, needs)
            with self.subTest(requirement=need_id, element=element):
                self.assertIn(need_id, needs[element].get("satisfies", []))
                path = needs[element].get("swcraft_path", "")
                self.assertTrue(path)
                self.assertTrue((walk.root / "model" / path).is_file(), path)
                self.assert_uuid_form(needs[element], target, walk.root / "model" / path)
        for holder in STALE_HOLDERS:
            interface = need_id_by(LAYER_PREFIX["interface"], holder, needs)
            self.assertIn(STALE_REQUIREMENT, needs[interface].get("satisfies_unconfirmed", []), holder)
        self.assertEqual([], sorted(set(needs) & {*incoming, STUB}))
        for need in needs.values():
            self.assertTrue(need.get("swcraft_path"), need["id"])

    def assert_uuid_form(self, need: dict[str, Any], target: dict[str, Any], path: Path) -> None:
        """A task or hardware need is ``<prefix>-<name>`` with no ``uuid`` field; an element holding a UUID
        is the need ``<prefix>-<uuid>``, its ``uuid`` the model file's line."""
        prefix, title = need_prefix_and_title(target)
        if prefix in NAME_FORM_PREFIXES:
            self.assertEqual(f"{prefix}-{title}", need["id"])
            self.assertNotIn("uuid", need, need["id"])
            return
        uuid = need.get("uuid")
        if uuid is not None:
            self.assertEqual(uuid_need_id(prefix, uuid), need["id"])
        self.assertEqual(element_model_uuid(path, target["kind"], title), uuid, need["id"])


if __name__ == "__main__":
    unittest.main()
