---
marp: true
title: "Architecture as Code in the Sphinx-Needs world"
author: "Konstantin Tarandevich"
description: "How SWCraft reads Sphinx-Needs requirements, links them to model elements without changing them, and carries them into AUTOSAR and to testing"
paginate: true
theme: default
---

<style>
section {
  align-content: start;
  justify-content: flex-start;
  padding: 42px 70px 60px;
}

section.vcenter {
  align-content: center;
}

section.dense table {
  font-size: 0.85em;
}

section.compact {
  font-size: 26px;
}

section.compact h1 {
  font-size: 1.5em;
}

section.tall {
  padding: 34px 70px 36px;
}

section img.shot {
  display: block;
  box-sizing: border-box;
  margin: 6px auto 12px;
  border: 1px solid #d0d7de;
  border-radius: 8px;
}
</style>

<!--
Audience: a colleague or a buyer who works with requirements in Sphinx-Needs; architects and testers
in the same chain.
Message: in the Sphinx-Needs world everyone works with requirements in one docs-as-code chain.
SWCraft, the architect's tool, joins that chain. As Architecture as Code it links the
requirements to model elements; it never changes them.
An AI assistant proposes the links, a person decides. And SWCraft is the bridge from software
requirements to AUTOSAR in the V-model: ARXML for the AUTOSAR tools and test tables for testing.
Wording: neutral roles. Say the Sphinx-Needs project, the requirements site, your conf.py;
where an owner must be named, the requirements' authors.
Form: SWCraft's own deck's. Each slide has a claim as its title, an excerpt, a picture or a flow, three
or four bullets and one bold takeaway.
Delivery: twelve slides in about fifteen minutes, then the showcase's walkthrough if there is time.
Every excerpt and picture is from the showcase's requirements exchange
(`demos/requirements-exchange.md`): the Sphinx-Needs sources, the model during the walkthrough, SWCraft's
own forms and page, and the ready-made requirements sites under `demos/requirements-exchange/sites/`.
The data is synthetic: the requirements and their texts.
-->

<!-- _class: vcenter -->

# Architecture as Code in the Sphinx-Needs world

## Links added, requirements never changed

Konstantin Tarandevich · December 2026

<!--
Purpose: state the proposition.

Talk track:
1. "Your requirements already live as code: Sphinx-Needs, Git, a built site."
2. "SWCraft adds the architecture to your requirements; the requirements stay as their authors
   wrote them."
3. "It joins your chain: it reads the requirements and hands back which element fulfils each one."
4. "Two things to remember: the architect never changes a requirement, only adds links;
   and SWCraft is the bridge from those requirements down into AUTOSAR and across to testing."

Transition: start where the requirements already are.
-->

---

# Requirements are code — the chain stops there

```rst
.. swreq:: Reduction of the permitted brake action
   :id: SWR-THP-003
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   When the brake temperature exceeds 600 degC, the thermal
   protection shall reduce the permitted brake action.
```

- Sphinx-Needs: requirements as text in Git, reviewed like code
- Sphinx builds them into a site and a `needs.json`
- The site alone cannot show **which part of the software** fulfils them

**Requirements reach the software through the architecture.
Without that link, the trace stops here.**

<!--
Purpose: acknowledge what the chain already has, and name the gap.

Talk track:
1. This is a Sphinx-Needs source in the project's own vocabulary: a `swreq` directive, its status,
   its document, its revision.
2. The Sphinx-Needs builds give a site and a `needs.json`: requirements as code already exist.
3. The question every reviewer, tester and safety engineer asks is "what fulfils this?". The answer is
   in the architecture, and the architecture is not in this project.
4. Often the architecture lives in another tool, and the link is kept by hand, if at all. Without
   that link nothing leads from a requirement on into the software: the trace stops here.

Transition: SWCraft closes that gap, and goes further down the V.

[Sources] `demos/requirements-exchange/team/delivery-1.0/index.rst` (SWR-THP-003, as committed; the
source writes the text on one line); `docs/guide/cli.md` of SWCraft 0.27.0, § *Importing requirements*
(the `needs` builder writes `needs.json`).
-->

---

<!-- _class: compact -->

# SWCraft bridges requirements to AUTOSAR

