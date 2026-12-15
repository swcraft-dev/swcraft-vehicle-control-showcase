"""Stage the README picture's recorded change and print the review text the review tab shows.

Run by the SWCraft installation's own interpreter (``scripts/render_readme_picture.py`` starts it
with ``-I``), never by the repository's Python: it imports ``swcraft_tools``. The change is staged
through the editing engine on the project the manifest names, which must be a temporary copy: a
host review boundary captures the text of the proposal and rejects it, so nothing is committed.
The text is built as the review tab builds it: removed elements summarised, every value whole.

Exit 0 with the text on standard output; exit 1 with the engine's answer on standard error when
the change was not staged for review (discover failed, the model refuses the change, or the
engine asked nobody), and with one line when the change file cannot be read, is not a JSON object
or lacks its intent or operations, so a model change that breaks the recorded change stops the
picture instead of drawing another one; exit 2 with a usage line on a wrong argument count.

Usage::

    <installation>/bin/python -I scripts/readme_review_stage.py <copy>/swcraft.yaml <change.json>
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

from swcraft_tools.editing import engine
from swcraft_tools.editing.authorization import ApprovalDecision
from swcraft_tools.editing.delta import summarize_removed_elements
from swcraft_tools.editing.plan_review import ReviewLimit, change_set_review

#: What the recorded change must hold for the engine.
REQUIRED = ("intent", "operations")


def stage(manifest: str, change: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """Stage *change* on the project at *manifest*; return the captured review texts and the answer."""
    texts: list[str] = []

    def review(proposal: Any) -> ApprovalDecision:
        # The review tab is a panel that scrolls, so it takes every value whole.
        shown = replace(proposal, delta=tuple(summarize_removed_elements(proposal.delta)))
        texts.append(change_set_review(shown, ReviewLimit(), value_budget=None).text)
        return ApprovalDecision(change_set_id=proposal.change_set_id, baseline=proposal.baseline, approved=False)

    discovered = engine.handle_request({"operation": "discover"}, project=manifest)
    if "baseline" not in discovered:
        return texts, discovered
    request = {
        "operation": "change_set",
        "baseline": discovered["baseline"],
        "intent": change["intent"],
        "operations": change["operations"],
    }
    answer = engine.handle_request(request, project=manifest, host=engine.HostChannel(review=review))
    return texts, answer


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: readme_review_stage.py <swcraft.yaml> <change.json>", file=sys.stderr)
        return 2
    try:
        change = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"the recorded change cannot be read: {error}", file=sys.stderr)
        return 1
    if not isinstance(change, dict):
        print("the recorded change is not a JSON object", file=sys.stderr)
        return 1
    missing = [key for key in REQUIRED if key not in change]
    if missing:
        print(f"the recorded change lacks {', '.join(missing)}", file=sys.stderr)
        return 1
    texts, answer = stage(argv[0], change)
    if len(texts) != 1:
        print(json.dumps(answer, indent=2, sort_keys=True), file=sys.stderr)
        return 1
    sys.stdout.buffer.write(texts[0].encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
