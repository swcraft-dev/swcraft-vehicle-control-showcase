# A tour of the model

The [README](../../README.md) says in two minutes what this project is. This page is the long
version: what the model holds and why, what each demonstration shows, how the project is built and
checked, and how the demo is released. Paths on this page are from the repository's root.

## The storefront

The model on `main` is the **storefront**: one coherent vehicle-control story that uses every kind
and every field of the model contract of the SWCraft release it is pinned to, **SWCraft 0.27.0**
(model contract `12.13.0`). Enumeration values and rules are not coverage targets: not
every value of an enumeration is used, and a valid model breaks no rule — showing a rule is what
the rejected changes below are for.

## What the model shows

76 elements in the fifteen layers of contract `12.13.0`. Brake Thermal
Protection is the feature, committed, inside a three-level vehicle: `VehicleControl` holds
`Chassis`, which holds `BrakeSubsystem`, with boundary ports and delegations on the two nested
compositions; the root holds the connectors between its members. Seven components — six
application components and the platform's `NvM`, a stub for a platform file this project does not
have; the brake temperature sensor is placed twice, once inside the brake subsystem and once on
the chassis, so the 50 ms task and the two brake sequences name each occurrence by its path
(`instance:`) rather than by its type; ten interfaces — sender-receiver, a client-server
diagnostic service served through an operation event, and three platform interface stubs; nine
connectors. The data types fill the
seven data description layers: an application type with its unit, conversion and range, written
inline and by reference to a unit, a compu method and a data constraint, an enumeration, a record
and an array, the implementation types they map to — one platform implementation type,
`PlatformCounter16`, is a stub in the same way — two base types and one mapping set.
Ten requirements of the feature itself, each with a `version` and a `source`, among them an ASIL D safety goal
decomposed into two requirements written `B(D)` that name it in `derived_from` — the independence such a
decomposition assumes is not modelled: both channels run in `Task_50ms` on `Core1`, and the monitor
channel reads the main channel's brake temperature — and three design
constraints the architecture states and its own numbers meet — each core within its load budget,
the brake temperature's range and resolution, the ASIL B context both channels run in; the trace
links live in the elements that satisfy a requirement — in a component, one of its ports or one of
its runnables, and, allocating no level, in the composition holding both channels, the interfaces
carrying the temperature or the storage, the tasks and the hardware — as
`satisfies: [<id>@<version>]`; a processor with two cores and a partition on
each — `P_Brake`, ASIL B and declared `trusted`, on the core qualified to D, and `P_Vehicle`,
ASIL A with a coexistence argument for its QM member, on the core qualified to A — the 50 ms
task in `P_Brake` and two 100 ms tasks in `P_Vehicle`: `Task_100ms` running
mixed-criticality work with a coexistence argument of its own, and `Task_100ms_Low`, lower in
priority and still empty, so a runnable can move to another task without leaving its partition;
each task with an execution-time
budget and the thermal evaluation with a budget of its own, which the ARXML carries; three
sequence diagrams, the two
brake ones with a lifeline per sensor occurrence. Inside `BrakeThermalProtection` the start-up and
the 50 ms evaluation share two inter-runnable variables — `FilteredBrakeTemperature`, implicit, on
the application type, with its `init` and read-only calibration access, and `DerateStepCount`,
explicit, on `uint16` — and the evaluation runs inside the exclusive area `ThermalState`, which the
start-up may enter. `DiagnosticManager`'s `ProcessDiagnosticEvent` is also started by each arrival
of a thermal protection event, a data event beside its 100 ms poll, and keeps the last one in the
variable `LastThermalEvent`, which `ServeSnapshot` reads. The build writes ARXML that validates against the AUTOSAR 4.3.0
schema where the licensed schema is present, eleven views, the needs file
`dist/needs.json` and the traceability page `dist/trace.html`. The needs file holds the architecture
requirements and the elements that satisfy a requirement, each with the path of its file, as the
Sphinx-Needs build of the requirements' authors reads them.
Exported on its own with `swcraft generate arxml --component`, each of `BrakeController`,
`BrakeTemperatureSensor`, `BrakeThermalProtection` and `VehicleStateManager` gives an XSD-valid
file, while `DiagnosticManager` and `InstrumentCluster` are refused by design: their closures reach
the platform stubs — definitions the project declares but does not own — that a file exported on
its own could not contain. `swcraft metrics --project swcraft.yaml` reports what state the
architecture is in and where it is heading — on this model one hub, `BrakeThermalProtection` — with
no overall score; it is no gate.