<svg viewBox="0 -2 1140 302" width="1140" height="302" role="img" style="display:block;margin:6px auto 4px;font-family:inherit" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="rx-arrow-bridge" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0969da"/></marker></defs>
<rect x="100" y="0" width="320" height="180" rx="10" fill="#f6f8fa" stroke="#d0d7de" stroke-width="1.5"/>
<text x="260" y="32" font-size="19" text-anchor="middle" font-weight="bold" fill="#1f2328">Sphinx-Needs project</text>
<line x1="100" y1="48" x2="420" y2="48" stroke="#d0d7de" stroke-width="1.5"/>
<text x="124" y="94" font-size="18" text-anchor="start" font-weight="normal" fill="#1f2328">software requirements</text>
<text x="124" y="140" font-size="18" text-anchor="start" font-weight="normal" fill="#1f2328">requirements site</text>
<text x="124" y="164" font-size="16" text-anchor="start" font-weight="normal" fill="#59636e">“satisfied by”</text>
<rect x="620" y="0" width="420" height="180" rx="10" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="830" y="32" font-size="19" text-anchor="middle" font-weight="bold" fill="#1f2328">SWCraft: architecture as YAML in Git</text>
<line x1="620" y1="48" x2="1040" y2="48" stroke="#0969da" stroke-width="1.5"/>
<text x="644" y="80" font-size="17" text-anchor="start" font-weight="normal" fill="#1f2328">components · ports · runnables</text>
<text x="644" y="106" font-size="17" text-anchor="start" font-weight="normal" fill="#1f2328">tasks · interfaces</text>
<text x="644" y="134" font-size="15" text-anchor="start" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">satisfies: [SWR-THP-003@1]</text>
<text x="644" y="162" font-size="15" text-anchor="start" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">check-model · validate · generate</text>
<path d="M422,94 H616" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-bridge)"/>
<text x="520" y="84" font-size="15" text-anchor="middle" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">needs.json</text>
<path d="M618,140 H424" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-bridge)"/>
<text x="520" y="130" font-size="15" text-anchor="middle" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">needs.json</text>
<path d="M830,180 V204 M720,204 H940" fill="none" stroke="#0969da" stroke-width="2"/>
<path d="M720,204 V228" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-bridge)"/>
<path d="M940,204 V228" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-bridge)"/>
<rect x="620" y="230" width="200" height="58" rx="10" fill="#f6f8fa" stroke="#d0d7de" stroke-width="1.5"/>
<text x="720" y="254" font-size="18" text-anchor="middle" font-weight="bold" fill="#1f2328">ARXML</text>
<text x="720" y="277" font-size="16" text-anchor="middle" font-weight="normal" fill="#59636e">AUTOSAR tools</text>
<rect x="840" y="230" width="200" height="58" rx="10" fill="#f6f8fa" stroke="#d0d7de" stroke-width="1.5"/>
<text x="940" y="254" font-size="18" text-anchor="middle" font-weight="bold" fill="#1f2328">test tables</text>
<text x="940" y="277" font-size="16" text-anchor="middle" font-weight="normal" fill="#59636e">testers</text>
</svg>

- **In:** a delivery's `needs.json`, imported into the model as versioned requirements
- **Out to AUTOSAR:** the same model generates ARXML; `swcraft validate` checks it
- **Out to testing:** test tables of components and tasks, as CSV files testers review
- **Back to the requirements:** the elements and their links, as a `needs.json` the site loads

**SWCraft is the bridge from software requirements to AUTOSAR in the V-model.**

<!--
Purpose: the V-model picture: SWCraft sits where software requirements turn into AUTOSAR
architecture, and connects both sides of the V.

Talk track:
1. Left branch of the V: the software requirements come in as a `needs.json`.
2. The architecture is the model; each element says which requirement it satisfies, at which
   version.
3. Down the V: the model generates the ARXML the AUTOSAR toolchain consumes. `swcraft validate` checks
   it against the AUTOSAR schema. The schema is licensed and SWCraft ships none; without one on the
   machine the check is structural, and the output says so.
