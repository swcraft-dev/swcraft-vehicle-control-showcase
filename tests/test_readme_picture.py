"""The README's picture of a change waiting for review is the installed release's own review text.

``scripts/render_readme_picture.py`` draws ``.github/readme/review-a-proposed-change.png`` from the
review text the pinned SWCraft gives the recorded change (``review-a-proposed-change.json``), and
commits that text beside it (``review-a-proposed-change.txt``). The SWCraft-gated half stages the
recorded change again with the SWCraft on ``PATH`` (``swcraft_on_path``: skipped without it, a
failure under ``SHOWCASE_REQUIRE_SWCRAFT=1``) and holds the committed text equal to it, so a release
that changes how the review tab writes a change turns this test red; it also stages a change the
model refuses and sees the script stop. The stdlib half holds the sidecar's digests to the files,
the picture's size and chunks, the README's use of the picture, ``--check``'s comparison, the PNG
cleaning, the review text's HTML, the UUID normalisation, the layout check and the refusals before
any staging.

What this does not reach: whether the picture's pixels show the committed text. A PNG is not
reproducible across Chrome releases; the sidecar's digests show only that it was written after the
four files, so a picture replaced by hand with a fresh sidecar passes, and the maintainer looks at
the picture. Nor whether the tab's CSS still matches the extension's, which the script transcribes,
nor a recorded change with a removed element or a long value, which the stage script builds as the
tab does but no test stages.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
import uuid
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import swcraft_on_path as gate

PROJECT_ROOT = gate.PROJECT_ROOT
RENDER = gate.load_script("render_readme_picture")
README_DIR = PROJECT_ROOT / ".github" / "readme"


class TestTheReviewText(unittest.TestCase):
    """The committed text against the recorded change staged by the SWCraft on ``PATH``."""

    def test_the_committed_text_is_the_installed_release_s(self) -> None:
        toolchain = gate.toolchain_or_skip()
        staged = RENDER.staged_text(toolchain.python)
        committed = README_DIR / RENDER.TEXT
        self.assertTrue(committed.is_file(), f"no {RENDER.TEXT}: run scripts/render_readme_picture.py")
        self.assertEqual(staged + "\n", committed.read_text(encoding="utf-8"))
        self.assertEqual([], RENDER.check(staged))

    def test_a_change_the_model_refuses_stops_the_script(self) -> None:
        toolchain = gate.toolchain_or_skip()
        change = json.loads((README_DIR / RENDER.CHANGE).read_text(encoding="utf-8"))
        change["operations"][0]["address"]["element"] = "NoSuchComponent"
        with tempfile.TemporaryDirectory() as temporary:
            refused = Path(temporary) / RENDER.CHANGE
            refused.write_text(json.dumps(change), encoding="utf-8", newline="\n")
            with self.assertRaisesRegex(RENDER.RenderError, "not staged for review"):
                RENDER.staged_text(toolchain.python, refused)


class TestTheCommittedFiles(unittest.TestCase):
    def test_the_sidecar_holds_the_digest_of_each_file(self) -> None:
        recorded = json.loads((README_DIR / RENDER.SOURCES).read_text(encoding="utf-8"))["sha256"]
        self.assertEqual(sorted(RENDER.DIGESTED), sorted(recorded))
        for name in RENDER.DIGESTED:
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((README_DIR / name).read_bytes()).hexdigest(), recorded[name])

    def test_the_picture_is_1600_by_1046_with_only_the_four_chunks(self) -> None:
        data = (README_DIR / RENDER.PICTURE).read_bytes()
        self.assertEqual(list(RENDER.KEPT_CHUNKS), [kind for kind, _ in RENDER.png_chunks(data)])
        self.assertEqual((RENDER.WIDTH, RENDER.HEIGHT), RENDER.png_size(data))

    def test_the_frame_is_a_picture_of_the_same_size(self) -> None:
        self.assertEqual((RENDER.WIDTH, RENDER.HEIGHT), RENDER.png_size((README_DIR / RENDER.FRAME).read_bytes()))

    def test_the_readme_shows_the_picture(self) -> None:
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"](.github/readme/{RENDER.PICTURE})", readme)

    def test_the_recorded_change_names_what_the_picture_draws(self) -> None:
        change = RENDER.load_change()
        self.assertTrue(change["intent"])
        self.assertTrue(change["operations"])
        self.assertEqual(set(RENDER.TAB_KEYS), set(change["tab"]))
        self.assertTrue(change["caption"]["title"])
        self.assertTrue(change["caption"]["lines"])

    def test_a_change_file_without_what_the_page_shows_is_refused(self) -> None:
        change = json.loads((README_DIR / RENDER.CHANGE).read_text(encoding="utf-8"))
        del change["tab"]["client"]
        del change["caption"]["title"]
        with tempfile.TemporaryDirectory() as temporary:
            broken = Path(temporary) / RENDER.CHANGE
            for content, message in ((json.dumps(change), "lacks tab.client, caption.title"), ("[]", "not a recorded change")):
                with self.subTest(message=message):
                    broken.write_text(content, encoding="utf-8", newline="\n")
                    with self.assertRaisesRegex(RENDER.RenderError, message):
                        RENDER.load_change(broken)

    def test_a_change_file_with_no_text_where_the_page_needs_it_is_refused(self) -> None:
        change = json.loads((README_DIR / RENDER.CHANGE).read_text(encoding="utf-8"))
        cases = (
            (dict(change, caption=dict(change["caption"], lines=None)), "caption.lines"),
            (dict(change, caption=dict(change["caption"], lines=["one", 2])), "caption.lines"),
            (
                dict(change, tab=dict(change["tab"], project=1), caption=dict(change["caption"], title=None)),
                "tab.project, caption.title",
            ),
            (dict(change, tab=" ".join(RENDER.TAB_KEYS)), "not objects"),
        )
        with tempfile.TemporaryDirectory() as temporary:
            broken = Path(temporary) / RENDER.CHANGE
            for content, message in cases:
                with self.subTest(message=message):
                    broken.write_text(json.dumps(content), encoding="utf-8", newline="\n")
                    with self.assertRaisesRegex(RENDER.RenderError, f"{message}$"):
                        RENDER.load_change(broken)


class TestTheScript(unittest.TestCase):
    def test_normalise_replaces_each_uuid_by_its_fixed_one_and_keeps_the_rest(self) -> None:
        first, second = str(uuid.uuid4()), str(uuid.uuid4())
        text = f"a\n  uuid: {first}\nb: {second}\n  uuid: {first} c"
        fixed = [str(uuid.uuid5(uuid.NAMESPACE_URL, f"swcraft-showcase-readme/{n}")) for n in (1, 2)]
        self.assertEqual(f"a\n  uuid: {fixed[0]}\nb: {fixed[1]}\n  uuid: {fixed[0]} c", RENDER.normalise(text))
        self.assertEqual("no identifier here\n", RENDER.normalise("no identifier here\n"))

    def test_the_clean_png_keeps_the_pixels_in_the_four_chunks(self) -> None:
        rows = b"".join(b"\x00" + bytes(range(row, row + 6)) for row in range(4))
        compressed = zlib.compress(rows)
        data = png(
            (b"IHDR", struct.pack(">IIBBBBB", 2, 4, 8, 2, 0, 0, 0)),
            (b"pHYs", bytes(9)),
            (b"IDAT", compressed[:5]),
            (b"tEXt", b"Software\x00Chrome"),
            (b"IDAT", compressed[5:]),
            (b"IEND", b""),
        )
        cleaned = RENDER.clean_png(data)
        chunks = RENDER.png_chunks(cleaned)
        self.assertEqual(list(RENDER.KEPT_CHUNKS), [kind for kind, _ in chunks])
        self.assertEqual(b"\x00", dict(chunks)[b"sRGB"])
        self.assertEqual(rows, zlib.decompress(dict(chunks)[b"IDAT"]))
        self.assertEqual((2, 4), RENDER.png_size(cleaned))

    def test_a_truncated_or_headless_png_is_a_render_error(self) -> None:
        whole = png((b"IHDR", struct.pack(">IIBBBBB", 2, 4, 8, 2, 0, 0, 0)), (b"IEND", b""))
        for data in (whole[:-3], RENDER.PNG_SIGNATURE + b"\x00\x00", png((b"IEND", b"")), b"GIF89a"):
            with self.subTest(data=data[:12]), self.assertRaises(RENDER.RenderError):
                RENDER.png_size(data)

    def test_the_text_html_tints_operations_bolds_the_question_and_indents(self) -> None:
        text = "The exact delta (1 entry):\n  1. create swc/A <B>\n    name: A\nCommit this?"
        self.assertEqual(
            "The exact delta (1 entry):\n"
            '<span class="ln i2">  1. <span class="op-create">create</span> swc/A &lt;B&gt;\n</span>'
            '<span class="ln i4">    name: A\n</span>'
            '<span class="q">Commit this?</span>',
            RENDER.text_html(text),
        )
        self.assertIn(f'class="ln i{RENDER.DEEPEST_INDENT}"', RENDER.text_html(" " * 60 + "x\nq"))

    def test_the_page_escapes_the_meta_line_and_the_caption(self) -> None:
        change = {
            "tab": {"project": "a<b", "client": "c", "change_set": "d", "waiting_since": "e"},
            "caption": {"title": "t&u", "lines": ["<one>"]},
        }
        page = RENDER.page_html("q", change)
        self.assertIn("<b>a&lt;b</b>", page)
        self.assertIn("<h2>t&amp;u</h2>", page)
        self.assertIn("<li>&lt;one&gt;</li>", page)
        self.assertNotIn("$", page)

    def test_the_layout_check_refuses_covered_text_cut_off_text_and_a_covered_button(self) -> None:
        reach = RENDER.CAPTION.top - RENDER.CAPTION_CLEARANCE
        clear = {
            "text": [[169, 244, 529, 259], [169, reach - 15, 860, reach]],
            "tab_overflow": 0,
            "pre_overflow": 0,
            "buttons": [[152, 828, 256, 860], [264, 828, 355, 860]],
        }
        self.assertEqual([], RENDER.layout_problems(clear))
        low_and_left = dict(clear, text=[[169, 900, 800, 915]])
        self.assertEqual([], RENDER.layout_problems(low_and_left))
        refused = {
            "a covered question": (dict(clear, text=[[169, reach - 14.5, 860, reach + 0.5]]), "caption box"),
            "a long line over a short question": (
                dict(clear, text=[[169, 780, 900, 795], [169, 800, 400, 815]]),
                "caption box",
            ),
            "text longer than the pane": (dict(clear, tab_overflow=20), "longer than the pane"),
            "short lines scrolled out of the shrunk pre": (
                dict(clear, text=[[169, 900, 300, 915], [169, 1060, 300, 1075]], pre_overflow=168),
                "longer than the pane",
            ),
            "a button under the caption box": (dict(clear, buttons=[[830, 828, 900, 860]]), "button"),
        }
        for name, (layout, keyword) in refused.items():
            with self.subTest(name):
                problems = RENDER.layout_problems(layout)
                self.assertEqual(1, len(problems), problems)
                self.assertIn(keyword, problems[0])


def png(*chunks: tuple[bytes, bytes]) -> bytes:
    """Return a PNG of *chunks*, each with its CRC."""
    out = [RENDER.PNG_SIGNATURE]
    for kind, body in chunks:
        out.append(struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body)))
    return b"".join(out)


class TestTheCheck(unittest.TestCase):
    """``--check``'s comparison over a copy of the committed files."""

    REVIEW_TEXT = "the review text"

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        for name in RENDER.DIGESTED:
            shutil.copy2(README_DIR / name, self.folder / name)
        (self.folder / RENDER.TEXT).write_text(self.REVIEW_TEXT + "\n", encoding="utf-8", newline="\n")
        sidecar = json.dumps({"sha256": RENDER.digests(self.folder)}, indent=2) + "\n"
        (self.folder / RENDER.SOURCES).write_text(sidecar, encoding="utf-8", newline="\n")

    def test_current_files_give_no_line(self) -> None:
        self.assertEqual([], RENDER.check(self.REVIEW_TEXT, self.folder))

    def test_a_changed_text_gives_one_line(self) -> None:
        problems = RENDER.check(self.REVIEW_TEXT + ".", self.folder)
        self.assertEqual(1, len(problems), problems)
        self.assertIn(RENDER.TEXT, problems[0])

    def test_a_stale_digest_gives_one_line(self) -> None:
        with (self.folder / RENDER.PICTURE).open("ab") as picture:
            picture.write(b"\x00")
        expected = [f"{RENDER.SOURCES} does not hold the digest of {RENDER.PICTURE}"]
        self.assertEqual(expected, RENDER.check(self.REVIEW_TEXT, self.folder))

    def test_a_missing_file_gives_one_line(self) -> None:
        (self.folder / RENDER.PICTURE).unlink()
        self.assertEqual([f"{RENDER.PICTURE} is missing"], RENDER.check(self.REVIEW_TEXT, self.folder))

    def test_a_missing_or_broken_sidecar_gives_a_line_for_each_file(self) -> None:
        sidecar = self.folder / RENDER.SOURCES
        for content in (None, "{not json", '{"other": {}}', '{"sha256": null}', '{"sha256": []}'):
            with self.subTest(content=content):
                if content is None:
                    sidecar.unlink(missing_ok=True)
                else:
                    sidecar.write_text(content, encoding="utf-8", newline="\n")
                problems = RENDER.check(self.REVIEW_TEXT, self.folder)
                self.assertEqual(len(RENDER.DIGESTED), len(problems), problems)


