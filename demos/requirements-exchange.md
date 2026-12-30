# The requirements exchange

This walkthrough follows requirements from their authors into the architecture and back again. The
requirements' authors keep their software requirements in a Sphinx-Needs project and hand the
architect a delivery, a `needs.json` file. The architect imports it. An AI assistant proposes which
element of the model each requirement belongs to, and the architect decides. Only approved links are
written into the model. The build writes the architecture as a `needs.json` of its own, which the
authors' Sphinx site shows beside the requirements. Then the authors change one linked requirement
and drop another, and the link stays unconfirmed on both sides until the architect confirms it.

Everything here runs with SWCraft 0.27.0 on this project as it is committed. The steps are given for
VS Code first and then for the command line. The data is synthetic: the authors, the requirements and
their texts were written for this model and come from no real project.

The same exchange, told to an audience in twelve slides (*Links added,
requirements never changed*), is
[`requirements-exchange-presentation-public.html`](requirements-exchange-presentation-public.html)
beside this page: open it in a browser.

## What the project holds

The committed model is the state **before** delivery 1.0. It holds eleven requirements:

- seven requirements from the authors' earlier delivery `0.9` (`baseline: "0.9"`). That state was
  written into the model; it is not imported in this walkthrough;
- three design constraints the architect states (`source: architecture`): the load budget of each
  core, the safety level of the context both channels run in, and the range of the brake temperature;
- the stub `HAZ_BTP_BRAKE_FADE`, the safety goal's parent from the hazard analysis.

It holds no software requirement and no link to one, and `swcraft.yaml` holds no answers of an import
yet.

`swcraft check-model --project swcraft.yaml` prints **4 warnings** by design: one for the stub, and
three for `REQ_BTP_TEMPERATURE_RANGE`, which moved to version 2 while three interfaces are still
linked to version 1. This walkthrough leaves them alone.

The files are under `demos/requirements-exchange/`:

| File | What it is |
|---|---|
| `deliveries/1.0/needs.json`, `deliveries/1.1/needs.json` | the authors' two deliveries, as their Sphinx-Needs build wrote them |
| `import-answers.yaml` | the answers to the import's questions, for the command line |
| `proposals/` | an AI assistant's saved proposals, for a presenter without an assistant |
| `decisions.json` | the four decisions a person takes in step 2, with a reason each |
| `answer-key.json` | for each software requirement, the element obliged to fulfil it, written together with the texts: a reference to look things up in, not this walkthrough's script |
| `sites/1.0/`, `sites/1.1-unconfirmed/`, `sites/1.1-confirmed/` | the authors' site, ready-made, for steps 4 and 5; beside each, the architecture's `needs.json` it was built from |
| `sites/1.0-original/` | the authors' site before any architecture was handed over |
| `team/` | the authors' Sphinx project: `conf.py`, `requirements.txt` and the sources of both deliveries |

Delivery 1.0 holds 53 requirements and two test cases. 46 of the requirements are new software
requirements: 42 in four documents (*SRS Brake Control*, *SRS Diagnostics*, *SRS Driver Information*,
*SRS Thermal Protection*) and four in none. The other seven are the authors' requirements the model
already holds.

## 0. Setup

**From the kit:** unpack the zip into a **new, empty** folder and open that folder in VS Code.
**From the repository:** open a clean checkout.

**In VS Code:** in the SWCraft panel press *Model → Build*. It ends green, with the **4 warnings** in
the **Problems** panel.

**On the command line:** five commands do the same. The first empties the generated outputs, as the
panel's Build does first:

```text
swcraft clean-outputs --project swcraft.yaml
swcraft validate --project swcraft.yaml
swcraft generate diagrams --project swcraft.yaml
swcraft generate needs --project swcraft.yaml
swcraft generate trace --project swcraft.yaml
```

In the repository, `moon run :build` does it too; the kit carries no build graph.

Two outputs matter here: `dist/needs.json`, the architecture as the authors' Sphinx-Needs build reads
it, and `dist/trace.html`, the traceability page.

## 1. Import delivery 1.0

**In VS Code:**

1. Press *Model → Import Requirements* and choose
   `demos/requirements-exchange/deliveries/1.0/needs.json`.