4. Across the V: `swcraft generate test-tables` (the panel's *Test Tables*) writes what testers
   verify: which component runs where, in which task, how often, on which core. One row per thing to
   verify, every value computed from the model, nothing written by AI.
5. And back: every element with a link goes into the Sphinx-Needs build as a `needs.json`. An element nothing links is not in it.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/index.md` (ARXML, diagrams and the requirements file are what SWCraft generates; no
  AUTOSAR schema is shipped, and what the check does without one)
- `docs/guide/cli.md` § *Importing requirements* (reads a Sphinx-Needs `needs.json`) and the section on
  publishing the architecture (what the file back holds)
- `docs/guide/test-tables.md` (the command, the two grouped tables, CSV, computed from the model)
-->

---

<!-- _class: compact tall -->

# Sphinx-Needs lets each project choose its own names

```yaml
# swcraft.yaml: your answers, saved by the import
types:
  sgoal: requirement
  swreq: requirement
  test: not imported
asil:
  safety: {}            # the field that holds the ASIL
parent: [parent]
document: [document]
status:
  status:
    approved: kept
context: [rev]          # kept with each requirement
```

- Each project can define its own types and fields; in SWCraft the names are fixed
- So the first import asks once, in a **form**: `swreq` is a requirement, `safety` holds the ASIL
- The answers stay in `swcraft.yaml`; the next delivery asks only about what is new

**You keep your names; SWCraft learns them once.**

<!--
Purpose: say why SWCraft asks. Sphinx-Needs lets each project define its own types and fields, while
the names in SWCraft's model are fixed; so it learns once which is which, and joining the chain costs
the Sphinx-Needs project almost nothing.

Talk track:
1. Sphinx-Needs lets each project define its own types and fields: one writes `swreq` and `safety`,
   another something else. The names in SWCraft's model are fixed, so it has to learn once which is
   which. The project keeps its vocabulary, here `swreq`, `sgoal`, `safety`, `rev`, `parent`. The panel's
   *Import Requirements* shows the types and fields it found in the file, and the architect ticks what
   each one is. The excerpt is what the import then keeps in `swcraft.yaml`.
2. There is a summary before the import, and nothing is written until the architect clicks *Import*.
   The import stores the answers together with the requirements.
3. A later delivery asks nothing, unless it brings something new: a new type, a new status value, a
   renamed field.
4. The way back: `swcraft generate needs` writes `dist/needs.json`. The Sphinx-Needs project adds one
   block to its `conf.py` and loads the file as external needs. It installs nothing of SWCraft's in
   its build.
5. Optional: a section with a `needtable` lists the architecture on the requirements site; the
   "satisfied by" lines on each requirement come from the `conf.py` block alone.
6. If asked about the command line: the same questions come as lines to add to `swcraft.yaml`, and
   nothing is imported until they are answered.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *Importing requirements* (the form, the summary, when the answers are
  stored)
- `docs/guide/cli.md` § *Importing requirements* (asks once, the answers in `swcraft.yaml`, what comes
  back as a question) and the section on publishing the architecture (the `conf.py`
  block, nothing to install)
- The YAML: the source's entry under `requirements_import` in `swcraft.yaml` after importing delivery
  1.0 (its `project` and `file` lines left out; the comments are the slide's);
  `demos/requirements-exchange/team/conf.py` (the block between the two markers)
- The Sphinx-Needs documentation, 9.4.0, § *Configuration*: `needs_types` (a project's own need types,
  in place of the default ones), `needs_fields` and `needs_links` (its own fields and link types):
  https://sphinx-needs.readthedocs.io/en/latest/configuration.html
The requirements sites were built with Sphinx-Needs 9.2.0 and Sphinx 9.0.4 only.
-->

---

<!-- _class: compact -->

# The architect never changes a requirement, only adds links

```yaml
# requirements/SWR-THP-003.yaml: from the authors
description: When the brake temperature exceeds 600 degC, the thermal
  protection shall reduce the permitted brake action.
version: 1  # goes up when the text changes

# swc/application/BrakeThermalProtection.yaml: from the architect
- name: EvaluateThermalProtection
  satisfies:
  - SWR-THP-003@1
```

- The requirement stays as its authors wrote it
- The architect writes the link into the component, never into the requirement
- If a requirement has to change, its authors change it in the next delivery

**Requirements keep one source of truth: their authors.**

<!--
Purpose: who writes what: the authors write the requirement, the architect writes the link.

Talk track:
1. Two files of the model. The first came with the delivery, and its text is the authors' text. The
   second is the architect's own component.
2. The link is one line in the component's file, under `satisfies`: this runnable answers for
   SWR-THP-003 at version 1. *Write* adds such lines and touches no requirement file.
3. The authors change a requirement in their own project; the next delivery brings the change, and the
   import overwrites the requirement in the model.
4. If asked what else is in the requirement's file: `source: external` says that its authors own it,
   `baseline` names the delivery, and `delivered` holds what the authors' tool wrote, under its own
   names: always the type and the status, and each field the form's answer keeps, here `rev`.
5. If asked what `@1` means: it names the field `version` above, which SWCraft counts itself; it is not
   the authors' `rev`. A link is confirmed against it. It goes up when the title, the text, the level,
   the type or the parents change. A new status, document or `rev` alone does not raise it.
6. If asked what happens when the authors drop a requirement: the next import removes it. One case is
   different: a requirement another one still derives from stays as a placeholder. A status value
   removes a requirement only when the form's answer says so.
7. If asked where a requirement came from: `import_source` names the Sphinx-Needs project. `revision`
   is a field of its own, read only from a key spelled exactly `revision`; this project writes `rev`,
   so it stands under `delivered`.
8. Be precise if asked: SWCraft does not lock the file. "Nothing refuses an edit of an external
   requirement; the importer's workflow is what keeps it read-only", in the guide's words. The next
   import that differs overwrites an edit made by hand.
9. If asked about the architecture's own requirements: the model holds three, marked `source: architecture`:
   design constraints on the load budget of a core, on the safety level of the context both channels run
   in, and on the range of the brake temperature. The architect owns those. The authors' requirements are never changed.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/reference/model/requirements.md` (`version`, `source` with the read-only sentence,
  `baseline`, `revision`, `delivered`, `import_source`)
- `docs/guide/cli.md` § *Importing requirements* (which fields are kept, the revision, a status
  answered `kept` or `removes`, what the import changes)
- `docs/guide/vscode.md` § *Writing the links into the model* (only the `satisfies` lines)
- The YAML: an excerpt of two files under `model/`, `requirements/SWR-THP-003.yaml` and
  `swc/application/BrakeThermalProtection.yaml`, after importing delivery 1.0 and writing the
  walkthrough's links (the other fields and the runnable's other links are left out; the text's line
  break and the comments are the slide's); `model/requirements/`, the files with `source: architecture`
-->

---

<!-- _class: compact tall -->

# The AI proposes links, for a whole document

<img class="shot" src="requirements-exchange-presentation/propose.png" width="1060" alt="VS Code with the Link Requirements tab, document SRS Thermal Protection: six requirements the AI proposes for the runnable EvaluateThermalProtection, the first two in view, and the button Approve 6 links">

- You ask once per document; the AI answers for **every requirement** in it

**The AI proposes; nothing is in the model yet.**

<!--
Purpose: the links to model elements start with a proposal, not with a search by hand.

Talk track:
1. The tab is *Link Requirements*. *Propose links* on a document puts a prompt into the chat of the AI
   assistant you already use: GitHub Copilot, Codex, Claude Code or Kiro. You send it yourself.
   With Codex the prompt is on the clipboard: paste it first.
2. SWCraft hands the assistant the document's requirements and the model's components, ports and
   runnables. The assistant must answer for each requirement: the element obliged to fulfil it, or
   several, or no element, or unclear with candidates.
3. The picture is VS Code with the document *SRS Thermal Protection*, 12 requirements. The AI's answers
   stand grouped by element, on the left. Six requirements are proposed for one runnable,
   `BrakeThermalProtection.EvaluateThermalProtection`; the first two are in view, the others follow
   below. The second one, SWR-THP-003, is the one we follow.
4. You read each requirement's text beside the element proposed for it: *About this runnable* is the
   element's own description from the model.
5. If asked about large groups: when the AI proposes more than 50 requirements of a document for one element and gives
   them topics, the tab shows them topic by topic. Our document is small, so the picture has no topics.
6. Say it before you are asked: the requirements' texts and the elements' names and descriptions go to
   the provider of the model your assistant runs on. Whether that is allowed is your company's
   decision.
7. Without an assistant, you choose each element by hand in the same tab.
8. If asked whether the AI can say that no element fits: yes. Such requirements stand in a group of their
   own, *No element*, and a person confirms it.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *Proposals from your AI agent* (the prompt, never sent; what the agent must
  answer; what it is sent), § *A group of proposals*, § *A large group, topic by topic*, § *Linking by
  hand*
- The picture: the whole VS Code window with the *Link Requirements* tab of SWCraft 0.27.0 on this showcase
  after importing delivery 1.0, with the saved proposals of `demos/requirements-exchange/proposals/`
-->

---

<!-- _class: compact tall -->

# The person decides

<img class="shot" src="requirements-exchange-presentation/decide.png" width="800" alt="VS Code with the Link Requirements tab, document SRS Driver Information: the unclear requirement SWR-DRV-005 with its text and the three runnables the AI offers, a reason under each">

- Here three components add to the delay; the person picks the display, where the limit must hold

**The AI leaves open what a text does not settle; the person decides.**

<!--
Purpose: say plainly what the person is there for.

Talk track:
1. Before anything is written, the person approves group by group: reads the texts, takes out what does
   not belong with *Not here*, and approves the rest with one click. The requirements the AI marked
   unclear come last, one at a time.
2. This is SWR-DRV-005: "The brake temperature shown to the driver shall not be older than 200 ms."
   The value takes three steps: the sensor publishes it every 50 ms, the thermal protection passes it on
   in its status every 50 ms, and the display reads that status every 100 ms. Each step adds to its age.
3. So the AI offers three runnables, one of each component, with a reason under each, and leaves the
   choice open. The text names the limit, not who answers for it.
4. The person picks the first, `InstrumentCluster.UpdateThermalStatus`: the driver reads the value on
   the display, so that is where the 200 ms must hold.
5. *No element* is an answer too: the requirement is then for something this model does not hold.
6. An approval is not a link yet. It is kept beside the model, on this computer, until it is written.
7. If asked: the AI may name only components, ports and runnables. An interface or a task is linked by a
   person, with *Another element...*.
8. If asked whether a requirement can have several elements: yes. When the AI names several, the
   requirement stands in the group of each, and each approval is a link. One more element, which the AI did
   not name, is added in the model file.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *A group of proposals* (*Not here*, *Approve N links*), § *Needs your
  decision* (one at a time, candidates with reasons), § *Proposals from your AI agent* (components, ports
  and runnables only), § *Linking by hand* (what *Another element...* lists: no composition), § *Where
  the work is kept*
- The picture: the same tab, the whole window, the three candidates for SWR-DRV-005 of *SRS Driver Information*;
  `demos/requirements-exchange/decisions.json` (the decision)
- The path of the value: `model/connectors/SensorToProtection.yaml` and `ChassisToCluster.yaml`; the
  timing events and the reads and writes of the three runnables in `model/swc/application/`;
  `model/data_types/application/BrakeThermalStatus.yaml` (`temperature`)
-->

---

<!-- _class: compact -->

# Only approved links are written into the model

```yaml
- name: EvaluateThermalProtection
  # ...
  satisfies:
  # ...
  - SWR-THP-001@1
  - SWR-THP-003@1
  # ...
```

- First a preview lists every link; nothing is written until you press **Write**
- Then each element gets its `satisfies` lines, and nothing else changes
- `SWR-THP-003@1` names the requirement **at the version** the person approved
- On the requirements site, the requirement then says what satisfies it

**An AI proposal becomes a link only after a person approves it.**

<!--
Purpose: the links arrive in the model: the trace from a requirement to the element that fulfils it.

Talk track:
1. *Write N approved to the model...* opens a preview, the links by element. *Write* writes exactly the
   plan you read; if something changed in between, it refuses and writes nothing.
2. The result is plain text in the element's own file, and it goes through Git like any change. Here
   the runnable `EvaluateThermalProtection` lists SWR-THP-003 at version 1. A component, a port, a
   runnable, an interface, a task or a hardware element can carry such a line.
3. In the walkthrough 44 of the 46 new software requirements are linked. The other two ask for
   something this model does not hold: the brake lights, and the authenticity of software updates.
4. The build writes the element into `dist/needs.json` with its file, `swcraft_path`
   (`swc/application/BrakeThermalProtection.yaml`). On the requirements site SWR-THP-003 lists it
   under "satisfied by", and a click opens that YAML file in VS Code, when the project is open there
   with the SWCraft extension. The id it shows, `RUN-efdf02c5-...`, is the runnable kind's prefix and
   the runnable's UUID, so the link survives a rename.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *Writing the links into the model* (the preview, *Write*, only the
  `satisfies` lines)