class TestTheRefusals(unittest.TestCase):
    """``main`` refuses with exit 2 and one ``Error:`` line before staging anything."""

    def run_main(self, path: Path) -> tuple[int, str]:
        stderr = io.StringIO()
        with (
            mock.patch.dict(os.environ, {"PATH": str(path)}),
            mock.patch.object(RENDER, "staged_text") as staged_text,
            contextlib.redirect_stderr(stderr),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = RENDER.main(["--check"])
        staged_text.assert_not_called()
        return code, stderr.getvalue()

    def test_no_swcraft_on_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual((2, f"Error: {gate.PINNED.NOT_ON_PATH}\n"), self.run_main(Path(temporary)))

    def test_no_interpreter_beside_swcraft(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            gate.fake_swcraft(Path(temporary), gate.pinned_version())
            code, stderr = self.run_main(Path(temporary))
        self.assertEqual(2, code)
        self.assertRegex(stderr, r"^Error: no Python interpreter .* beside ")

    def test_another_release_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            gate.fake_swcraft(folder, "9.8.6")
            shutil.copy2(folder / "swcraft", folder / "python")
            code, stderr = self.run_main(folder)
        self.assertEqual(2, code)
        refusal = f"Error: {gate.PINNED.pin_mismatch('9.8.6', gate.pinned_version())}: "
        self.assertTrue(stderr.startswith(refusal), stderr)


if __name__ == "__main__":
    unittest.main()