## What SWCraft 0.27.0 changes for the project

- **The import asks, and keeps the answers.** *Model → Import Requirements* opens a form: it asks
  once what the types and fields of a delivery mean, says what the import would change, and writes
  nothing before **Import**. The answers are kept in `swcraft.yaml`, under `requirements_import`, and
  the next delivery is read with them. On the command line `swcraft import requirements` stops with
  exit code 3 while a question is open and prints the lines to add; the project carries them ready to
  paste, `demos/requirements-exchange/import-answers.yaml`. There is no mapping file any more.
- **An AI assistant proposes links, a person approves them.** *Model → Link Requirements* goes
  through the requirements document by document. The assistant set up in the project proposes the
  component, port or runnable each requirement belongs to; a person approves a proposal, chooses
  another element or none; and the approved links reach the model only with **Write** under their
  preview, or with `swcraft links apply`. Proposals and approvals are kept in `requirement-links/`,
  which git ignores. This replaces the earlier search for links with its settings and its record of
  decisions.
- **The build draws a traceability page.** `swcraft generate trace` writes `dist/trace.html` from the
  model alone: which requirements are linked, which links must be confirmed again, which requirements
  have no link. *Model → Traceability* shows it in a tab. The panel's **Build** has seven steps with
  it, and `moon.yml` has the task `generate-trace`. The page checks nothing; `swcraft validate` is
  the gate.
- **The model says how a requirement was delivered.** Contract `12.13.0` adds two fields to a
  requirement, and the authors' seven requirements carry both: `delivered`, the type and the status as
  the delivery spelled them, and `import_source`, the source they came from.
- **What the model builds is unchanged.** The ARXML, the four component exports, the diagrams,
  `dist/needs.json` and the test tables' CSVs are the same bytes as the released 0.26.0's, and
  `check-model` prints the same 4 warnings by design.
- **The clients' files know the new tool.** Copilot's agent profile and Kiro's steering name
  `propose_links` and the traceability page and list the two fields. They are taken from a fresh
  0.27.0 scaffold, as *SWCraft: Onboard Project* writes them.

Since SWCraft 0.26.0 a large change comes as a plan: SWCraft refuses a change that names more than 10
elements or states more than 30 operations until you have approved a plan for it in the review tab;
then each item of the plan comes to the tab on its own. Chat step 4 proposes one operation on one
element, so no plan is shown.

## Every element keeps its AUTOSAR UUID

Since SWCraft 0.25.0 every element keeps its AUTOSAR `UUID`, so a tool that recognises an element by
its UUID still recognises it after a rename and a re-export. Contract `12.13.0` gives 44 kinds a
`uuid` field: the 42 SWCraft writes as ARXML elements, and a task and each entry of its list of
runnables, which are the model's own identities and are not written as ARXML:

- **The model holds its UUIDs.** One `swcraft uuid assign --project swcraft.yaml` gave 165 UUIDs to
  49 elements and their members and added only `uuid` lines. Without them `check-model` warns
  `identity.missing-uuid` once per element, and `--warnings-as-errors` refuses the model; with them
  it prints the 4 warnings by design again. `swcraft uuid renew` repairs a UUID held twice; this model
  holds none twice. The three tasks and their eight entries hold one each too, given when the test
  tables were grouped by UUID, so the model now holds 176 `uuid` lines in 52 files.
- **The ARXML carries them.** The build writes each element's `UUID` attribute, 163 of them: the
  platform's `NvM` stub and its port hold the other two and are written as no element. With the
  attributes taken out, the ARXML and the four component exports are the same bytes as 0.24.0's.
  The interface and type stubs, `INvStorage` among them, carry no UUID, so chat step 4's change to
  `INvStorage` shows no `uuid` line.
