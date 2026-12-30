"""Write the requirements exchange's ready-made sites and the needs files they are built from.

On a temporary copy of the committed project, with the ``swcraft`` on ``PATH``, this script follows
``demos/requirements-exchange.md``: it imports delivery 1.0 with ``import-answers.yaml``, copies the
AI's saved proposals (``proposals/``) into the link store, approves them with the person's decisions
(``decisions.json``) in place of the proposals they settle or change, applies the links, imports
delivery 1.1 and confirms the one link that changed. Under ``demos/requirements-exchange/sites/`` it
writes:

* ``<state>.needs.json``: the architecture's ``dist/needs.json`` at each of :data:`STATES`;
* ``<state>/``, with ``--sphinx-build``: the team's site built from that needs file;
* ``1.0-original/``, with ``--sphinx-build``: the team's site of delivery 1.0 before any handover.

A site is built from its needs file, so a needs file that would change is refused without
``--sphinx-build``. ``--check`` writes nothing and exits 1 when a committed file differs; the sites
are compared only with ``--sphinx-build``, with Sphinx-Needs' random container ids masked. Any
failure is one ``Error:`` line and exit 2.

It needs the SWCraft release ``swcraft.yaml`` pins and, for the sites, the Sphinx of
``team/requirements.txt``. Maintainer tooling, not a kit member.

Usage::

    python scripts/generate_requirements_prepared.py --check
    python scripts/generate_requirements_prepared.py --sphinx-build <venv>/bin/sphinx-build [--check]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from pinned_swcraft import ToolchainError, copy_project, run_command, run_generator
from repository_rules import IGNORED_NAMES, SITE_REFUSED_NAMES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
#: The scenario's folder, relative to a project root: every path of the exchange is derived from it.
EXCHANGE = Path("demos") / "requirements-exchange"
EXCHANGE_DIR = PROJECT_ROOT / EXCHANGE
SITES_NAME = "sites"
#: What a temporary copy of the project holds.
COPIED = ("swcraft.yaml", "model", "demos")
#: The block a command-line reader puts at the end of ``swcraft.yaml`` before the first import.
ANSWERS = EXCHANGE / "import-answers.yaml"
#: The AI's saved proposals, one file per document, named as SWCraft's store names them.
PROPOSALS = EXCHANGE / "proposals"
PROPOSALS_GLOB = "*.proposals.json"
#: The person's decisions on them: requirement id -> the target and the reason.
DECISIONS = EXCHANGE / "decisions.json"
#: SWCraft's store of proposals and approvals, beside ``swcraft.yaml``.
LINKS_STORE = "requirement-links"
#: The linked requirement delivery 1.1 changes.
CHANGED = "SWR-THP-003"
#: The three states: name -> the delivery its site shows.
STATES = {"1.0": "1.0", "1.1-unconfirmed": "1.1", "1.1-confirmed": "1.1"}
#: The site of delivery 1.0 before any handover: built without ``team/swcraft/needs.json``, which
#: the team's ``conf.py`` then leaves out, so it shows the requirements and no architecture link.
ORIGINAL = "1.0-original"
ORIGINAL_DELIVERY = "1.0"
#: Every site folder this script writes: the three states' and the original.
SITES = (*STATES, ORIGINAL)
#: One fixed build date for the sites (2026-01-01T00:00:00Z), as the kit's zip has one.
SOURCE_DATE_EPOCH = "1767225600"
#: The one part of a site page that differs between two builds of the same input.
RANDOM_ID_RE = re.compile(rb"SNCB-[0-9a-f]{8}")
#: Requirement id -> its approved links, each a ``target`` and a ``proposedBy``.
Links = dict[str, list[dict[str, Any]]]


class PrepareError(ToolchainError):
    """A step of this generator failed; the message is printed as it is."""


def read_json(path: Path, what: str) -> Any:
    """The JSON document at *path*; a missing or malformed file is a :class:`PrepareError` naming *what*."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise PrepareError(f"{what} could not be read: {error}") from None