- `docs/guide/cli.md`, the section on publishing the architecture (`swcraft_path`, the need
  ids, the link into VS Code)
- The YAML: `model/swc/application/BrakeThermalProtection.yaml` after the walkthrough's links are written
  (shortened where `# ...` stands); the ready-made requirements site of delivery 1.0 (SWR-THP-003's
  "satisfied by" line); `demos/requirements-exchange/decisions.json` and `proposals/` (which two have no
  element)
-->

---

<!-- _class: compact tall -->

# A requirement changes: SWCraft asks to check its links

<img class="shot" src="requirements-exchange-presentation/changed.png" width="798" alt="VS Code with the Link Requirements tab, document SRS Thermal Protection: SWR-THP-003 with its new text, 650 degC, changed since it was linked to BrakeThermalProtection.EvaluateThermalProtection, and that runnable as candidate 1">

- The authors raise the threshold from 600 to 650 degC; the component may still be built for 600
- The architect checks it and confirms the link, or corrects it in the model

**When a requirement's text changes, SWCraft asks about every link to it.**

<!--
Purpose: why a link carries a version: when the requirement moves, a person looks at the component again.

Talk track:
1. Why it matters: a link kept by hand keeps looking right after the requirement moved. The requirement
   now says 650, the component may still reduce the brake action at 600, and nothing shows it.