- **`dist/needs.json` names an element by its UUID.** A need of a component, port, runnable,
  interface or composition that holds a UUID is `SWC-<uuid>`, `PORT-<uuid>`, … with a `uuid` field;
  18 of the 30 needs. The `conf.py` of the requirements' Sphinx project declares `uuid`,
  and its site shows the UUID-form ids, so its links hold after a rename
  (`demos/requirements-exchange.md`).
- **The test tables are `schema_version` `3.0.0`**: two grouped tables, `components.csv` (each
  component type, then its runnables) and `scheduling.csv` (each task, then its entries), with
  `row_uuid` after `row_id`, the UUID of the one element the row stands for. An annotation joins its
  row by `row_uuid`, so the test team's verdicts on the renamed runnable and on its entry are kept and
  flagged `stale`, with no orphan (`demos/test-tables.md`).
- **A `true` or `false` in a number field is refused.** The model holds none, and `check-model`
  reported none before the UUIDs were assigned.
- **The clients' files list the `uuid` field.** Copilot's agent profile and Kiro's steering list it
  on those 44 kinds; requirements, sequences and hardware have none.

## The model guard and the `.env`

Since SWCraft 0.24.0 two things around the model hold:

- **The model guard refuses a path that names the model.** A path that holds the model folder's
  name as one of its parts (`notes/model/x.md`) or ends like a model file
  (`elsewhere/interfaces/INvStorage.yaml`, while `model/interfaces/INvStorage.yaml` exists) is
  denied for the paths each client's guard judges — Copilot's reads and searches, Kiro's file
  tools — as a direct reach into `model/` already was; `tests/test_chat_scenario.py` holds both
  rules under both guards.
- **A `.env` is read from the project only**: from the folder `swcraft` runs in and each folder
  above it up to the one holding `swcraft.yaml`. The install page's `.env`, beside `swcraft.yaml`,
  is in that place.

## Calls without waiting, and copies

Since SWCraft 0.23.0 (contract `12.7.0`) a runnable can work
on copies and call without waiting, and the model uses each form where the story needs it. `DiagnosticManager`'s
`ProcessDiagnosticEvent` starts the snapshot write to the platform's non-volatile storage
**asynchronously** (`Call_StoreSnapshot`, `asynchronous: true`, a `timeout`) and goes on; a new
runnable, `ConfirmSnapshotStored`, is started by the **call-returned** event of that write
(`ASRT_SnapshotStored`, its result at `Result_StoreSnapshot`), runs in `Task_100ms` right after it
and is a step of the `thermal_status_display` sequence. `ProcessDiagnosticEvent` also fetches the
storage's error status the other way the standard allows, an asynchronous call it **polls** itself
(`GetErrorStatus`, a second operation of `INvStorage`, its result at `Result_NvErrorStatus`).
`BrakeThermalProtection`'s 50 ms evaluation reads the brake request and the operating state
**implicitly** (`by: implicit`) — one consistent pair of inputs per run — and writes the permitted
brake action implicitly, published once at the end; the brake temperature stays `by: value`,
because its port asks for an update flag, which an implicit read cannot have. Two of the rejected
changes below show the two implicit reads the rules refuse.

## Safety levels are illustrative

The ASIL levels, the measures and the coexistence text are illustrative declarations that exercise
SWCraft's checks. They are not a safety concept. A few declarations exist to show a field rather
than to model the function — `is_service` on two interfaces between application components, for
one; `docs/briefs/FB-SHOWCASE-001-brake-thermal-protection.md` § 5 names them.

## The coverage gate