2. The tab *Import Requirements* opens: *First import of needs.json*, *SWCraft asks this once. The
   next files are read the same way.* The authors use their own words for types and fields, so
   SWCraft asks what they mean. Answer from top to bottom:

   | Question | Answer |
   |---|---|
   | *Which values of type are requirements?* | tick `swreq` (52) and `sgoal` (1); leave `test` (2) |
   | *Which field holds the ASIL?* | `safety` |
   | *Which field holds the parent requirements?* | `parent` |
   | *Which field holds the document?* | `document`, already filled in |
   | *Which field holds the status?* | `status`, already filled in |
   | *Which of its values mean: leave out?* | nothing |
   | *Which other fields should be kept?* | `rev`, the authors' revision counter |

3. Press **Show summary**. It says *46 new, 0 changed, 0 removed* and *Delivery: 1.0, from the file*.
   Nothing is written yet.
4. Press **Import**. The tab says *53 requirements imported* and *Left out: 2 Test case.* Seven of the
   53 were in the model already; only the delivery they come from moves on.
5. Open `swcraft.yaml`. At its end, under `requirements_import`, stand the answers. They are part of
   the project, and the next delivery is read with them.

**On the command line:**

1. Run the import:

   ```text
   swcraft import requirements --source demos/requirements-exchange/deliveries/1.0/needs.json --project swcraft.yaml
   ```

   It stops with exit code 3 and writes nothing, because the questions are open. The report prints the
   lines to add to `swcraft.yaml`. `--questions` lists the same questions as JSON:

   ```text
   swcraft import requirements --source demos/requirements-exchange/deliveries/1.0/needs.json --project swcraft.yaml --questions
   ```

2. The answered lines are ready in `demos/requirements-exchange/import-answers.yaml`. Copy the whole
   file to the end of `swcraft.yaml` in the editor and save.
3. Look first, then import exactly what you saw:

   ```text
   swcraft import requirements --source demos/requirements-exchange/deliveries/1.0/needs.json --project swcraft.yaml --dry-run
   swcraft import requirements --source demos/requirements-exchange/deliveries/1.0/needs.json --project swcraft.yaml --expect-plan sha256:…
   ```

   The dry run prints a `Plan:` line. Put its value after `--expect-plan`: if anything changed in
   between, the import refuses. The report of the import begins:

   ```text
   Requirements import: baseline 1.0 (from the file)
   Not imported: 2 needs of a type answered not imported (test)
   Removed by status: none, since no status value is answered 'removes'.
   Answers: stored in swcraft.yaml under requirements_import.
   Summary: 46 added, 0 changed, 0 removed, 0 stubs created, 7 source updates
   ```

`swcraft check-model --project swcraft.yaml` now prints **50 warnings**: the 4 by design and one for
each new requirement, which no element satisfies yet.

## 2. Link

The AI proposes, a person decides, and only then is anything written into the model.

### Get the proposals

**With an AI assistant:** press *Model → Link Requirements*. Every document is listed with its next
step. Press **Propose links** beside a document and choose your assistant from the list. SWCraft puts
the prompt into the assistant's chat and does not send it: press Enter there. With Codex the prompt is
on the clipboard: paste it first. The proposals appear in the tab as they are saved. Do the same for
each document.

**Without one:** open a terminal in the project folder (*Terminal → New Terminal*) and copy the saved
proposals:

```text
mkdir requirement-links
cp demos/requirements-exchange/proposals/*.proposals.json requirement-links/
```

Both lines work in PowerShell too. If the folder is there already, leave out the first line. Then
press *Model → Link Requirements*.

The saved proposals are one real run: Claude Code 2.1.358 with the model `claude-opus-5-6`, on
2026-12-30, its answers kept as they came. A live run gives somewhat different ones. The numbers and names below are
those of the saved run.

### Approve, group by group

1. The tab opens on all documents: *56 requirements in 6 documents*, *9 approved*, *43 ready to
   approve*, *4 need your decision*. The nine are links the model already has.
2. Press **Review 12** beside *SRS Thermal Protection*. On the left stands one entry per element, with
   the number of requirements proposed for it. On the right stand the texts.
3. The first group reads *Link these 6 requirements to BrakeThermalProtection.EvaluateThermalProtection*.
   Read the texts and press **Approve 6 links**. `SWR-THP-003` is among them, the requirement step 5
   follows.
4. Approve the other groups in the same way. At the end the tab says *All 12 requirements are
   approved* and *Nothing is in the model yet.*
5. Press **All documents** and go through the other documents.

**Short of time?** Approve *SRS Thermal Protection* and take the two decisions in bold below. The rest
of the walkthrough runs the same, with other numbers than the ones given here.

