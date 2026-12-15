"""Render the README's picture of a change waiting for review, from the installed SWCraft's own review text.

The picture (``.github/readme/review-a-proposed-change.png``) is a composite. Its stable layer is
``review-frame.png``: the VS Code window with the review tab's title and the Copilot chat beside it.
Over the frame's editor pane goes the review tab's question, laid out as the extension lays it out
(the heading, the meta line, the review text in a ``<pre>`` with the operation words tinted and the
question line bold, the **Approve** and **Reject** buttons; the tab's CSS with VS Code's *Dark
Modern* colours for its theme variables), then the caption box with its words. The tab's waiting
sentence beside the buttons is left out: the caption box covers that part of the pane.

The text is the installed release's own: the recorded change (``review-a-proposed-change.json``:
the intent, the operations, the tab's meta line and the caption) is staged on a temporary copy of
the project by ``scripts/readme_review_stage.py`` under the installation's interpreter (the
``python`` beside ``swcraft`` on ``PATH``, which must answer ``swcraft.yaml``'s pin). A created part
gets a fresh random ``uuid`` at each staging, so :func:`normalise` gives the n-th distinct UUID of
the text a fixed one, and the text is committed as ``review-a-proposed-change.txt``.

Headless Chrome draws the page at 1600 x 1046. Before the screenshot the page's layout is measured
and refused when a line of the review text reaches the caption box, when the text is longer than
the pane holds or when a button lies under the caption box. Chrome's PNG is rewritten with the
same pixels and only the IHDR, sRGB, IDAT and IEND chunks. A PNG is not byte-reproducible across
Chrome releases, so the gate is the text:
``--check`` stages the change again and compares the text, and compares the digests of
``review-a-proposed-change.sources.json`` with the text, the frame, the change file and the
picture, writing nothing. The write replaces the text, the picture and the sidecar.

Exit 0 when written or current; 1 when ``--check`` finds a difference (named on one line each);
2 with one ``Error:`` line when a step fails (no pinned ``swcraft`` with an interpreter beside it,
a file that cannot be read, a change file without what the tab shows, an unreadable PNG), the
recorded change is not staged for review or the layout is refused. Maintainer tooling, not a kit
member; run it when the pin moves and ``tests/test_readme_picture.py`` fails.

Usage::

    python scripts/render_readme_picture.py
    python scripts/render_readme_picture.py --check
    python scripts/render_readme_picture.py --chrome /path/to/chrome
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import string
import struct
import sys
import tempfile
import uuid
import zlib
from pathlib import Path
from typing import Any, NamedTuple

from pinned_swcraft import ToolchainError, copy_project, locate_installation, require_pinned_swcraft, run_command

PROJECT_ROOT = Path(__file__).resolve().parents[1]
README_DIR = PROJECT_ROOT / ".github" / "readme"
STAGE_SCRIPT = Path(__file__).resolve().parent / "readme_review_stage.py"
FRAME = "review-frame.png"
CHANGE = "review-a-proposed-change.json"
TEXT = "review-a-proposed-change.txt"
PICTURE = "review-a-proposed-change.png"
SOURCES = "review-a-proposed-change.sources.json"
#: The files the sidecar holds a SHA-256 of, in its order.
DIGESTED = (TEXT, FRAME, CHANGE, PICTURE)
#: What the staging copy holds: the manifest and the model.
COPIED = ("swcraft.yaml", "model")
DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Box(NamedTuple):
    """A rectangle of the picture, in pixels."""

    left: int
    top: int
    width: int
    height: int


WIDTH, HEIGHT = 1600, 1046
#: The frame's editor pane and the caption box over its old words.
PANE = Box(left=128, top=131, width=832, height=845)
CAPTION = Box(left=826, top=800, width=684, height=146)
#: The gap the review text keeps above the caption box, in pixels.
CAPTION_CLEARANCE = 8

UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")
UUID_NAMESPACE_NAME = "swcraft-showcase-readme/{}"
#: A delta entry's headline: its indent and position, then the operation word (the extension's ``ENTRY_LINE``).
ENTRY_LINE = re.compile(r"^(\s+\d+\. )(create|update|remove)\b")
#: The deepest indent with a hanging-indent rule of its own (the extension's ``DEEPEST_INDENT``).
DEEPEST_INDENT = 40
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
#: An sRGB chunk's one byte: the perceptual rendering intent.
SRGB_INTENT = b"\x00"
#: A PNG chunk's bytes around its data: the length and the type before it, the CRC after it.
CHUNK_OVERHEAD = 12
#: How much of a failed Chrome run's standard error an ``Error:`` line quotes, from its end.
STDERR_TAIL = 400
#: The chunks the picture keeps, one each, in this order.
KEPT_CHUNKS = (b"IHDR", b"sRGB", b"IDAT", b"IEND")
#: What the change file's ``tab`` and ``caption`` must hold for the page.
TAB_KEYS = ("project", "client", "change_set", "waiting_since")
CAPTION_KEYS = ("title", "lines")

#: VS Code's Dark Modern values of the theme variables the tab's CSS reads, at the frame's scale.
DARK_MODERN = {
    "--vscode-font-family": "-apple-system, BlinkMacSystemFont, sans-serif",
    "--vscode-font-size": "14px",
    "--vscode-editor-font-family": "Menlo, Monaco, 'Courier New', monospace",
    "--vscode-editor-font-size": "13px",
    "--vscode-foreground": "#cccccc",
    "--vscode-descriptionForeground": "#9d9d9d",
    "--vscode-editor-background": "#1f1f1f",
    "--vscode-textCodeBlock-background": "#2b2b2b",
    "--vscode-panel-border": "#2b2b2b",
    "--vscode-charts-green": "#89d185",
    "--vscode-charts-blue": "#75beff",
    "--vscode-charts-red": "#f14c4c",
    "--vscode-button-foreground": "#ffffff",
    "--vscode-button-background": "#0078d4",
    "--vscode-button-secondaryForeground": "#cccccc",
    "--vscode-button-secondaryBackground": "#313131",
}

#: The review tab's CSS (the extension's ``REVIEW_STYLE`` and ``FOOT_STYLE``), its ``body`` as the
#: ``.tab`` over the pane; the hover, disabled, warning and narrow-window rules draw nothing here.
TAB_STYLE = """.tab { font-family: var(--vscode-font-family); font-size: var(--vscode-font-size);
  color: var(--vscode-foreground); background: var(--vscode-editor-background);
  margin: 0; padding: 18px 24px 0; display: flex; flex-direction: column; gap: 14px; }
