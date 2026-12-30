"""Write the requirements' authors' sources for deliveries 1.0 and 1.1 from one table.

The showcase's requirements exchange (``demos/requirements-exchange.md``) starts from
synthetic requirements' authors: a Sphinx-Needs project under
``demos/requirements-exchange/team/`` that writes in its own vocabulary (the need
types ``swreq``, ``sgoal`` and ``test``, the fields ``safety``, ``rev`` and
``document``, the link ``parent``) and delivers its requirements as the
``needs.json`` its build writes. This script writes the team's two sources,
``team/delivery-1.0/index.rst`` and ``team/delivery-1.1/index.rst``; the deliveries
under ``demos/requirements-exchange/deliveries/`` are what ``sphinx-build -b needs``
wrote from them, committed byte for byte (the walkthrough says how).

Delivery 1.0 holds 53 requirements -- 46 software requirements, 42 of them in four
documents and 4 without one, and the brake thermal protection feature's seven
external requirements as the model holds them -- and two test cases. Delivery 1.1
is 1.0 with ``SWR-THP-003``'s derating threshold raised (revision 2) and
``SWR-BRK-011`` withdrawn. Everything is synthetic, derived from no real project,
and no id holds ``.``.

Stdlib only and deterministic: UTF-8, LF. ``--check`` writes nothing and exits 1
when a committed source differs from what this script would write. This is
maintainer tooling and is not a kit member.

Usage::

    python scripts/generate_requirements_deliveries.py           # write both sources
    python scripts/generate_requirements_deliveries.py --check   # compare, write nothing
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEAM_DIR = PROJECT_ROOT / "demos" / "requirements-exchange" / "team"
SOURCE_NAME = "index.rst"
VERSIONS = ("1.0", "1.1")

#: The software requirements, per document: (id prefix, [(title, text), ...]),
#: numbered from 001 in this order.
DOCUMENTS = {
    "SRS Brake Control": ("BRK", [
        ("Cycle of the brake request", "The brake request shall be computed and output every 50 ms."),
        ("Braking in the protective state",
         "While the thermal protection permits protective action only, the brake control shall not request any "
         "other brake action."),
        ("Temperature input of the brake control",
         "The brake control shall use the temperature measured at the rear brake as its temperature input."),
        ("Cycle of the temperature measurement",
         "The current temperature of the front brake and of the rear brake shall be made available every 50 ms."),
        ("Temperatures of the individual wheels",
         "In addition to the brake disc temperature, the temperature measurement shall output a separate brake "
         "temperature for each of the four wheels."),
        ("Same measurement software for front and rear",
         "The software that measures the brake temperature shall be usable without modification for both the front "
         "and the rear brake."),
        ("No termination of measurement and control",
         "The software for measuring the brake temperature and the software for computing the brake request shall "
         "not be terminated or restarted while the control unit is in operation."),
        ("Working memory of the brake control", "The brake control software shall not use more than 3072 bytes of RAM."),
        ("Safety classification of the disc temperature",
         "Wherever the brake disc temperature is exchanged between software components, the signal shall be "
         "classified as ASIL B."),
        ("Start value of the brake temperature",
         "Until the first measured value is available, a defined start value shall be used for the brake "
         "temperature."),
        ("Activation of the brake lights",
         "The brake lights shall be switched on no later than 100 ms after the start of a braking action."),
        ("Format of the brake request", "The brake control shall output the brake request as an unsigned 16-bit value."),
    ]),
    "SRS Thermal Protection": ("THP", [
        ("Cycle of the thermal evaluation", "The thermal protection shall evaluate the brake temperature every 50 ms."),
        ("Permitted brake action at start-up",
         "At start-up, the permitted brake action shall be set to a defined value before the first cyclic "
         "evaluation."),
        ("Reduction of the permitted brake action",
         "When the brake temperature exceeds 600 degC, the thermal protection shall reduce the permitted brake "
         "action."),
        ("Missing brake temperature",
         "If no new brake temperature has been received for more than 150 ms, the thermal protection shall use a "
         "substitute value instead of the last value received."),
        ("Brake temperature outside the valid range",
         "A received brake temperature outside the valid range shall be limited to the nearest limit of that "
         "range."),
        ("Protected reception of the brake temperature",
         "The thermal protection shall receive the brake disc temperature with end-to-end protection."),
        ("Safety level of the thermal protection", "The software of the thermal protection shall be developed in accordance with ASIL B."),
        ("Execution time of the evaluation",
         "One evaluation of the thermal protection shall take no longer than 3.5 ms in the worst case."),
        ("Plausibility of the vehicle operating state",
         "The thermal protection shall check the received vehicle operating state for plausibility against the "
         "brake request."),
        ("Consistency of the derating state",
         "The initialization and the cyclic evaluation of the thermal protection shall never access the shared "
         "derating state at the same time."),
        ("Content of the thermal status",
         "The thermal status shall report the thermal protection state together with the brake temperature on "
         "which that state was decided."),
        ("Filtering of the brake temperature",
         "The brake temperature shall be filtered before it is compared with the derating thresholds."),
    ]),
    "SRS Diagnostics": ("DIA", [
        ("Buffering of thermal protection events",
         "The diagnostics shall be able to buffer at least four received thermal protection events until they are "
         "processed."),
        ("Processing on reception of an event",
         "The reception of a thermal protection event shall trigger its processing in the diagnostics."),
        ("No event processing in sleep mode", "Thermal protection events shall not be processed while the control unit is in sleep mode."),
        ("Storing without waiting",
         "After starting to store a snapshot in non-volatile memory, the event processing shall continue without "
         "waiting for the write operation to finish."),
        ("Result of storing a snapshot",
         "When the write operation for a snapshot has ended, it shall be recorded whether the snapshot was stored."),
        ("Content of a diagnostic snapshot",
         "A snapshot returned by the diagnostic service shall contain the number of samples, the brake "
         "temperatures of the four wheels and the counter value at the time it was taken."),
        ("Simultaneous snapshot requests", "A request for a snapshot shall be served even if an earlier request is still being processed."),
        ("Common thermal states",
         "The thermal protection and the diagnostics shall both distinguish exactly the thermal states normal, "
         "derated and protective."),
        ("Termination of the diagnostics",
         "It shall be possible to terminate the diagnostic software while the rest of the software continues to "
         "run."),
        ("Recorded state before the first event",
         "As long as no thermal protection event has occurred since start-up, the diagnostics shall hold normal as "
         "the last thermal state."),
    ]),
    "SRS Driver Information": ("DRV", [
        ("Cycle of the vehicle state", "The vehicle operating state and the vehicle speed shall be updated every 100 ms."),
        ("Range and resolution of the vehicle speed",
         "The vehicle speed shall be output in the range from 0 to 300 km/h with a resolution of 0.01 km/h."),
        ("Vehicle operating states",
         "The software shall distinguish whether the vehicle is switched off, powered and stationary, or being "
         "driven."),
        ("Refresh of the thermal display", "The thermal status shown to the driver shall be refreshed every 100 ms."),
        ("Age of the displayed brake temperature", "The brake temperature shown to the driver shall not be older than 200 ms."),
        ("Source of the distance travelled",
         "The instrument cluster shall take the distance travelled from the odometer signal of the platform."),
        ("Thermal status before the first reception",
         "Until it has received a thermal status for the first time, the instrument cluster shall assume the "
         "normal state and a brake temperature of 20 degC."),
        ("Snapshot at each display update",
         "At each update of the thermal display, the latest brake temperature snapshot shall be requested from the "
         "diagnostics."),
    ]),
}

#: The software requirements in no document, numbered SWR-GEN-001 on.
WITHOUT_DOCUMENT = [
    ("Authenticity of software updates",
     "A software update shall be installed only if its digital signature has been verified successfully."),
    ("Order within the brake cycle",
     "In every 50 ms cycle, the brake temperatures shall be measured first, then the thermal protection shall "
     "be evaluated, and then the brake request shall be computed."),
    ("Restart of vehicle state and display",
     "The vehicle state software and the instrument cluster software shall each support being terminated and "
     "restarted while the control unit is in operation."),
    ("Working memory of diagnostics and display",
     "The diagnostic software and the instrument cluster software shall each use no more than 1536 bytes of "
     "RAM."),
]

#: The brake thermal protection feature's seven external requirements, exactly as
#: the model holds them (title, description, document, revision, ASIL, parent);
#: the team delivered them before, at 0.9.
FEATURE = [
    {
        "id": "REQ_SHOWCASE_BASELINE_001", "type": "swreq",
        "title": "Provide typed context signals",
        "content": "The architecture provides typed context signals for the showcase.",
        "document": "BL-SHOWCASE-001", "rev": "3",
    },
    {
        "id": "REQ_SHOWCASE_BASELINE_002", "type": "swreq",
        "title": "Provide diagnostic and display endpoints",
        "content": "The architecture provides diagnostic and display endpoints for the showcase.",
        "document": "BL-SHOWCASE-001", "rev": "2",
    },
    {
        "id": "REQ_SHOWCASE_FEATURE_001", "type": "swreq",
        "title": "Brake thermal protection evaluates and publishes",
        "content": (
            "The brake thermal protection evaluates the brake temperature and publishes the permitted brake "
            "action, its status and its events."
        ),
        "rev": "5",
    },
    {
        "id": "REQ_BTP_SAFETY_GOAL", "type": "sgoal",
        "title": "Prevent brake fade from thermal overload",
        "content": (
            "Safety goal: the brake system shall not lose braking capability because the brakes overheat. "
            "Decomposed into REQ_BTP_DECOMP_MAIN and REQ_BTP_DECOMP_MONITOR, each ASIL B(D). Illustrative."
        ),
        "rev": "4", "safety": "D", "parent": "HAZ_BTP_BRAKE_FADE",
    },
    {
        "id": "REQ_BTP_DECOMP_MAIN", "type": "swreq",
        "title": "Main channel measures the temperature and applies the brake request",
        "content": "The main channel shall measure the brake temperature and shall apply only the permitted brake action.",
        "rev": "2", "safety": "B(D)", "parent": "REQ_BTP_SAFETY_GOAL",
    },
    {
        "id": "REQ_BTP_DECOMP_MONITOR", "type": "swreq",
        "title": "Monitor channel limits the permitted brake action",
        "content": "The monitor channel shall reduce the permitted brake action when the brake temperature rises.",
        "rev": "2", "safety": "B(D)", "parent": "REQ_BTP_SAFETY_GOAL",
    },
    {
        "id": "REQ_BTP_DIAGNOSTICS", "type": "swreq",
        "title": "Record thermal protection events",
        "content": (
            "The diagnostics shall record every thermal protection event and shall store a snapshot in "
            "non-volatile memory."
        ),
        "rev": "1", "safety": "A",
    },
]

#: The team's own test cases: a need type the architect answers *not imported*.
TESTS = [
    {
        "id": "TC-BRK-001", "type": "test", "title": "Brake request processing test",
        "content": "Apply a brake request and check that it is processed within one control cycle.",
        "rev": "1",
    },
    {
        "id": "TC-THP-001", "type": "test", "title": "Fade derating test",
        "content": "Heat the brake above the derating threshold and check that the permitted brake action is reduced.",
        "rev": "1",
    },
]

#: Each later delivery against 1.0: the changed requirements' fields, and the withdrawn ones.
CHANGES: dict[str, tuple[dict[str, dict[str, str]], tuple[str, ...]]] = {
    "1.1": (
        {
            "SWR-THP-003": {
                "content": "When the brake temperature exceeds 650 degC, the thermal protection shall reduce the permitted brake action.",
                "rev": "2",
            },
        },
        ("SWR-BRK-011",),
    ),
}

#: The section a need without a document is written under, and the test cases' section.
NO_DOCUMENT_SECTION = "Requirements without a document"
TESTS_SECTION = "Test cases"


def software_requirements() -> list[dict[str, str]]:
    """The 46 software requirements of delivery 1.0, in document order."""
    needs = []
    for document, (prefix, items) in DOCUMENTS.items():
        for number, (title, content) in enumerate(items, 1):
            needs.append({
                "id": f"SWR-{prefix}-{number:03d}", "type": "swreq", "title": title, "content": content,
                "document": document, "rev": "1",
            })
    for number, (title, content) in enumerate(WITHOUT_DOCUMENT, 1):
        needs.append({"id": f"SWR-GEN-{number:03d}", "type": "swreq", "title": title, "content": content, "rev": "1"})
    return needs


def delivery(version: str) -> list[dict[str, str]]:
    """Every need of one delivery, in source order: the requirements, then the test cases.

    Each need is a dict of ``id``, ``type``, ``title``, ``content``, ``rev`` and, where
    it has one, ``document``, ``safety`` and ``parent``.
    """
    if version not in VERSIONS:
        raise ValueError(f"no delivery {version!r}; the deliveries are {', '.join(VERSIONS)}")
    needs = [dict(need) for need in software_requirements() + FEATURE + TESTS]
    changed, withdrawn = CHANGES.get(version, ({}, ()))
    needs = [need for need in needs if need["id"] not in withdrawn]
    for need in needs:
        need.update(changed.get(need["id"], {}))
    return needs


def heading(text: str, underline: str) -> list[str]:
    return [text, underline * len(text), ""]


def directive(need: dict[str, str]) -> list[str]:
    lines = [f".. {need['type']}:: {need['title']}", f"   :id: {need['id']}", "   :status: approved"]
    for option in ("document", "rev", "safety", "parent"):
        if option in need:
            lines.append(f"   :{option}: {need[option]}")
    return lines + ["", f"   {need['content']}", ""]


def source(version: str) -> str:
    """The team's ``index.rst`` of one delivery."""
    lines = [
        ".. Written by scripts/generate_requirements_deliveries.py; edit the table there, not this file.",
        "",
        *heading(f"Vehicle control software requirements, delivery {version}", "="),
        "The software requirements for the vehicle control architecture.",
        "Synthetic, derived from no real project.",
        "",
    ]
    sections: dict[str, list[dict[str, str]]] = {}
    for need in delivery(version):
        if need["type"] == "test":
            section = TESTS_SECTION
        else:
            section = need.get("document", NO_DOCUMENT_SECTION)
        sections.setdefault(section, []).append(need)
    order = [s for s in sections if s not in (NO_DOCUMENT_SECTION, TESTS_SECTION)]
    order += [s for s in (NO_DOCUMENT_SECTION, TESTS_SECTION) if s in sections]
    for section in order:
        lines += heading(section, "-")
        for need in sections[section]:
            lines += directive(need)
    # The architect's own requirements, once the architecture is handed over: conf.py sets the
    # ``swcraft`` tag when swcraft/needs.json is there, so a delivery built without it shows the
    # team's requirements alone. The architecture's elements are not listed: each is already
    # shown, and opens, under *satisfied by* of the requirement it satisfies.
    lines += [".. only:: swcraft", ""]
    lines += [f"   {line}" if line else "" for line in heading("Architecture requirements (SWCraft)", "-")]
    lines += [
        "   .. needtable::",
        '      :filter: is_external and type in ["arch_req", "arch_spec"]',
        '      :columns: id, title, derived_from as "Derived from", satisfies_back as "Satisfied by", satisfies_unconfirmed_back as "Satisfied by (unconfirmed)"',
        "      :style: table",
    ]
    return "\n".join(lines) + "\n"


def outputs() -> dict[str, str]:
    """Each source's path, relative to the team's folder, and its text."""
    return {f"delivery-{version}/{SOURCE_NAME}": source(version) for version in VERSIONS}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare the committed sources, write nothing")
    args = parser.parse_args(argv)
    differing = []
    for relative, text in outputs().items():
        path = TEAM_DIR / relative
        if args.check:
            # Bytes, not text: reading text would turn a CRLF file into the LF one written.
            if not path.is_file() or path.read_bytes() != text.encode("utf-8"):
                differing.append(relative)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
            shown = path.relative_to(PROJECT_ROOT) if path.is_relative_to(PROJECT_ROOT) else path
            print(f"wrote {shown.as_posix()}")
    if differing:
        print(f"differs from the generator's output: {', '.join(differing)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