def require_sphinx_build(sphinx_build: str) -> str:
    """The executable *sphinx-build* names, or a :class:`PrepareError` before any work starts."""
    found = shutil.which(sphinx_build)
    if found is None:
        raise PrepareError(f"--sphinx-build {sphinx_build} is not an executable")
    return found


def approved_links(project_root: Path = PROJECT_ROOT) -> Links:
    """Requirement id -> its links, each an approval's ``target`` (``None``: no element) and ``proposedBy``.

    A requirement has one link per group the AI's saved proposals put it in, as *Link Requirements*
    approves them. The person's decision, where ``decisions.json`` holds one, is the requirement's one
    link in place of all its proposals. ``proposedBy`` is the AI for an element it named.

    Raises:
        PrepareError: An unclear proposal has no decision, a decision names a requirement without a
            proposal, or a file cannot be read.
    """
    paths = sorted((project_root / PROPOSALS).glob(PROPOSALS_GLOB), key=lambda path: path.name)
    documents = [read_json(path, f"the proposals {path.name}") for path in paths]
    decisions = read_json(project_root / DECISIONS, "the decisions")
    named: dict[str, list[dict[str, Any] | None]] = {}
    unclear = set()
    try:
        decided = {need_id: decision["target"] for need_id, decision in decisions["decisions"].items()}
        for document in documents:
            for proposal in document["proposals"]:
                need_id = proposal["requirement"]
                if "unclear" in proposal:
                    unclear.add(need_id)
                entries = proposal["unclear"] if "unclear" in proposal else [proposal["group"]]
                named.setdefault(need_id, []).extend(entry["target"] for entry in entries)
    except (KeyError, TypeError, AttributeError) as error:
        raise PrepareError(f"the proposals or the decisions are not shaped as expected: {error!r}") from None
    if unnamed := sorted(set(decided) - set(named)):
        raise PrepareError(f"the decisions name {', '.join(unnamed)}, which no saved proposal names")
    if undecided := sorted(unclear - set(decided)):
        raise PrepareError(f"the AI left {', '.join(undecided)} unclear, and the decisions do not settle it")
    return {
        need_id: [
            {"target": target, "proposedBy": "ai" if target in proposed else "person"}
            for target in ([decided[need_id]] if need_id in decided else proposed)
        ]
        for need_id, proposed in named.items()
    }


