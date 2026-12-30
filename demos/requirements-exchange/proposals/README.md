# The AI's saved proposals

These five files are the answer of one real run. An AI assistant read the 46 software requirements of
delivery 1.0, document by document. For each one it proposed an element of the model, several elements
where the requirement obliges each of them, no element, or two or three elements to choose from where
it could not tell which one is meant.

- Client: Claude Code 2.1.358.
- Model: `claude-opus-5-6`.
- Date: 2026-12-30.
- Prompt: the text SWCraft's *Propose links* writes for a document, and nothing else.

The AI's answers are kept as they came. One thing in the files is not the run's own: the `token`, a
random number SWCraft gives each document it hands to the assistant. Here it is a plain number, because
a scan for leaked secrets takes a random one for a key. It is no part of an answer.

## What the AI leaves to the person

- It leaves a requirement open where the text does not settle which element is meant.
- It may name only components, ports and runnables. Where an interface or a task is the right place,
  a person chooses it.

## Use them without an assistant

1. Import delivery 1.0 first. The proposals belong to the texts of that delivery.
2. In a terminal in the project folder, copy the five files into `requirement-links/`, the folder
   where SWCraft keeps proposals and approvals:

   ```text
   mkdir requirement-links
   cp demos/requirements-exchange/proposals/*.proposals.json requirement-links/
   ```

   The same two lines work in PowerShell. If the folder is there already, leave out the first line.
   Files of the same name in it are replaced.
3. Press *Model → Link Requirements* in the SWCraft panel. The proposals are there as if the
   assistant had just made them.

A proposal is not a link. A person reads the proposals, approves them group by group and decides what
the AI left open. Only then does **Write** put the links into the model.

The decisions this walkthrough takes, each with its reason, are in
[`decisions.json`](../decisions.json).

## A run of your own

With an assistant, *Propose links* makes new proposals. They will be somewhat different from these:
another element here and there, other groups, other reasons.
