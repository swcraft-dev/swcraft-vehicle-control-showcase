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

<!-- _class: vcenter -->

# Architecture as Code in the Sphinx-Needs world

## Links added, requirements never changed

Konstantin Tarandevich · December 2026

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

---

<!-- _class: compact tall -->

# The AI proposes links, for a whole document

<img class="shot" src="requirements-exchange-presentation/propose.png" width="1060" alt="VS Code with the Link Requirements tab, document SRS Thermal Protection: six requirements the AI proposes for the runnable EvaluateThermalProtection, the first two in view, and the button Approve 6 links">

- You ask once per document; the AI answers for **every requirement** in it

**The AI proposes; nothing is in the model yet.**

---

<!-- _class: compact tall -->

# The person decides

<img class="shot" src="requirements-exchange-presentation/decide.png" width="800" alt="VS Code with the Link Requirements tab, document SRS Driver Information: the unclear requirement SWR-DRV-005 with its text and the three runnables the AI offers, a reason under each">

- Here three components add to the delay; the person picks the display, where the limit must hold

**The AI leaves open what a text does not settle; the person decides.**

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

---

<!-- _class: compact tall -->

# A requirement changes: SWCraft asks to check its links

<img class="shot" src="requirements-exchange-presentation/changed.png" width="798" alt="VS Code with the Link Requirements tab, document SRS Thermal Protection: SWR-THP-003 with its new text, 650 degC, changed since it was linked to BrakeThermalProtection.EvaluateThermalProtection, and that runnable as candidate 1">

- The authors raise the threshold from 600 to 650 degC; the component may still be built for 600
- The architect checks it and confirms the link, or corrects it in the model

**When a requirement's text changes, SWCraft asks about every link to it.**

---

<!-- _class: compact tall -->

# One page shows where the chain breaks

<img class="shot" src="requirements-exchange-presentation/traceability.png" width="693" alt="VS Code with the Traceability tab, Not linked pressed: 54 of 56 requirements are linked to the architecture; 53 linked, 1 to confirm again, 2 not linked; below, the bands from the documents to the components, an unlinked one in red">

- One click shows the requirements that are not linked yet

**What is not linked yet is in plain sight.**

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