def write_approvals(root: Path, view: dict[str, Any], links: Links, need_ids: Iterable[str]) -> None:
    """Approve the *links* of *need_ids* in the link store of the project at *root*.

    Each link gets one approval, at the version and fingerprint *view* shows for its requirement. A
    requirement's approvals replace its earlier ones; every other approval stays.

    Args:
        root: The project's folder.
        view: The document ``swcraft links view --format json`` prints for that project.
        links: The links, as :func:`approved_links` returns them.
        need_ids: The requirements to approve.

    Raises:
        PrepareError: *view* or *links* lacks one of *need_ids*.
    """
    shown = {requirement["id"]: requirement for requirement in view["requirements"]}
    approved: dict[str | None, dict[str, list[dict[str, Any]]]] = {}
    for need_id in need_ids:
        if need_id not in shown or need_id not in links:
            raise PrepareError(f"{need_id} cannot be approved: the link view or the approved links do not hold it")
        requirement = shown[need_id]
        approved.setdefault(requirement.get("document"), {})[need_id] = [
            {
                "requirement": need_id,
                "version": requirement["version"],
                "fingerprint": requirement["fingerprint"],
                **link,
            }
            for link in links[need_id]
        ]
    stems = {entry["document"]: entry["stem"] for entry in view["documents"]}
    store = root / LINKS_STORE
    store.mkdir(exist_ok=True)
    for document, approvals in approved.items():
        path = store / f"{stems[document]}.approvals.json"
        earlier = read_json(path, "the approvals")["approvals"] if path.is_file() else []
        kept = [approval for approval in earlier if approval["requirement"] not in approvals]
        content = {
            "kind": "requirement-link-approvals",
            "formatVersion": 1,
            "document": document,
            "approvals": [*kept, *(approval for of_one in approvals.values() for approval in of_one)],
        }
        path.write_text(json.dumps(content, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


class Stage:
    """A temporary copy of the project and the walkthrough's steps on it."""

    def __init__(self, root: Path, swcraft: str, project_root: Path) -> None:
        self.root = root
        self.swcraft_path = swcraft
        self.manifest = root / "swcraft.yaml"
        self.needs_path = root / "dist" / "needs.json"
        copy_project(project_root, root, COPIED, ignore=shutil.ignore_patterns("swcraft", SITES_NAME))

    def run(self, *args: str, expect: int = 0) -> subprocess.CompletedProcess[str]:
        """Run ``swcraft`` with *args* on the copy; an exit code other than *expect* is a :class:`PrepareError`."""
        what = f"swcraft {' '.join(args)}"
        completed = run_command([self.swcraft_path, *args, "--project", "swcraft.yaml"], what, cwd=self.root)
        if completed.returncode != expect:
            raise PrepareError(f"{what} exited {completed.returncode}:\n{completed.stdout}{completed.stderr}")
        return completed

    def answer(self) -> None:
        """Put the import's answers at the end of ``swcraft.yaml``."""
        with self.manifest.open("a", encoding="utf-8", newline="\n") as manifest:
            manifest.write((self.root / ANSWERS).read_text(encoding="utf-8"))

    def import_delivery(self, version: str, *extra: str, expect: int = 0) -> str:
        """Import delivery *version*; the report."""
        source = (EXCHANGE / "deliveries" / version / "needs.json").as_posix()
        return self.run("import", "requirements", "--source", source, *extra, expect=expect).stdout

    def propose(self) -> None:
        """Copy the AI's saved proposals into the link store."""
        store = self.root / LINKS_STORE
        store.mkdir(exist_ok=True)
        for path in (self.root / PROPOSALS).glob(PROPOSALS_GLOB):
            shutil.copyfile(path, store / path.name)

    def approve(self, links: Links, need_ids: Iterable[str]) -> None:
        """Approve the *links* of *need_ids*, as the requirements stand in the model now."""
        view = json.loads(self.run("links", "view", "--format", "json").stdout)
        write_approvals(self.root, view, links, need_ids)

    def apply(self) -> dict[str, int]:
        """Write the approved links into the model; the counts of the report's summary."""
        report = json.loads(self.run("links", "apply", "--format", "json").stdout)
        return report["summary"]

    def generate_needs(self) -> bytes:
        """Generate ``dist/needs.json``; its bytes."""
        self.run("generate", "needs")
        try:
            return self.needs_path.read_bytes()
        except OSError as error:
            raise PrepareError(f"generate needs wrote no dist/needs.json: {error}") from None


def expect_links(counts: dict[str, int], **expected: int) -> None:
    """Refuse an Apply whose counts *written*, *confirmed*, *stale* or *notWritten* are not *expected* (0 if unnamed)."""
    names = ("written", "confirmed", "stale", "notWritten")
    got = {name: counts[name] for name in names}
    if got != {name: expected.get(name, 0) for name in names}:
        raise PrepareError(f"links apply reported {got}, expected {expected} and nothing else")


def handover_needs(swcraft: str, links: Links, project_root: Path) -> dict[str, bytes]:
    """State name -> the ``dist/needs.json`` the walkthrough's steps produce at it."""
    states = {}
    with tempfile.TemporaryDirectory() as tmp:
        stage = Stage(Path(tmp), swcraft, project_root)
        stage.answer()
        stage.import_delivery("1.0")
        stage.propose()
        stage.approve(links, links)
        with_element = [link for of_one in links.values() for link in of_one if link["target"] is not None]
        expect_links(stage.apply(), written=len(with_element))
        states["1.0"] = stage.generate_needs()
        stage.import_delivery("1.1")
        states["1.1-unconfirmed"] = stage.generate_needs()
        stage.approve(links, [CHANGED])
        expect_links(stage.apply(), confirmed=len(links[CHANGED]))
        states["1.1-confirmed"] = stage.generate_needs()
    return states


def build_site(sphinx_build: str, version: str, needs: bytes | None, project_root: Path) -> dict[str, bytes]:
    """The team's site of *version* with *needs* handed over (``None``: nothing handed over): relative path -> bytes."""
    with tempfile.TemporaryDirectory() as tmp:
        team = Path(tmp) / "team"
        shutil.copytree(project_root / EXCHANGE / "team", team, ignore=shutil.ignore_patterns("swcraft", "__pycache__"))
        if needs is not None:
            (team / "swcraft").mkdir()
            (team / "swcraft" / "needs.json").write_bytes(needs)
        out = Path(tmp) / "html"
        environment = {**os.environ, "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH, "PYTHONHASHSEED": "0"}
        completed = run_command(
            [sphinx_build, "-W", "-q", "-c", str(team), "-D", f"version={version}", "-b", "html",
             "-d", str(Path(tmp) / "doctrees"), str(team / f"delivery-{version}"), str(out)],
            f"sphinx-build of delivery {version}", env=environment,
        )
        if completed.returncode != 0 or completed.stderr.strip():
            raise PrepareError(f"sphinx-build of delivery {version} failed:\n{completed.stdout}{completed.stderr}")
        files = {}
        for path in sorted(out.rglob("*"), key=lambda item: item.as_posix()):
            if path.is_file() and path.name not in SITE_REFUSED_NAMES:
                files[path.relative_to(out).as_posix()] = path.read_bytes()
        return files


def outputs(swcraft: str, sphinx_build: str | None, project_root: Path = PROJECT_ROOT) -> dict[str, bytes]:
    """Each output's path, relative to the scenario's folder, and its bytes: *project_root*'s exchange."""
    links = approved_links(project_root)
    files = {}
    for state, needs in handover_needs(swcraft, links, project_root).items():
        files[f"{SITES_NAME}/{state}.needs.json"] = needs
        if sphinx_build:
            for relative, data in build_site(sphinx_build, STATES[state], needs, project_root).items():
                files[f"{SITES_NAME}/{state}/{relative}"] = data
    if sphinx_build:
        for relative, data in build_site(sphinx_build, ORIGINAL_DELIVERY, None, project_root).items():
            files[f"{SITES_NAME}/{ORIGINAL}/{relative}"] = data
    return files


def committed(exchange_dir: Path, with_sites: bool) -> dict[str, bytes]:
    """The committed outputs this script owns: the needs files and, *with_sites*, the sites."""
    files = {}
    for state in STATES:
        needs = exchange_dir / SITES_NAME / f"{state}.needs.json"
        if needs.is_file():
            files[needs.relative_to(exchange_dir).as_posix()] = needs.read_bytes()
    for state in SITES:
        site = exchange_dir / SITES_NAME / state
        if with_sites and site.is_dir():
            for path in site.rglob("*"):
                if path.is_file() and path.name not in IGNORED_NAMES:
                    files[path.relative_to(exchange_dir).as_posix()] = path.read_bytes()
    return files


def comparable(name: str, data: bytes | None) -> bytes | None:
    """*data* as ``--check`` compares it: a site page with its random container ids masked."""
    if data is not None and name.startswith(f"{SITES_NAME}/") and name.endswith(".html"):
        return RANDOM_ID_RE.sub(b"SNCB-********", data)
    return data


def refuse_unbuilt_sites(produced: dict[str, bytes], present: dict[str, bytes]) -> None:
    """A needs file may change only with its site rebuilt: without the sites, refuse any change (a new one counts)."""
    changed = sorted(
        name
        for name in produced
        if name.startswith(f"{SITES_NAME}/") and name.endswith(".needs.json") and produced[name] != present.get(name)
    )
    if changed:
        raise PrepareError(
            f"{', '.join(changed)} would change, and the site built from each would be left stale: "
            "run again with --sphinx-build <venv>/bin/sphinx-build to rebuild the sites with them; nothing was written"
        )


def differing(produced: dict[str, bytes], present: dict[str, bytes]) -> list[str]:
    """The outputs ``--check`` reports: produced or committed, and not equal as compared."""
    return sorted(
        name
        for name in set(produced) | set(present)
        if comparable(name, produced.get(name)) != comparable(name, present.get(name))
    )


def write_files(files: dict[str, bytes], root: Path) -> None:
    """Each of *files* written under *root* at its relative path."""
    for relative, data in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def remove(path: Path) -> None:
    """*path* removed, a folder with everything in it."""
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def write_outputs(produced: dict[str, bytes], exchange_dir: Path, with_sites: bool) -> None:
    """Write *produced* under *exchange_dir* as one set: every output replaced, or none.

    Every output is first written into a staging folder beside them. Only then is each
    output this run owns -- the needs files and, *with_sites*, each site folder
    whole -- moved aside into the staging folder and its new copy moved into its place. A
    failure while staging leaves every committed output as it was; a failure while moving
    puts the outputs already moved back, so new sites are never left beside old needs files.
    If putting them back fails too, the staging folder is kept and the error names it.
    """
    if not with_sites:
        refuse_unbuilt_sites(produced, committed(exchange_dir, with_sites=False))
    site_prefixes = tuple(f"{SITES_NAME}/{state}/" for state in SITES)
    files = {name: data for name, data in produced.items() if not name.startswith(site_prefixes)}
    owned = sorted(files)
    if with_sites:
        files = dict(produced)
        owned = [f"{SITES_NAME}/{state}" for state in SITES] + owned
    try:
        exchange_dir.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(dir=exchange_dir, prefix=".staging-"))
    except OSError as error:
        raise PrepareError(f"writing the outputs failed: {error}") from None
    new, old = staging / "new", staging / "old"
    moved: list[tuple[str, bool]] = []
    try:
        write_files(files, new)
        for relative in owned:
            target = exchange_dir / relative
            had_old = target.exists()
            if had_old:
                (old / relative).parent.mkdir(parents=True, exist_ok=True)
                target.rename(old / relative)
            moved.append((relative, had_old))
            if (new / relative).exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                (new / relative).rename(target)
    except OSError as error:
        try:
            for relative, had_old in reversed(moved):
                target = exchange_dir / relative
                if target.exists():
                    remove(target)
                if had_old:
                    (old / relative).rename(target)
        except OSError as restore_error:
            raise PrepareError(
                f"writing the outputs failed: {error}; putting the previous outputs back failed too: "
                f"{restore_error}; they are kept in {staging.relative_to(exchange_dir).as_posix()}/old"
            ) from None
        try:
            shutil.rmtree(staging)
        except OSError:
            pass  # the outputs are restored; the first error is the one to report
        raise PrepareError(f"writing the outputs failed, the previous outputs are kept: {error}") from None
    try:
        shutil.rmtree(staging)
    except OSError as error:
        raise PrepareError(
            f"the outputs are written, but removing {staging.relative_to(exchange_dir).as_posix()} failed: {error}"
        ) from None


def main(
    argv: list[str] | None = None,
    *,
    produce: Callable[[str, str | None, Path], dict[str, bytes]] = outputs,
    exchange_dir: Path = EXCHANGE_DIR,
    project_root: Path = PROJECT_ROOT,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare the committed files, write nothing")
    parser.add_argument("--sphinx-build", help="the team's sphinx-build: also build (or check) the four sites")
    args = parser.parse_args(argv)
    with_sites = bool(args.sphinx_build)

    def produce_after_the_checks(swcraft: str) -> dict[str, bytes]:
        # The pin is checked first (run_generator); a missing sphinx-build is refused before any work.
        sphinx_build = require_sphinx_build(args.sphinx_build) if with_sites else None
        return produce(swcraft, sphinx_build, project_root)

    return run_generator(
        project_root=project_root,
        output_dir=exchange_dir,
        outputs="the prepared files",
        check=args.check,
        produce=produce_after_the_checks,
        differing=lambda produced: differing(produced, committed(exchange_dir, with_sites)),
        write=lambda produced: write_outputs(produced, exchange_dir, with_sites),
    )


if __name__ == "__main__":
    sys.exit(main())