header { display: grid; gap: 4px; }
h1 { margin: 0; font-size: 16px; font-weight: 600; color: var(--vscode-foreground); }
.meta { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 12px;
  color: var(--vscode-descriptionForeground); }
.meta b { font-weight: 500; color: var(--vscode-foreground); }
pre { margin: 0; padding: 14px 16px; border-radius: 4px; overflow-x: auto; white-space: pre-wrap;
  overflow-wrap: break-word;
  font-family: var(--vscode-editor-font-family); font-size: var(--vscode-editor-font-size);
  line-height: 1.5; color: var(--vscode-foreground);
  background: var(--vscode-textCodeBlock-background); border: 1px solid var(--vscode-panel-border); }
pre .ln { display: block; }
pre .q { font-weight: 600; }
pre .op-create { color: var(--vscode-charts-green); }
pre .op-update { color: var(--vscode-charts-blue); }
pre .op-remove { color: var(--vscode-charts-red); }
.actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
button { font: inherit; font-weight: 600; padding: 7px 16px; border: none; border-radius: 3px; }
.approve { color: var(--vscode-button-foreground); background: var(--vscode-button-background); }
.reject { color: var(--vscode-button-secondaryForeground); background: var(--vscode-button-secondaryBackground); }
.foot { display: grid; gap: 10px; background: var(--vscode-editor-background);
  position: sticky; bottom: 0; margin: 0 -24px; padding: 12px 24px;
  border-top: 1px solid var(--vscode-panel-border); }"""

#: The frame's scale: the window was captured larger than VS Code's defaults, and the review text
#: is set a little tighter so the whole delta stays above the caption box.
FRAME_STYLE = """h1 { font-size: 20px; }
.meta { font-size: 14px; }
pre { line-height: 1.4; padding: 12px 16px; }"""

PAGE_STYLE = string.Template("""html, body { margin: 0; width: ${width}px; height: ${height}px; overflow: hidden; background: #000; }
.frame { position: absolute; left: 0; top: 0; width: ${width}px; height: ${height}px; }
.tab { position: absolute; left: ${pane_left}px; top: ${pane_top}px; width: ${pane_width}px;
  height: ${pane_height}px; box-sizing: border-box; overflow: hidden; }
.cap { position: absolute; left: ${cap_left}px; top: ${cap_top}px; width: ${cap_width}px; height: ${cap_height}px;
  box-sizing: border-box; background: rgba(20, 20, 22, 0.94); border-left: 6px solid #e6b422;
  padding: 18px 24px; color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, sans-serif; }
.cap h2 { margin: 0 0 10px; font-size: 30px; font-weight: 600; color: #f0c040; }
.cap ul { margin: 0; padding-left: 22px; }
.cap li { font-size: 24px; line-height: 1.3; }""")

#: Measures the drawn page into ``data-layout`` on ``<body>``, read back from Chrome's ``--dump-dom``:
#: the box of each piece of the review text on each line it takes, how far the tab's content runs
#: past the pane and the review text past the ``<pre>`` (a flex item that shrinks and scrolls rather
#: than push the tab's content down), and the buttons' boxes.
MEASURE_SCRIPT = """<script>
(() => {
  const box = (r) => [r.left, r.top, r.right, r.bottom];
  const text = [], walker = document.createTreeWalker(document.querySelector("pre"), NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const range = document.createRange();
    range.selectNodeContents(node);
    text.push(...[...range.getClientRects()].filter((r) => r.width > 0).map(box));
  }
  const tab = document.querySelector(".tab"), pre = document.querySelector("pre");
  document.body.setAttribute("data-layout", JSON.stringify({
    text, tab_overflow: tab.scrollHeight - tab.clientHeight, pre_overflow: pre.scrollHeight - pre.clientHeight,
    buttons: [...document.querySelectorAll("button")].map((button) => box(button.getBoundingClientRect())),
  }));
})();
</script>"""


class RenderError(ToolchainError):
    """A step of the rendering failed; the message is printed as it is."""


def normalise(text: str) -> str:
    """Return *text* with the n-th distinct UUID replaced by ``uuid5(NAMESPACE_URL, "swcraft-showcase-readme/<n>")``.

    Counting starts at 1, in order of first appearance; every other character is kept.
    """
    fixed: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        found = match.group(0)
        if found not in fixed:
            fixed[found] = str(uuid.uuid5(uuid.NAMESPACE_URL, UUID_NAMESPACE_NAME.format(len(fixed) + 1)))
        return fixed[found]

    return UUID_RE.sub(replace, text)


def staged_text(python: Path, change: Path = README_DIR / CHANGE) -> str:
    """Return the normalised review text of *change*, staged by *python*'s ``swcraft_tools`` on a copy of the project."""
    with tempfile.TemporaryDirectory() as temporary:
        copy = Path(temporary) / "project"
        copy.mkdir()
        copy_project(PROJECT_ROOT, copy, COPIED)
        completed = run_command(
            [str(python), "-I", str(STAGE_SCRIPT), str(copy / "swcraft.yaml"), str(change)],
            "the recorded change's staging",
        )
    if completed.returncode != 0:
        raise RenderError(
            f"the recorded change was not staged for review (exit {completed.returncode}): {completed.stderr.strip()}"
        )
    return normalise(completed.stdout)


def text_html(text: str) -> str:
    """Return *text* as the ``<pre>``'s inner HTML, as the extension's ``textHtml`` writes it with no warning."""
    lines = text.split("\n")
    question = max((index for index, line in enumerate(lines) if line.strip()), default=-1)
    parts = []
    for index, line in enumerate(lines):
        entry = ENTRY_LINE.match(line)
        if index == question:
            shown = f'<span class="q">{html.escape(line, quote=False)}</span>'
        elif entry is not None:
            prefix, operation = entry.group(1), entry.group(2)
            rest = html.escape(line[entry.end():], quote=False)
            shown = f'{html.escape(prefix, quote=False)}<span class="op-{operation}">{operation}</span>{rest}'
        else:
            shown = html.escape(line, quote=False)
        newline = "" if index == len(lines) - 1 else "\n"
        indent = 0 if index == question or not line.strip(" ") else len(line) - len(line.lstrip(" "))
        if indent > 0:
            parts.append(f'<span class="ln i{min(indent, DEEPEST_INDENT)}">{shown}{newline}</span>')
        else:
            parts.append(f"{shown}{newline}")
    return "".join(parts)


def load_change(path: Path = README_DIR / CHANGE) -> dict[str, Any]:
    """Return the recorded change at *path*, refused unless it holds what the tab and the caption show.

    The ``tab`` and the ``caption`` are objects; the tab's values and the caption's ``title`` are
    strings, its ``lines`` a list of strings.
    """
    try:
        change = json.loads(path.read_text(encoding="utf-8"))
        tab, caption = change["tab"], change["caption"]
    except (ValueError, KeyError, TypeError) as error:
        raise RenderError(f"{CHANGE} is not a recorded change: {error!r}") from None
    if not isinstance(tab, dict) or not isinstance(caption, dict):
        raise RenderError(f"{CHANGE} is not a recorded change: its tab and caption are not objects")
    missing = [f"tab.{key}" for key in TAB_KEYS if key not in tab]
    missing += [f"caption.{key}" for key in CAPTION_KEYS if key not in caption]
    if missing:
        raise RenderError(f"{CHANGE} lacks {', '.join(missing)}")
    wrong = [f"tab.{key}" for key in TAB_KEYS if not isinstance(tab[key], str)]
    if not isinstance(caption["title"], str):
        wrong.append("caption.title")
    if not isinstance(caption["lines"], list) or not all(isinstance(line, str) for line in caption["lines"]):
        wrong.append("caption.lines")
    if wrong:
        raise RenderError(f"{CHANGE} holds no text where the page needs it: {', '.join(wrong)}")
    return change


def page_html(text: str, change: dict[str, Any]) -> str:
    """Return the page Chrome draws: the frame, the review tab over its pane, the caption box."""
    indent_style = "\n".join(
        f"pre .i{index} {{ padding-left: {index + 2}ch; text-indent: -{index + 2}ch; }}"
        for index in range(1, DEEPEST_INDENT + 1)
    )
    theme = ".tab { " + " ".join(f"{name}: {value};" for name, value in DARK_MODERN.items()) + " }"
    page = PAGE_STYLE.substitute(
        width=WIDTH, height=HEIGHT,
        pane_left=PANE.left, pane_top=PANE.top, pane_width=PANE.width, pane_height=PANE.height,
        cap_left=CAPTION.left, cap_top=CAPTION.top, cap_width=CAPTION.width, cap_height=CAPTION.height,
    )
    tab, caption = change["tab"], change["caption"]
    meta = "".join(
        f"<span>{label} <b>{html.escape(value)}</b></span>"
        for label, value in (
            ("Project", tab["project"]),
            ("Client", tab["client"]),
            ("Change set", tab["change_set"]),
            ("Waiting since", tab["waiting_since"]),
        )
    )
    lines = "".join(f"<li>{html.escape(line)}</li>" for line in caption["lines"])
    style = "\n".join((theme, TAB_STYLE, indent_style, FRAME_STYLE, page))
    return "\n".join(
        (
            '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">',
            f"<style>\n{style}\n</style>\n</head>\n<body>",
            f'<img class="frame" src="{FRAME}" alt="">',
            '<div class="tab">\n<header>\n<h1>Change set waiting for your decision</h1>',
            f'<div class="meta">{meta}</div>\n</header>',
            f'<pre id="text">\n{text_html(text)}</pre>',
            '<div class="foot">\n<div class="actions">',
            '<button type="button" class="approve">✓ Approve</button>',
            '<button type="button" class="reject">✕ Reject</button>',
            "</div>\n</div>\n</div>",
            f'<div class="cap"><h2>{html.escape(caption["title"])}</h2><ul>{lines}</ul></div>',
            "</body>\n</html>\n",
        )
    )


def chrome_command(chrome: str, profile: Path, *mode: str) -> list[str]:
    """Return headless Chrome's command line for *mode*, at the picture's size and scale 1."""
    return [
        chrome,
        "--headless=new",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--window-size={WIDTH},{HEIGHT}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        f"--user-data-dir={profile}",
        *mode,
    ]


def layout_problems(layout: dict[str, Any]) -> list[str]:
    """Return what is wrong with the measured *layout*: covered text, cut-off text, a covered button.

    The tab's foot is sticky, so a button stays inside the pane even when the text runs past it;
    that overflow is ``tab_overflow``. The ``<pre>`` shrinks to what the pane leaves it and scrolls
    the rest of the text out of sight; that overflow is ``pre_overflow``.
    """
    problems = []
    caption_left, caption_top = CAPTION.left, CAPTION.top
    covered = [
        bottom for _, _, right, bottom in layout["text"] if bottom > caption_top - CAPTION_CLEARANCE and right > caption_left
    ]
    if covered:
        problems.append(f"the review text reaches the caption box down to y={max(covered):.0f} (its top y={caption_top})")
    if layout["tab_overflow"] > 0 or layout["pre_overflow"] > 0:
        problems.append("the review text is longer than the pane holds")
    for left, top, right, bottom in layout["buttons"]:
        if right > caption_left and bottom > caption_top:
            problems.append(f"a button at x={left:.0f}, y={top:.0f} is under the caption box")
    return problems


def measure(chrome: str, page: Path, profile: Path) -> dict[str, Any]:
    """Return the page's layout as Chrome draws it (``MEASURE_SCRIPT``'s record)."""
    measured = page.with_name("measure.html")
    measured.write_text(page.read_text(encoding="utf-8").replace("</body>", MEASURE_SCRIPT + "\n</body>"), encoding="utf-8", newline="\n")
    completed = run_command(chrome_command(chrome, profile, "--dump-dom", measured.as_uri()), "Chrome's layout pass")
    found = re.search(r'data-layout="([^"]*)"', completed.stdout)
    if completed.returncode != 0 or found is None:
        raise RenderError(f"Chrome's layout pass exited {completed.returncode} with no layout: {completed.stderr.strip()[-STDERR_TAIL:]}")
    try:
        return json.loads(html.unescape(found.group(1)))
    except ValueError as error:
        raise RenderError(f"Chrome's layout pass gave no readable layout: {error}") from None


def png_chunks(data: bytes) -> list[tuple[bytes, bytes]]:
    """Return the ``(type, data)`` chunks of the PNG *data*, CRCs checked."""
    if not data.startswith(PNG_SIGNATURE):
        raise RenderError("not a PNG")
    chunks, offset = [], len(PNG_SIGNATURE)
    while offset < len(data):
        if offset + CHUNK_OVERHEAD > len(data):
            raise RenderError("the PNG is truncated")
        length, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + CHUNK_OVERHEAD + length
        if end > len(data):
            raise RenderError("the PNG is truncated")
        body = data[end - length - 4 : end - 4]
        (crc,) = struct.unpack_from(">I", data, end - 4)
        if zlib.crc32(kind + body) != crc:
            raise RenderError(f"the PNG's {kind.decode('ascii', 'replace')} chunk fails its CRC")
        chunks.append((kind, body))
        offset = end
    return chunks


def _header(chunks: list[tuple[bytes, bytes]]) -> bytes:
    """Return the IHDR chunk's data, refused unless the PNG opens with one."""
    if not chunks or chunks[0][0] != b"IHDR" or len(chunks[0][1]) < 8:
        raise RenderError("the PNG does not open with IHDR")
    return chunks[0][1]


def png_size(data: bytes) -> tuple[int, int]:
    """Return the width and height of the PNG *data*."""
    width, height = struct.unpack(">II", _header(png_chunks(data))[:8])
    return width, height


def clean_png(data: bytes) -> bytes:
    """Return the PNG *data* with the same pixels in exactly one IHDR, sRGB, IDAT and IEND chunk each.

    Every other chunk is dropped; an sRGB chunk is written (perceptual intent) when there is none.
    """
    chunks = png_chunks(data)
    header = _header(chunks)
    srgb = next((body for kind, body in chunks if kind == b"sRGB"), SRGB_INTENT)
    try:
        pixels = zlib.compress(zlib.decompress(b"".join(body for kind, body in chunks if kind == b"IDAT")), 9)
    except zlib.error as error:
        raise RenderError(f"the PNG's pixels cannot be read: {error}") from None
    out = [PNG_SIGNATURE]
    for kind, body in zip(KEPT_CHUNKS, (header, srgb, pixels, b"")):
        out.append(struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body)))
    return b"".join(out)