`tests/test_model_coverage.py` reads the model contract of the **installed**
SWCraft and fails when a kind or a field of it is absent from the model, or when the model carries a
key that contract does not declare. On SWCraft 0.27.0 the model carries 67 of 67 kinds and 405 of
405 fields, with no undeclared key, and passes `swcraft check-model` with no error and **exactly 4
warnings, by design**: `HAZ_BTP_BRAKE_FADE` is a stub, the placeholder the requirements import
writes for a parent it does not have — here the hazard the safety goal derives from — and every
stub is a warning; and three are one stale case:
`REQ_BTP_TEMPERATURE_RANGE` is at version 2 while its three interfaces still name version 1, the stale case: each of those links needs confirmation, a warning of its own. `check-model --warnings-as-errors` therefore
fails on exactly that set, and the gate asserts both, so that an unexpected warning still fails it.
The model holds 11 requirements: seven the requirements' authors delivered, among them the safety goal and
its two halves, the architect's three design constraints, and the stub. The authors' requirements carry the provenance an imported delivery
gives them: a `revision` each, the type and the status they were delivered with (`delivered`), the
source they came from (`import_source`), the delivery that holds them as their `baseline`, which is
`0.9`, the authors' earlier delivery (below), and the two baseline requirements their document
(`BL-SHOWCASE-001`). This state is written into the model, not imported in the walkthrough; like the
rest of the model, the values are synthetic.

## The rejected changes

`demos/` holds nine small edits, each breaking exactly one SWCraft rule —
an incompatible connector, a component below its requirement's level, a consumer without a measure,
a partition on an unqualified core, a period that is not a multiple of its task's, a RAM budget overrun,
an unmapped enumeration, an implicit read of a queued event and an implicit read of a value whose port
asks for an update flag. `demos/README.md` says how to apply and undo each one;
`tests/test_rejected_changes.py` checks that each is refused by exactly its rule.

## The requirements exchange

`demos/requirements-exchange.md` follows requirements from their authors
into the architecture and back. The authors keep their software requirements in a Sphinx-Needs
project (`demos/requirements-exchange/team/`), synthetic brake requirements written against this
model's own element names and derived from no real project, and hand the architect a delivery, a
`needs.json`. Delivery 1.0 holds 53 requirements: the seven the model already holds and 46 new software
requirements, 42 in four documents (*SRS Brake Control*, *SRS Thermal Protection*, *SRS
Diagnostics*, *SRS Driver Information*) and four with none.

- **Import.** *Model → Import Requirements* asks what the delivery's types and fields mean and keeps
  the answers in `swcraft.yaml`. `check-model` then prints 50 warnings: the 4 by design and one for
  each new requirement, which nothing satisfies yet.
- **Link.** An AI assistant proposes, a person decides in *Link Requirements*, and **Write** puts the
  approved links into the model. The project carries the answers of one real run of an assistant
  (`demos/requirements-exchange/proposals/`), so the walkthrough also runs without an assistant. The
  assistant leaves open what a text does not settle, and it may name only components, ports and
  runnables; the person's four decisions on that stand, with a reason each, in `decisions.json`. 44 of
  the 46 are linked in the end, five of them to two elements, and `check-model` prints 6 warnings.