2. The picture is *Link Requirements* after the import of delivery 1.1. The link was made against version
   1; the new text raised the requirement to version 2, so SWCraft asks about the link again.
3. SWCraft asks for the check. It does not judge whether the component fits 650; the architect does.
4. If the runnable is still the right one, the architect approves it again and writes. The link becomes
   `SWR-THP-003@2`, and after the next build and handover the requirements site shows it confirmed.
5. If it is not, the architect corrects the link in the model: edits the component's file, removes the
   old link there, and links the right element. For a changed link the tab offers only the same element
   again.
6. If asked where else it shows: the import report lists the link under "Links now needing confirmation",
   `check-model` warns about it until it is confirmed, and the requirements site says "satisfied by
   (unconfirmed)".
7. If asked which changes count: the title, the text, the level, the type and the parents. A new status or
   `rev` alone is named in the import report and asks for nothing.
8. If asked what else the delivery changes: it drops one requirement, the brake lights, and the 51 others
   only move to delivery 1.1.
9. If asked what happens to the links of a removed requirement: the import report names each of them, and
   `check-model` reports it as an error until someone removes it from the model.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *Needs your decision* (linked at an older version)
- `docs/guide/cli.md` § *Importing requirements* (the version raised, the report's sections) and the section on
  publishing the architecture (confirmed or unconfirmed)
- The picture: the walkthrough's step *Confirm the link* in VS Code with SWCraft 0.27.0, the whole window; the
  import report of delivery 1.1 on the linked model; the ready-made requirements sites
  `sites/1.1-unconfirmed/` and `sites/1.1-confirmed/`
-->

---

<!-- _class: compact tall -->

# One page shows where the chain breaks

<img class="shot" src="requirements-exchange-presentation/traceability.png" width="693" alt="VS Code with the Traceability tab, Not linked pressed: 54 of 56 requirements are linked to the architecture; 53 linked, 1 to confirm again, 2 not linked; below, the bands from the documents to the components, an unlinked one in red">

- One click shows the requirements that are not linked yet

**What is not linked yet is in plain sight.**

<!--
Purpose: the overview after linking: what is linked, what is not, and where a chain ends.

Talk track:
1. This is VS Code: the *Traceability* tab, *Model > Traceability* in the SWCraft panel, after delivery
   1.0 is linked and built. *Not linked* is pressed.
2. The page draws where the requirements go: the documents on the left, the components on the right, a
   wider band for more links. The red band leads to no component: further down it ends at *Not linked*.
3. Two requirements are left, the brake lights and the authenticity of software updates. This model has
   no brake lights and no software update, so both stay open. That is a finding: either something is
   missing in the architecture, or the requirement belongs somewhere else.
4. Further down the page lists the two. A click on a row opens that requirement's chain, from its parent
   down to a port or runnable, with a gap where it breaks.
5. The page is also one file, `dist/trace.html`, which the build writes; any browser opens it.
6. If asked for the numbers: of the 56 requirements in the model, 53 are linked, 2 are not, and 1 waits for
   confirmation. That one belongs to the showcase's model from the start, and the walkthrough leaves it.
7. Be precise if asked: the page shows, it does not check. No number on it is a verdict; `swcraft
   validate` is the gate.

[Sources, checked against the SWCraft 0.27.0 guide]
- `docs/guide/vscode.md` § *Traceability*, § *What the page shows* (the three counts, the picture, a
  requirement's chain, no verdict), § *The file outside VS Code* (one file, loads nothing)
- The picture: the whole VS Code window with SWCraft 0.27.0 on this showcase, after the walkthrough's
  step 3; nothing cut out or drawn in
-->

---

<!-- _class: compact -->

# One chain, three roles

<svg viewBox="0 0 1140 440" width="1140" height="440" role="img" style="display:block;margin:10px auto 10px;font-family:inherit" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="rx-arrow-chain" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0969da"/></marker></defs>
<rect x="5" y="115" width="272" height="210" rx="10" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="141" y="195.5" font-size="22" text-anchor="middle" font-weight="bold" fill="#1f2328">requirement authors</text>
<text x="141" y="229.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">see on their own site</text>
<text x="141" y="254.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">which requirements are linked</text>
<rect x="461" y="25" width="300" height="390" rx="10" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="611" y="195.5" font-size="22" text-anchor="middle" font-weight="bold" fill="#1f2328">architects</text>
<text x="611" y="229.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">link requirements to components,</text>
<text x="611" y="254.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">see what is not linked yet</text>
<rect x="861" y="25" width="274" height="170" rx="10" fill="#f6f8fa" stroke="#d0d7de" stroke-width="1.5"/>
<text x="998" y="85.5" font-size="22" text-anchor="middle" font-weight="bold" fill="#1f2328">AUTOSAR tools</text>
<text x="998" y="119.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">read the architecture</text>
<text x="998" y="144.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">as ARXML</text>
<rect x="861" y="245" width="274" height="170" rx="10" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="998" y="305.5" font-size="22" text-anchor="middle" font-weight="bold" fill="#1f2328">testers</text>
<text x="998" y="339.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">get tables of what runs where,</text>
<text x="998" y="364.5" font-size="18" text-anchor="middle" font-weight="normal" fill="#1f2328">and how often</text>
<path d="M277,185 H457" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-chain)"/>
<text x="369" y="173" font-size="16" text-anchor="middle" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">needs.json</text>
<path d="M461,267 H281" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-chain)"/>
<text x="369" y="255" font-size="16" text-anchor="middle" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">needs.json: links</text>
<path d="M761,110 H857" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-chain)"/>
<text x="811" y="98" font-size="16" text-anchor="middle" font-weight="normal" fill="#1f2328" font-family="SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace">ARXML</text>
<path d="M761,330 H857" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-chain)"/>
<text x="811" y="318" font-size="16" text-anchor="middle" font-weight="normal" fill="#1f2328">test tables</text>
</svg>