A requirement that obliges two elements stands in the group of each, and gets both links. Five do:
`SWR-BRK-007`, `SWR-DIA-008`, `SWR-GEN-003`, `SWR-GEN-004` and `SWR-THP-010`.

**Not here** beside a requirement moves it to another element; no proposal of the saved run needs it.

The group *No element* holds what nothing in this model has to fulfil. Confirm it for `SWR-BRK-011`,
the brake lights, and for `SWR-GEN-001`, the signature of software updates. In *No document*, first
move `SWR-GEN-002` out of that group, as the table below says.

### Decide what the AI left open

This is what the person is there for. The AI leaves a requirement open when its text does not settle
which element is meant. And it may name only components, ports and runnables, so where an interface or
a task is the right place, a person chooses it.

Press *Unclear requirements* under *Needs your decision*. The tab shows one requirement at a time, with
the AI's candidates and a reason for each. Click a candidate, or press **Another element…** and type a
name.

| Requirement | What the AI left open | The person chooses | Why |
|---|---|---|---|
| **`SWR-BRK-009`** (*SRS Brake Control*): "Wherever the brake disc temperature is exchanged between software components, the signal shall be classified as ASIL B." | three ports that send or receive the signal | **Another element…**, the interface `IBrakeTemperature` | The interface carries the classification, and all three ports use it. One link covers every exchange. |
| `SWR-BRK-010` (*SRS Brake Control*): "Until the first measured value is available, a defined start value shall be used for the brake temperature." | three ports; the text does not say whose start value it means | candidate 1, the port `BrakeThermalProtection.rBrakeTemperature` | The thermal protection decides from this temperature, and the port has a start value of its own, 25 °C. |
| **`SWR-DRV-005`** (*SRS Driver Information*): "The brake temperature shown to the driver shall not be older than 200 ms." | the display, the thermal protection or the sensor | candidate 1, the runnable `InstrumentCluster.UpdateThermalStatus` | All three add to the age. The display is where the limit must hold. |
| `SWR-GEN-002` (*No document*): "In every 50 ms cycle, the brake temperatures shall be measured first, then the thermal protection shall be evaluated, and then the brake request shall be computed." | no element; its reason names the task, which it may not propose | in the group *No element*: **Choose element**, **Another element…**, the task `Task_50ms` | The task sets the order. No single component can. |

On stage, show the two in bold: `SWR-BRK-009`, where the right place is one the AI may not name, and
`SWR-DRV-005`, where three elements share one time limit and a person says which of them answers for it.

At the end *No document* still says **Decide 1**. That is `REQ_BTP_TEMPERATURE_RANGE`, whose links wait
for confirmation by design: leave it.

### Write

1. The tab now counts *55 approved* and *1 needs your decision*. Press **Write 49 approved to the
   model…**.
2. The preview opens in the tab *Write links to the model*: *49 links for 27 elements*, *Nothing is
   written until you press Write.* Unfold an element to see its links.
3. Press **Write**. The tab says *49 links written for 27 elements*.

44 requirements are linked now, five of them to two elements. `swcraft check-model --project
swcraft.yaml` prints **6 warnings**: the 4 by design, and one each for `SWR-BRK-011` and `SWR-GEN-001`,
which have no element.

**On the command line:** proposing and approving have no command; a person approves in the tab. What
is proposed and approved, and the writing, do:

```text
swcraft links view --project swcraft.yaml
swcraft links apply --project swcraft.yaml --dry-run
swcraft links apply --project swcraft.yaml --expect-plan sha256:…
```

`links view` prints one line per document and then the problems, here `Problems: none`. The dry run
lists every link and prints a `Plan:` line; with its value after `--expect-plan`, the second command
writes exactly those links:

```text
Summary: 49 written, 0 confirmed, 0 rejected, 0 already done, 0 stale, 0 not written, 0 undecided; 8 files
```

Proposals and approvals are kept in `requirement-links/`, which git ignores. The links are in the
model's files, as `satisfies` lines of the elements.

## 3. Build

**In VS Code:** press *Model → Build*. It ends green, with the 6 warnings in the **Problems** panel.
Then press *Model → Traceability*:

- The page says *54 of 56 requirements are linked to the architecture*: *53 Linked*, *1 Confirm
  again*, *2 Not linked*.
- *Where the requirements go* shows the documents on the left and the components on the right. *A wider
  band means more links.*