- **Build.** The traceability page shows what is linked, and `dist/needs.json` goes to the authors,
  whose Sphinx site shows the architecture beside the requirements, each architecture need linking to
  its file in VS Code (a `vscode://` link SWCraft's extension opens). The site comes ready-made in
  three states under `demos/requirements-exchange/sites/`.
- **The next delivery.** Delivery 1.1 changes one linked requirement and drops another requirement. The
  link turns unconfirmed on both sides until the architect confirms it in *Link Requirements*.

`demos/requirements-exchange/answer-key.json` names, for each software requirement, the element
obliged to fulfil it. It was written together with the texts, from the model, and an independent
reader checked it. For one requirement the text leaves the element open, and for two there is none. It
is a reference to look things up in, not the walkthrough's script.

The page says how to start over. None of the exchange is committed in the
model: `tests/test_requirements_exchange.py` holds the shipped state, walks the page on the command
line on a temporary copy, and holds each ready-made site's needs file to the walk's;
`scripts/generate_requirements_prepared.py` writes the needs files and the sites. Building the site
yourself needs Python 3.11 or later and `pip` access to PyPI for Sphinx; the project itself still
installs nothing.

## Diagrams in VS Code

*Model → Diagrams* opens the eleven views in a tab of VS Code, where a
Ctrl+click on a drawn element opens its model file at its line and *Show in Diagram* leads back;
`demos/README.md` walks it on `ConfirmSnapshotStored` in `thermal_status_display`, and
`tests/test_diagram_navigation.py` holds the marks the tab reads on the generated pages.

## Test tables

`swcraft generate test-tables` writes what a test team verifies — the components,
where each one runs, each runnable's task, period and budget — as CSV tables, and joins the team's
own columns to them by row. A synthetic test team's review of last week's model is committed under
`demos/test-tables/annotations/` (written by `scripts/generate_test_annotations.py` from a copy of
the model with this week's two changes undone), so the *Test Tables* tab shows every review state —
accepted, one rejected with the team's comment, not reviewed and stale, and a renamed runnable keeps
its review, flagged stale, with no orphaned annotation.
`demos/test-tables.md` reads it; `tests/test_test_tables.py` holds every state.

## Chat with the model, in GitHub Copilot and in Kiro

The project carries both clients' files
as the pinned release's onboarding writes them, copied from a fresh
`swcraft init --integration moon --client copilot --client kiro` scaffold — Copilot's agent,
instructions and model guard under
`.github/`, Kiro's server settings, instructions and model guard under `.kiro/` — and
`demos/chat-with-the-model.md` runs one scenario in both: a question about how each runnable on
`INvStorage` gets its result, the impact of a change to `INvStorage`, a change proposed and rejected
in the SWCraft review tab, and each client's guard refusing a direct reach into `model/` (Copilot's
a read, Kiro's an edit). `tests/test_chat_scenario.py` holds the facts the page quotes from the
command line and both guards' decisions, and `tests/test_client_files.py` holds every client file
to a fresh scaffold of the pinned release. `WI-SHOWCASE-002`'s chat segments now point at that page.
Cross-platform verification (`WI-SHOWCASE-001` § 9) has not yet been run on a native Windows host.

## Documentation

- `docs/briefs/FB-SHOWCASE-001-brake-thermal-protection.md` — bounded feature brief and complexity
  budget for the synthetic from-scratch model.
- `docs/briefs/BL-SHOWCASE-001-synthetic-starting-model.md` — historical: the exact pre-feature model
  inventory and baseline acceptance contract of the five-component baseline the storefront replaced.
- `docs/guide/work-instructions/WI-SHOWCASE-001-cross-platform-project-setup-and-build.md` — controlled
  setup, build, and platform-verification procedure.
- `docs/guide/work-instructions/WI-SHOWCASE-002-vscode-copilot-demonstration.md` — the demonstration
  script in VS Code with Copilot and in Kiro, its chat segments pointing at the scenario pages.
- `demos/README.md` — the demonstrations' index; the diagrams in VS Code, from a drawn element to
  its model file and back; and the nine rejected changes: what each edit is, the rule it breaks,
  what the build says, and how to undo it.
- `demos/chat-with-the-model.md` — one chat scenario in GitHub Copilot and in Kiro: a question, an
  impact question, a change proposed and rejected in the review tab, and the model guard.
- `demos/test-tables.md` — the test tables in VS Code with a synthetic test team's annotations,
  every review state shown.
- `docs/guide/install-on-a-workstation.md` — the one page a colleague follows to install SWCraft and
  this demo on a Windows, macOS or Linux workstation from two zip files; `kit/README.md` and
  `scripts/build_colleague_kit.py` are how the demo's zip is produced.
- `demos/requirements-exchange.md` — the requirements exchange: a delivery imported,
  linked from an AI assistant's proposals that a person approves, published as `dist/needs.json` to
  the authors' Sphinx site, the next delivery's change confirmed on both sides, and how to start over.
- `demos/requirements-exchange-presentation.md` — the requirements exchange told to an audience in
  twelve slides (*Links added, requirements never changed*), the speaker
  notes as comments; `demos/build_public.py` renders it as the presenter's `demos/requirements-exchange-presentation.html` and the public
  `demos/requirements-exchange-presentation-public.md` and `.html`. The kit ships the public HTML
  only, linked from the exchange's page and the demos' index.

The open copy of this repository holds the project, its guide and its design records. The
migration evidence and the engineering plans are the maintainer's records in the work repository
and are not part of it; a record path that a design record under `docs/briefs/` cites names one of
them.

The project contains no customer data and makes no production-readiness, ASIL, AUTOSAR-toolchain,
or ISO 26262 qualification claim.

## Setup and build

**This project installs nothing.** The SWCraft toolchain is installed **once per machine** from
the workstation archive. Download `swcraft-0.27.0-<platform>.zip` (`linux-x64`, `windows-x64` or
`macos-arm64`) and its `SHA256SUMS-<platform>` from the Releases page of SWCraft's repository,
<https://github.com/swcraft-dev/swcraft/releases/tag/v0.27.0>, check the zip's SHA-256 against its
line in that file (`WI-SHOWCASE-001` § 8.3 has the commands), and unpack it. On macOS, clear the
quarantine flag on the unpacked folder once before the installer, since the archive is not signed:

```text
xattr -dr com.apple.quarantine <unpacked folder>
```

Then run the one installer file inside it (`swcraft_install.cmd` on Windows,
`./swcraft_install.sh` elsewhere) and put the installation's `current/bin` on `PATH` (the
installer edits the user `PATH` on Windows and prints the one `export PATH=` line for a shell
profile on macOS and Linux).
Since 0.11.0 that archive carries everything the installation runs on — the Python it is built
on, the Node.js the diagram layout runs on, and the two companion VS Code extensions — so a
workstation needs no Python, no Node.js and no access to the VS Code Marketplace.
`toolchain_version` in `swcraft.yaml` names the release this project is built with, and every
`swcraft` command checks that pin before it does anything else. moon is the other per-machine
tool; `.prototools` pins its version for `proto use`. There is no `.venv`, no bootstrap and no
requirements file of the project's own (`demos/requirements-exchange/team/requirements.txt` is for
the requirements' Sphinx site) — a leftover `.venv` activated in a terminal shadows the installation, so delete
one if you find it.

The build is the committed graph:

```text
moon run :build
```

### Checking a machine before a build

The project carries no preflight script and needs no Python on the machine. Three commands say
whether a workstation is ready, on every platform:

```text
swcraft --version
moon --version
moon run :build
```

`swcraft --version` must answer the release `toolchain_version` pins in `swcraft.yaml` — every
`swcraft` command checks that pin itself; on a mismatch the commands that write or gate refuse in
one sentence naming both versions, and the six read-only ones print it and answer anyway — and `moon --version` the one `.prototools` pins. In VS Code, **Check Editor Tooling** in the `…`
menu at the top of the SWCraft view reports the installation, its version and the editor side in one place.

For a presentation, confirm the validation mode. The build's gate, `validate-arxml`, is never served
from moon's cache (since 0.20.0 the build graph sets `cache: false` on it), so every build prints
it; the gate alone is:

```text
swcraft validate --project swcraft.yaml
```

The run must print `ARXML validated against …`; `Note: XSD validation is skipped (…)` means the
licensed schema was not found and the check was structural.

### The maintainer's tooling

`scripts/build_colleague_kit.py` and `tests/` are Python, and they are the maintainer's: they
build and pin the colleague kit and the two workflows (the work repository's
`verify.yml` and `.github/workflows/release.yml`) and check the model, on the CI
runner or a maintainer's machine, with any Python 3.11 or newer. Nothing a user of the project
runs to build it is Python. The one Python member of the kit is
`demos/requirements-exchange/team/conf.py`, which only the requirements' own Sphinx build reads, in
the requirements exchange.

Run the tests with a Python of the machine named by its path (`/usr/bin/python3.12`, `py -3.12`),
not with the `python3` the setup above puts on `PATH`: that one is the SWCraft installation's own
interpreter, and the tests should check the installation from outside it, importing nothing of
SWCraft's own. Below, `python3` stands for that system Python.

```text
python3 -m unittest discover -s tests -v
```

Several of the tests run the installed SWCraft: `tests/test_model_coverage.py`, the coverage gate,
`tests/test_rejected_changes.py`, which applies each rejected change to a temporary copy of the
model, `tests/test_requirements_exchange.py`, which walks the requirements exchange on one,
`tests/test_requirements_deliveries.py`, which imports the two deliveries into one, and the
tests of the demonstration pages — `tests/test_test_tables.py`, `tests/test_chat_scenario.py`,
`tests/test_diagram_navigation.py` and `tests/test_client_files.py` — and
`tests/test_readme_picture.py`, which stages the README picture's recorded change on a copy. They
find `swcraft` on `PATH`;
the coverage gate runs the probe `tests/model_coverage_probe.py` under the installation's own
Python. Without SWCraft on `PATH`, or with a release other than the one
`swcraft.yaml` pins, they **skip** and say why; with `SHOWCASE_REQUIRE_SWCRAFT=1` in the environment
either case is a **failure** instead — set it on a maintainer's machine, where a skip would hide the
model's check; the gate, `verify.yml`, sets it too:

```text
SHOWCASE_REQUIRE_SWCRAFT=1 python3 -m unittest discover -s tests -v
```

`tests/test_user_facing_wording.py` keeps roadmap references out of the files a user opens.
`tests/test_open_copy.py` holds `public-paths.txt` to a partition of the tracked files into open
and closed paths, the legal files to their texts, and the open files to a scan for private
addresses, home paths, e-mail addresses, dead relative links and, in the README and
`docs/guide/`, closed paths.
`scripts/generate_requirements_deliveries.py` writes the two deliveries' sources from one
table; `tests/test_requirements_deliveries.py` holds the committed sources to it (`--check`), the
two deliveries to that table, the answer key, the saved proposals and the decisions to delivery 1.0
and the model's elements, and the Sphinx project's `conf.py` to the showcase's address and the
handover path.

Four more scripts write committed files. The first three take `--check`, which writes nothing and
exits 1 when a committed file differs from what the script would write:

- `scripts/generate_requirements_prepared.py` writes the requirements exchange's three needs files,
  and with `--sphinx-build <venv>/bin/sphinx-build` the four sites (the three states and delivery 1.0
  before the handover, `sites/1.0-original/`). It follows the walkthrough on a temporary copy, with
  the saved proposals approved as the person's decisions say. It
  needs the pinned SWCraft on `PATH` and, for the sites, Sphinx: a virtual environment
  made from `demos/requirements-exchange/team/requirements.txt`. Without `--sphinx-build` it refuses
  to change a needs file, since the site built from it would go stale; `--check` compares the sites
  with Sphinx-Needs' random container ids (`SNCB-…`) masked. `tests/test_requirements_exchange.py`
  runs its `--check` without Sphinx, and `tests/test_requirements_sites.py` holds each committed site
  to its needs file.
- `scripts/generate_test_annotations.py` writes the test team's folder
  `demos/test-tables/annotations/` from last week's model; it needs the pinned SWCraft. Run it again
  when the model changes and `tests/test_test_tables.py` fails, which runs its `--check`.
- `scripts/render_readme_picture.py` draws the README's picture
  `.github/readme/review-a-proposed-change.png` from the installed release's own review text of the
  recorded change `.github/readme/review-a-proposed-change.json`: `scripts/readme_review_stage.py`
  stages the change on a temporary copy of the project under the installation's Python, and headless
  Google Chrome (the macOS one, or `--chrome <path>`) draws the review tab over the fixed frame
  `review-frame.png`. It writes the review text `review-a-proposed-change.txt`, the picture and a
  sidecar of the four files' digests; its `--check` stages the change again and compares the text
  and the digests. It needs the pinned SWCraft on `PATH`. Run it when the pin moves and
  `tests/test_readme_picture.py` fails; a new picture's form is the maintainer's to accept before it
  is committed.
- `demos/build_public.py` renders the presentation's presenter and public copies; it needs `marp`
  on `PATH` and has no `--check`. Run it after every edit to the deck;
  `tests/test_requirements_presentation.py` holds the public copies to the source.

The three scripts that run SWCraft — the two generators and the picture's renderer — share
`scripts/pinned_swcraft.py`, which refuses a `swcraft` other than the release `swcraft.yaml` pins
before any work starts.

## Releasing the demo

A release of the demo is one file: the colleague kit
`vehicle-control-showcase-kit-<swcraft version>.zip`, with a `SHA256SUMS` beside it.
`docs/guide/install-on-a-workstation.md` is the page a colleague follows; it is also what the kit
carries as its own `README.md`.

### Accepting a migration to a new SWCraft release

A routine migration is accepted on the tests
(`SHOWCASE_REQUIRE_SWCRAFT=1`, none skipped) and the maintainer's evidence record of it. The
maintainer walks the showcase by hand in VS Code, on the colleague kit unpacked into a new, empty
folder, only when a release changes a demonstration scenario or its steps in the panel (the
maintainer's rule of 2026-11-08).

The order is fixed: SWCraft's release comes first, the showcase's after it. Only once SWCraft
`vX.Y.Z` is published on its GitHub Releases page, with `swcraft-X.Y.Z-linux-x64.zip` and
`SHA256SUMS-linux-x64`, does `toolchain_version` in `swcraft.yaml` move to `X.Y.Z`. The gate
installs the pinned release from that page, so a pin naming a release that is not published yet
fails the gate's install step, and the migration cannot go green before SWCraft's release exists.
Raising the pin is then all the gate needs: it reads the version from the manifest.

### The gate, which publishes nothing

The showcase is developed in the maintainer's work
repository, whose workflow `verify.yml` runs on a Linux runner on every push to `main`, on every
`v*` tag and on demand. It reads the SWCraft release `swcraft.yaml` pins with the repository's own
parser -- the version is never written into the workflow -- and installs that release from its
workstation archive on SWCraft's GitHub Releases page (`scripts/install_pinned_swcraft.py`), checked
against the release's `SHA256SUMS-linux-x64` before anything of it runs. The archive is kept on the
runner under its version and SHA-256 and checked again on every run; the installation is made
afresh. It then runs this repository's unit tests with `SHOWCASE_REQUIRE_SWCRAFT=1`, so a test that
needs SWCraft fails rather than skips, and with `--no-skips`, so a test that skips for any reason
fails the run;
`tests/run_suite.py` counts and names the skips at the end of the log. It builds the kit at the
pinned release, with `--tagged` on a tag only, and prints the kit's `SHA256SUMS`. It then does both
again in a tree made of the open paths alone (`public-paths.txt`), with SWCraft too, so a test or a
build step that needs a file the open copy does not carry fails there first; there a skip is
refused too, except the workflow's own test, which skips there by design, because the workflow is
absent. It
uploads nothing and reads no secret. `tests/test_verify_workflow.py` holds it, and skips where the
workflow is not present, as in the open copy.

### The open copy, one commit per release

The open copy is published from the work repository by
the maintainer's publish step: it assembles the paths `public-paths.txt` lists into one commit,
checks it, and publishes it only on a green run of `verify.yml` on the commit it publishes.

### The GitHub release

In the open copy, a pushed `v*` tag runs `.github/workflows/release.yml`
on GitHub: the unit tests, the kit built with `--tagged` at the pinned release, and the zip and
its `SHA256SUMS` attached to the tag's GitHub Release, whose text names the tag, the SWCraft
release and the sums line. The tag push creates the release final. A run dispatched on a tag is
the re-run: with `draft` (the default) it creates a draft when there is no release yet, uploads
into an existing draft again, and refuses a release that is already published, naming the tag;
without `draft` it does what the tag push does, re-uploading into the existing release and making
it final. Runs on the same tag wait for one another. Every action is pinned by its commit, and
the run holds no secret beyond its own token. `tests/test_release_workflow.py` holds the workflow. The
install page links both Releases pages.

The tag names the *showcase* release; the kit's filename names the *SWCraft* release it is pinned
to. They coincide when the showcase is tagged at a migration, and nothing requires them to.

What neither workflow does: build the model. `moon run :build` and `swcraft validate` do not run
there. The model is exercised by the gate's SWCraft-gated tests -- `check-model`, the coverage gate,
the rejected changes, the generated files compared with what the pinned release writes -- and on a
workstation, and the record is the maintainer's evidence record of the migration. `release.yml` has
no SWCraft on GitHub's runner, so its gated tests skip there: what gates them for the open copy is
the green `verify.yml` run the publish step requires on the commit the copy is made from.