def render(chrome: str, text: str, change: dict[str, Any]) -> bytes:
    """Return the picture: *text* and *change* drawn over the frame, the layout checked, the PNG cleaned."""
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        shutil.copy2(README_DIR / FRAME, root / FRAME)
        page = root / "page.html"
        page.write_text(page_html(text, change), encoding="utf-8", newline="\n")
        problems = layout_problems(measure(chrome, page, root / "profile-measure"))
        if problems:
            raise RenderError("the layout is refused: " + "; ".join(problems))
        shot = root / "shot.png"
        completed = run_command(
            chrome_command(chrome, root / "profile-shot", f"--screenshot={shot}", page.as_uri()), "Chrome's screenshot"
        )
        if completed.returncode != 0 or not shot.is_file():
            raise RenderError(f"Chrome's screenshot exited {completed.returncode}: {completed.stderr.strip()[-STDERR_TAIL:]}")
        picture = clean_png(shot.read_bytes())
    size = png_size(picture)
    if size != (WIDTH, HEIGHT):
        raise RenderError(f"Chrome drew {size}, not {(WIDTH, HEIGHT)}")
    return picture


def _digest(path: Path) -> str:
    """Return the SHA-256 of the file at *path* in hex; an absent file raises ``OSError``."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digests(readme_dir: Path = README_DIR) -> dict[str, str]:
    """Return the SHA-256 of each file the sidecar names, by file name; an absent file raises ``OSError``."""
    return {name: _digest(readme_dir / name) for name in DIGESTED}


def check(text: str, readme_dir: Path = README_DIR) -> list[str]:
    """Return one line for each committed file that is not current; writes nothing."""
    problems = []
    try:
        committed_text = (readme_dir / TEXT).read_text(encoding="utf-8")
    except OSError:
        committed_text = None
    if committed_text != text + "\n":
        problems.append(f"{TEXT} differs from the installed release's review text of {CHANGE}")
    try:
        recorded = json.loads((readme_dir / SOURCES).read_text(encoding="utf-8"))["sha256"]
    except (OSError, ValueError, KeyError, TypeError):
        recorded = {}
    if not isinstance(recorded, dict):
        recorded = {}
    for name in DIGESTED:
        if not (readme_dir / name).is_file():
            problems.append(f"{name} is missing")
        elif recorded.get(name) != _digest(readme_dir / name):
            problems.append(f"{SOURCES} does not hold the digest of {name}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare the committed files, write nothing")
    parser.add_argument("--chrome", default=DEFAULT_CHROME, help="the Chrome executable (default: the macOS one)")
    args = parser.parse_args(argv)
    try:
        swcraft, python = locate_installation()
        require_pinned_swcraft(str(swcraft), PROJECT_ROOT, f"{TEXT} and {PICTURE}")
        change = load_change()
        text = staged_text(python)
        if args.check:
            problems = check(text)
            for problem in problems:
                print(problem, file=sys.stderr)
            return 1 if problems else 0
        picture = render(args.chrome, text, change)
        (README_DIR / TEXT).write_text(text + "\n", encoding="utf-8", newline="\n")
        (README_DIR / PICTURE).write_bytes(picture)
        sidecar = json.dumps({"sha256": digests()}, indent=2) + "\n"
        (README_DIR / SOURCES).write_text(sidecar, encoding="utf-8", newline="\n")
    except (ToolchainError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(f"wrote {TEXT}, {PICTURE} and {SOURCES} under .github/readme/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