- Click *2 Not linked*: the list shows `SWR-BRK-011` and `SWR-GEN-001`.
- Click a requirement in the list to see its chain down to the port or runnable. A click on a name in
  the chain opens its file.

**On the command line:** run the five commands of step 0 again, or `moon run :build` in the repository,
and open `dist/trace.html` in a browser.

`dist/needs.json` now names delivery `1.0` and holds 43 needs: the architect's three requirements and every
linked element. The runnable `EvaluateThermalProtection`, for one, is the need
`RUN-efdf02c5-4362-423f-84dc-9c5bfe221655` and lists `SWR-THP-003` under `satisfies`. The id is made
from the UUID in the model, so it stays the same when the element is renamed.

## 4. The authors' site

The authors build their site with their own tool, Sphinx-Needs, from their sources and the
architecture's `needs.json`. The project carries the site **ready-made**.

1. Open `demos/requirements-exchange/sites/1.0-original/index.html` in a browser (in VS Code's
   Explorer, *Reveal in File Explorer* or *Reveal in Finder*, then open the file). This is the site
   before the handover: the requirements and nothing of the architecture.
2. Open `demos/requirements-exchange/sites/1.0/index.html` beside it. The same requirements now list
   the elements that satisfy them under *satisfied by*. `SWR-THP-003` lists
   `RUN-efdf02c5-4362-423f-84dc-9c5bfe221655`, the runnable `EvaluateThermalProtection`.
3. Scroll to *Architecture requirements (SWCraft)*: the architect's own three requirements, each with
   what it derives from and the elements that satisfy it.
4. Click an element under *satisfied by*. The browser asks to open VS Code, VS Code asks once more,
   and the element's file opens in the project that is open there.

The ready-made sites show exactly the links of this walkthrough: the saved proposals and the four
decisions of step 2. If you decided otherwise, your own build of the site shows your links.

### To build it yourself

Optional. This runs the authors' tool, not the project's. It needs **Python 3.11 or later** and
**`pip` access to PyPI**; the project itself installs nothing. Once, with `<venv>` a folder outside
the project:

```text
python3.11 -m venv <venv>
<venv>/bin/pip install -r demos/requirements-exchange/team/requirements.txt
```

(On Windows, `py -3.11 -m venv <venv>`, then `<venv>\Scripts\pip` and `<venv>\Scripts\sphinx-build`.)

Hand the architecture over, then build the site of delivery 1.0 into a folder `<out>` outside the
project:

```text
mkdir -p demos/requirements-exchange/team/swcraft
cp dist/needs.json demos/requirements-exchange/team/swcraft/needs.json
<venv>/bin/sphinx-build -W -c demos/requirements-exchange/team -D version=1.0 -b html demos/requirements-exchange/team/delivery-1.0 <out>
```

(In PowerShell, `mkdir` without `-p`.)

Open `<out>/index.html`. The folder `team/swcraft/` is ignored by git. How the file travels to real
authors is the architect's choice.

## 5. Delivery 1.1

The authors raise the threshold of `SWR-THP-003` from 600 to 650 °C, and they drop `SWR-BRK-011`, the
brake lights.

### Import it

**In VS Code:**

1. Press *Model → Import Requirements* and choose
   `demos/requirements-exchange/deliveries/1.1/needs.json`. This time SWCraft asks nothing. The tab
   says *0 new, 1 changed, 1 removed*.
2. Press **Show changes**. The report names both requirements and the link that must be confirmed:

   ```text
   Changed:
     SWR-THP-003 v1 → v2 (description, baseline, delivered.rev)
       text: numbers 600 → 650

   Removed:
     SWR-BRK-011 (was v1; absent from this delivery)
   ```

   ```text
   Links now needing confirmation:
     SWC 'BrakeThermalProtection' (runnable 'EvaluateThermalProtection') satisfies 'SWR-THP-003@1'
   ```

3. Press **Import**. The tab says *52 requirements imported*.

**On the command line:**

```text
swcraft import requirements --source demos/requirements-exchange/deliveries/1.1/needs.json --project swcraft.yaml --dry-run
swcraft import requirements --source demos/requirements-exchange/deliveries/1.1/needs.json --project swcraft.yaml
```

```text
Summary: 0 added, 1 changed, 1 removed, 0 stubs created, 51 source updates
```

`swcraft check-model --project swcraft.yaml` prints **6 warnings** again: the one for `SWR-BRK-011` is
gone, and a new one asks to confirm the changed link:

```text
WARNING: SWC 'BrakeThermalProtection' (runnable 'EvaluateThermalProtection') satisfies 'SWR-THP-003@1', but requirement 'SWR-THP-003' is at version 2: confirm the link against version 2 and write 'SWR-THP-003@2'.
```

The authors see the same. Open `demos/requirements-exchange/sites/1.1-unconfirmed/index.html`:
`SWR-THP-003` lists the runnable under *satisfied by (unconfirmed)*, and `SWR-BRK-011` is gone.

### Confirm the link

**In VS Code:**

1. Press *Model → Link Requirements*. The tab says *55 requirements in 6 documents*, *53 approved*, *2
   need your decision*. One of the two is `REQ_BTP_TEMPERATURE_RANGE` again.
2. Press **Decide 1** beside *SRS Thermal Protection*. The tab shows `SWR-THP-003` with its new text and
   *Changed since it was linked to BrakeThermalProtection.EvaluateThermalProtection.*
3. The runnable is still the right one: click candidate 1, *Linked at version 1; approving it again
   moves the link to version 2.*
4. Press **Write 1 approved to the model…**. The preview says *1 link for 1 element* and *Already in the
   model: 48*. Press **Write**.

**On the command line:** once the link is approved in the tab, `swcraft links apply` writes it as in
step 2:

```text
Summary: 0 written, 1 confirmed, 0 rejected, 48 already done, 0 stale, 0 not written, 0 undecided; 1 files
```

`swcraft check-model --project swcraft.yaml` prints **5 warnings**: the 4 by design and the one for
`SWR-GEN-001`.

`swcraft links view --project swcraft.yaml` now ends with three problems. They are expected: the saved
files still speak of a requirement that was dropped or changed since.

```text
Problems: 3
- requirement-links/srs-brake-control-5e255eb9.approvals.json: 'SWR-BRK-011' is not a requirement of this document any more
- requirement-links/srs-brake-control-5e255eb9.proposals.json: 'SWR-BRK-011' is not a requirement of this document any more
- requirement-links/srs-thermal-protection-c55cfeb4.proposals.json: 'SWR-THP-003' changed since it was proposed
```

### Build and look again

Press *Model → Build* and open `demos/requirements-exchange/sites/1.1-confirmed/index.html`.
`SWR-THP-003` lists the runnable under *satisfied by* again: confirmed on both sides.

To build this site yourself, copy the new `dist/needs.json` over the authors' copy, as in step 4, and
run:

```text
<venv>/bin/sphinx-build -W -c demos/requirements-exchange/team -D version=1.1 -b html demos/requirements-exchange/team/delivery-1.1 <out>
```

## 6. Start over

**From the kit:** unpack the zip into a new, empty folder.

**From git**, in the repository, in a POSIX shell (on Windows, Git Bash):

```text
git restore --source=HEAD --staged --worktree -- model swcraft.yaml
git clean -f -- model/requirements
rm -rf requirement-links demos/requirements-exchange/team/swcraft
swcraft clean-outputs --project swcraft.yaml
```

The first two lines discard every change under `model/` and in `swcraft.yaml`. The third removes the
two folders git ignores: with old approvals in `requirement-links/`, the next walk would not start
from the beginning. `<venv>` and `<out>` are outside the project; delete them when you no longer need
them.

## What this does not show

- **How good an AI's proposals are on your requirements.** These texts were written for this model. SWCraft
  cannot tell whether a proposal is right: read each one before you approve it.
- **Whether your requirements may be sent to an AI.** With a live assistant, the texts of the
  requirements and the names and descriptions of the elements go to the provider of its model. Here
  they are synthetic; for your own, your company decides.
- **Other versions of the authors' tools.** The site is built with Sphinx-Needs 9.2.0 and Sphinx 9.0.4,
  the versions `demos/requirements-exchange/team/requirements.txt` pins.
- **Your copy, when a link on the site is clicked elsewhere.** The link names a file of the model, not
  a project, and VS Code opens it in the project that is open there. In a window with no SWCraft
  project it opens nothing and shows one notification, *SWCraft: a model link was not opened — no
  SWCraft project is open in this window.* In another SWCraft project it opens that project's file of
  the same name, if the project has one, and otherwise opens nothing and leaves one line in the
  **SWCraft** output channel. Without VS Code and SWCraft's extension it opens nothing at all.