**One chain, from the requirements to AUTOSAR and to the testers.**

<!--
Purpose: the benefit per role in one chain.

Talk track:
1. Requirement authors see the links on the site they already read, from their own build, without
   opening the architecture tool.
2. Architects get the requirements under version control in the model, and a list of what is open
   (*Link Requirements*, the traceability page, `check-model`) instead of a spreadsheet.
3. Testers get the test tables: components with their runnables, and tasks with their entries, each row
   keyed by one element's UUID. A component's row also names the requirements linked to the component
   itself. The testers fill their own columns (verification method, comment, accepted); SWCraft
   regenerates the tables from the model and joins those columns back by each row's UUID. A row they
   accepted or rejected whose facts changed since is marked `stale`. The testers' files are never
   written.
4. If asked: SWCraft links no tests. The tables are a view of the model, not verification evidence; an
   accepted row is the testers' statement, not SWCraft's.
5. If asked whether "linked" means implemented or tested: no. It means that every link naming the
   requirement is confirmed at its version. The traceability page checks nothing, and no count on it is a
   verdict.

[Sources] the slides before; `docs/guide/vscode.md` of SWCraft 0.27.0, § *What the page shows* (what *Linked*
means); `docs/guide/test-tables.md` of SWCraft 0.27.0 (the two grouped tables and
their columns, the round trip with the testers' folder, `stale`, what the tables do not say).
-->

---

<!-- _class: vcenter -->

# Try it on the showcase

<svg viewBox="0 0 1140 52" width="1140" height="52" role="img" style="display:block;margin:10px auto 18px;font-family:inherit" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="rx-arrow-flow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0969da"/></marker></defs>
<rect x="55" y="4" width="124" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="117" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">import 1.0</text>
<path d="M183,26 H209" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="213" y="4" width="128" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="277" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">AI proposes</text>
<path d="M345,26 H371" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="375" y="4" width="98" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="424" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">approve</text>
<path d="M477,26 H503" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="507" y="4" width="76" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="545" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">write</text>
<path d="M587,26 H613" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="617" y="4" width="77" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="655" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">build</text>
<path d="M698,26 H724" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="728" y="4" width="68" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="762" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">site</text>
<path d="M800,26 H826" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="830" y="4" width="124" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="892" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">import 1.1</text>
<path d="M958,26 H984" fill="none" stroke="#0969da" stroke-width="2" marker-end="url(#rx-arrow-flow)"/>
<rect x="988" y="4" width="96" height="44" rx="22" fill="#ddf4ff" stroke="#0969da" stroke-width="1.5"/>
<text x="1036" y="32" font-size="17" text-anchor="middle" font-weight="normal" fill="#1f2328">confirm</text>
</svg>

- **The Vehicle Control showcase**: a synthetic model and requirements
- The AI's proposals come **saved**: you can walk it without an AI assistant
- The requirements sites come ready-made, before and after the links
- On GitHub: `swcraft-dev/swcraft-vehicle-control-showcase`

**The walkthrough page leads you through it, step by step.**

<!--
Purpose: the close: how to see it for yourself.

Talk track:
1. The flow is the walkthrough, in VS Code: import delivery 1.0 and answer the form once; the AI's
   proposals, live or saved; approve group by group, the unclear ones last; look at the preview and
   write; build and open the traceability page; open the ready-made requirements site; import delivery
   1.1; confirm the changed link.
2. The saved proposals are one real run of an AI assistant, its answers kept as they came. A live run gives somewhat
   different ones.
3. The showcase's colleague kit holds the model, both deliveries, the saved proposals, the
   Sphinx-Needs project and its four ready-made sites, and the page `demos/requirements-exchange.md`,
   which is the script. This deck's public copy is in the kit too. SWCraft 0.27.0 is installed beside
   it, from its own archive.
   Where to get it: the kit is `vehicle-control-showcase-kit-0.27.0.zip` on
   https://github.com/swcraft-dev/swcraft-vehicle-control-showcase/releases, and SWCraft's archive for
   your system is on https://github.com/swcraft-dev/swcraft/releases/tag/v0.27.0.
4. On the command line you can import, look at the links and write the approved ones. Approving is done
   in VS Code.
5. Building a requirements site yourself, instead of opening the ready-made one, needs Python 3.11 or
   later and `pip` access to PyPI.
6. The data is synthetic: the requirements and their texts. If asked how many: delivery 1.0 brings 46 new
   software requirements.

[Sources] `demos/requirements-exchange.md` (the steps, the delivery, the sites);
`demos/requirements-exchange/proposals/README.md` (the saved run); `kit/README.md` (what the kit holds);
`docs/guide/install-on-a-workstation.md` (where the two archives are);
`docs/guide/cli.md` of SWCraft 0.27.0, § *Requirement links* (`links view` and `links apply`).
-->
