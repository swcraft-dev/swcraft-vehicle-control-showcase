# Test tables

The test team verifies the software against the architecture: which component runs where, in which
task, at which period, on which core. SWCraft writes that part of the model as **test tables** —
plain CSV files, one row per thing to verify — and the test team adds its own columns beside SWCraft's:
how it verifies a row, a comment, and whether it accepts the row. SWCraft never writes into the team's
files. When the team hands its folder back, SWCraft generates the tables again from the current model
and joins the team's columns to the new rows, row by row. A row whose facts changed since the team
looked at it is marked **`stale`**, so a review is never carried silently over a change it did not see.

This page shows that round trip on this project, with a test team's folder that is already here.

## What the project holds

A synthetic **test team** reviewed the tables of **last week's model** and handed its folder back. The
folder is committed: `demos/test-tables/annotations/`, the two tables as the team saved them —
SWCraft's columns as they were generated, and the team's filled in. The tables are grouped:
`components.csv` has a row per component type followed by a row per runnable of that type, and
`scheduling.csv` a row per task followed by a row per entry of the task's list of runnables. Each row
begins with its identity twice: `row_id`, by names — the part before its first `:` names the row's
kind, `component`, `runnable`, `task` or `entry` — and `row_uuid`, the UUID of the one element the row
stands for. SWCraft joins the team's columns to a row by `row_uuid`, so a row keeps its review when an
element is renamed:

- every row has the team's `verification_method` (one per row kind: a review of the component's
  configuration, a timing measurement on the target, an inspection of the generated OS configuration,
  an inspection of the generated RTE and OS configuration) and `accepted` set to `yes`;
- one row is **rejected** — `accepted` is `no` — with the team's comment: the runnable row of
  `BrakeThermalProtection`'s `InitThermalProtection`, which is mapped to no task, so the team has no
  schedule to verify.

Since last week, the model changed in two ways:

1. `DiagnosticManager` gained the runnable **`ConfirmSnapshotStored`**: the snapshot write to the
   non-volatile storage is now asynchronous, and this runnable is started when the write returns. It
   is mapped into `Task_100ms`, third in the task's list, ahead of `InstrumentCluster`'s runnable, and
   is a step of the `thermal_status_display` sequence.
2. `InstrumentCluster`'s runnable was called **`RefreshThermalStatus`** last week; it is
   **`UpdateThermalStatus`** now.

The team, its review and last week's model are synthetic: the folder was written in the repository by
`scripts/generate_test_annotations.py`, which takes a copy of the committed model, undoes the two
changes on the copy and generates the tables there. Nothing of git's history is read.

`.vscode/settings.json` names the folder in the setting `swcraft.testTables.annotations`, so VS Code
already knows where the team's folder is.

## 1. Generate the tables in VS Code

Open the project folder in VS Code. In the SWCraft panel, under *Model*, press **Test Tables** — it is
directly under **Diagrams** (or run *SWCraft: Test Tables* from the command palette).

The first press usually asks for the test team's **annotations folder**. Here it asks nothing: the
committed setting already answers it with `demos/test-tables/annotations`. The press runs
`swcraft generate test-tables` on the model as it is now; while it runs the item reads `running…`,
then `generated` and the time. The command's own lines go to the **SWCraft** output channel.

A tab named **Test Tables** opens. Its top line names the project, the SWCraft release that wrote the
tables and the annotations folder (`demos/test-tables/annotations`), with **Change…** and **Generate**
beside them; under it, each table's counts.

## 2. Read the tab

The tab has three sub-tabs: *Components*, *Scheduling* and *Orphaned annotations*. The rows are
grouped as the files group them: a component type with its runnables, a task with its entries. A group
row is bold, with a control at its left that folds its rows away and opens them again. A child row is
indented under its group and labelled short — a runnable by its name, an entry as `N. <occurrence> :
<runnable>`, its place in the task's list first; hold the pointer over the label to read the full
`row_id`. The tab draws no `position` column — the label carries the place — while the file keeps it.

Each row is coloured by its own review state — accepted green, `stale` orange, rejected red, a row
nobody has reviewed left plain — and its `review_state` cell names the state in words. A group and its
rows are reviewed one by one, so a group row can be accepted while one of its rows is `stale`. The
header and the first column, `row_id`, stay in place while you scroll. Hold the pointer over a
shortened cell to read it whole, or over a column header to learn whose column it is: SWCraft's or the
test team's.

**The tab is read-only, on purpose.** The tables are generated from the model, like the diagrams: to
change a row you change the model and press **Test Tables** again. Nothing in the tab can be typed
into, and saving a model file does not redraw it — a press does.

What this project shows:

| Table | Rows | Accepted | `stale` | Rejected | Not reviewed |
|---|---|---|---|---|---|
| *Components* | 16 | 13 | 1 | 1 | 1 |
| *Scheduling* | 11 | 9 | 1 | 0 | 1 |

and **no** orphaned annotation. Row by row:

- **`stale`** — two rows, and each keeps the team's `yes`: SWCraft flags the verdict, it does not
  clear it.
  - `runnable:InstrumentCluster:UpdateThermalStatus` on *Components*, the renamed runnable. The
    team's annotation names it `RefreshThermalStatus`, but it carries the runnable's `row_uuid`, and
    the rename kept the runnable's UUID: the annotation joins the row under its new name. The row is
    `stale` because the runnable declares no `symbol`, so its name is its entry point, and a new entry
    point is a changed fact.
  - `entry:Task_100ms:InstrumentCluster:UpdateThermalStatus` on *Scheduling*, the same runnable's
    entry in `Task_100ms`. The rename alone would not turn it `stale`: an entry row hashes no symbol,
    and it names the runnable by its UUID. It is `stale` because its place in the task's list moved
    from 3 to 4 when `ConfirmSnapshotStored` was listed ahead of it — its `position` changed, and in
    the tab its label now begins `4.`.
- **Rejected** — `runnable:BrakeThermalProtection:InitThermalProtection` on *Components*, with the
  team's comment. Its facts have not changed, so the verdict still stands.
- **Not reviewed** — the two rows of the new runnable, which nobody has reviewed:
  `runnable:DiagnosticManager:ConfirmSnapshotStored` on *Components* and
  `entry:Task_100ms:DiagnosticManager:ConfirmSnapshotStored` on *Scheduling*.

The *Orphaned annotations* sub-tab is empty: every annotation of the team found its row. Every other
row is accepted: its facts are the ones the team accepted. That includes the group rows of
`DiagnosticManager`, `InstrumentCluster` and `Task_100ms`: a group row hashes none of its child rows,
so a runnable added or renamed, or an entry added to a task, leaves the group's verdict as it was.

What other changes would do: changing a period or a priority keeps the row and turns its verdict
`stale`. Moving an entry to another task keeps its row only when the move keeps the entry's UUID —
through the assistant, the new entry states the old entry's `uuid`. Then the moved entry's row turns
`stale` (its task changed), and so does every entry row of either task whose place in its list
shifted, and the runnable's row (its `mapped` line changed); both task rows keep their verdicts. A
move that does not state the UUID is a new entry: names never stand for a move. Removing an element
and creating it again gives it a new UUID, so its rows are new and their old annotations become
orphans.

## 3. What the test team does next

The tables to hand over are in `dist/test-tables/`. The team takes them and:

- **the two `stale` rows**: looks at each row's new facts — `UpdateThermalStatus`'s new name, its
  entry's new place in `Task_100ms` — and, if it still accepts the row, clears the row's
  `accepted_facts_hash` cell. The next generation then takes the row's current facts as the ones the
  verdict refers to, and the row is accepted again. Changing `accepted` alone is not enough;
- **the two new rows**: fills `verification_method` and `accepted` as for any row;
- **the rejected row**: stays rejected until the architect maps `InitThermalProtection` to a task, or
  the team changes its verdict.

They hand the folder back; the architect replaces `demos/test-tables/annotations/` with it (or keeps it
anywhere outside `model/`, `dist/` and `views/`) and presses **Test Tables** again. SWCraft only reads
the team's folder: after a run its files are byte for byte what they were.

To point at another folder, press **Change…** at the top of the tab: it asks again — the folder in use
offered first, marked *last used*, then *Choose a folder…* and *None yet (no annotations)* — and stores
the answer in `.vscode/settings.json`.

## On the command line

The same tables, from the project folder (the line is the same in Command Prompt, PowerShell and a
POSIX shell):

```text
swcraft generate test-tables --project swcraft.yaml --annotations demos/test-tables/annotations
```

It writes the four files of `dist/test-tables/` — the two tables, `orphaned-annotations.csv` and
`manifest.json` — and prints one line per table and the orphans:

```text
components.csv: 16 rows (13 accepted, 1 stale, 1 rejected, 1 not reviewed)
scheduling.csv: 11 rows (9 accepted, 1 stale, 0 rejected, 1 not reviewed)
Orphaned annotations: 0
```

after a first line naming where it wrote. Without `--annotations`, every row is *not reviewed*. **Build**
neither writes nor needs the tables: generate them when you hand them over.

## What this does not show

- **No verification evidence.** The tables are a view of the model and prove nothing about the
  software. An accepted row is the test team's statement, never SWCraft's, and no table is
  verification evidence.
- **No execution order and no measured time.** `position` is the order in which the task lists its
  runnables, not the order in which they run; `wcet` is the architect's budget, not a measurement.
- **No sequences, data flow or interfaces**: the two tables carry the components with their runnables,
  and the tasks with their entries, only.
- **The team's review is synthetic**, written by a script for this demonstration, and so is last
  week's model.
