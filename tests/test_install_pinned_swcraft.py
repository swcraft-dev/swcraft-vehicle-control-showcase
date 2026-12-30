"""The verify workflow's SWCraft install: the sums line, the cache, the download, the installer.

The network is a dictionary of URLs: no test downloads anything. The installer is a shell
script in a zip built here, run by the real ``sh``.
"""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import io
import os
import sys
import tempfile
import subprocess
import unittest
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import swcraft_on_path as gate

INSTALL = gate.load_script("install_pinned_swcraft")
VERSION = "9.8.7"
NAME = INSTALL.archive_name(VERSION)
#: The fake installer writes its arguments under the home it is given, as the real one installs there.
INSTALLER = 'mkdir -p "$2/versions" && printf "%s\\n" "$@" > "$2/versions/argv"\n'


def archive_bytes(installer: str = INSTALLER) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("swcraft_install.sh", installer)
        archive.writestr("SHA256SUMS", "")
    return buffer.getvalue()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class FakeNetwork:
    """URL to bytes; each opened URL is recorded."""

    def __init__(self, files: dict[str, bytes | BrokenStream]) -> None:
        self.files = files
        self.opened: list[str] = []

    def __call__(self, url: str) -> io.BytesIO:
        self.opened.append(url)
        if url not in self.files:
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        found = self.files[url]
        return found if isinstance(found, BrokenStream) else io.BytesIO(found)


class BrokenStream(io.BytesIO):
    """A response whose connection breaks after its first chunk."""

    def __init__(self) -> None:
        super().__init__()
        self.reads = 0

    def read(self, size: int | None = -1) -> bytes:
        self.reads += 1
        if self.reads > 1:
            raise http.client.IncompleteRead(b"", 100)
        return b"first chunk"


class InstallCase(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "cache"
        self.cache = self.root / INSTALL.ARCHIVES
        self.home = self.root / INSTALL.INSTALLATION
        self.archive = archive_bytes()

    def network(self, archive: bytes | None = None, sums: str | None = None) -> FakeNetwork:
        archive = self.archive if archive is None else archive
        sums = f"{sha(self.archive)}  {NAME}\n" if sums is None else sums
        return FakeNetwork({
            INSTALL.asset_url(VERSION, "SHA256SUMS-linux-x64"): sums.encode("utf-8"),
            INSTALL.asset_url(VERSION, NAME): archive,
        })

    def main(self, network: FakeNetwork, root: str | None = None, **hooks: object) -> tuple[int, str]:
        argv = ["--swcraft-version", VERSION, "--root", str(self.root) if root is None else root]
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
            code = INSTALL.main(argv, opener=network, **hooks)
        return code, stderr.getvalue()

    def entry(self, digest: str | None = None) -> Path:
        return self.cache / VERSION / (digest or sha(self.archive)) / NAME

    def cache_files(self) -> list[str]:
        return sorted(path.relative_to(self.cache).as_posix() for path in self.cache.rglob("*") if path.is_file())


class TestTheInstall(InstallCase):
    def test_a_cache_miss_downloads_checks_installs_and_prunes(self) -> None:
        stale = self.cache / "9.8.6" / ("0" * 64) / INSTALL.archive_name("9.8.6")
        stale.parent.mkdir(parents=True)
        stale.write_bytes(b"old")
        network = self.network()
        code, stderr = self.main(network)
        self.assertEqual((0, ""), (code, stderr))
        self.assertEqual(self.archive, self.entry().read_bytes())
        self.assertEqual([self.entry().relative_to(self.cache).as_posix()], self.cache_files())
        self.assertFalse((self.cache / "9.8.6").exists())
        argv = (self.home / "versions" / "argv").read_text(encoding="utf-8").split()
        self.assertEqual(["--home", str(self.home), "--no-path", "--no-vsix"], argv)

    def test_a_cache_hit_keeps_only_its_entry(self) -> None:
        self.entry().parent.mkdir(parents=True)
        self.entry().write_bytes(self.archive)
        other = self.cache / VERSION / ("0" * 64) / NAME
        other.parent.mkdir(parents=True)
        other.write_bytes(b"another digest")
        (self.entry().parent / f".{NAME}.x.partial").write_bytes(b"left by a killed run")
        self.assertEqual((0, ""), self.main(self.network()))
        self.assertEqual([self.entry().relative_to(self.cache).as_posix()], self.cache_files())
        self.assertEqual([self.entry().parent], list((self.cache / VERSION).iterdir()))

    def test_a_cache_hit_downloads_only_the_sums(self) -> None:
        self.entry().parent.mkdir(parents=True)
        self.entry().write_bytes(self.archive)
        network = self.network(archive=b"never read")
        self.assertEqual((0, ""), self.main(network))
        self.assertEqual([INSTALL.asset_url(VERSION, "SHA256SUMS-linux-x64")], network.opened)

    def test_a_cached_file_with_another_digest_is_replaced(self) -> None:
        self.entry().parent.mkdir(parents=True)
        self.entry().write_bytes(b"tampered")
        network = self.network()
        self.assertEqual((0, ""), self.main(network))
        self.assertEqual(self.archive, self.entry().read_bytes())
        self.assertIn(INSTALL.asset_url(VERSION, NAME), network.opened)

    def test_the_home_is_replaced(self) -> None:
        (self.home / "versions" / "old").mkdir(parents=True)
        self.assertEqual((0, ""), self.main(self.network()))
        self.assertFalse((self.home / "versions" / "old").exists())

    def test_a_failed_install_does_not_lock_the_next_one_out(self) -> None:
        good = self.archive
        self.archive = archive_bytes('mkdir -p "$2" && : > "$2/install.log" && exit 3\n')
        self.assertEqual((2, "Error: the archive's installer exited 3\n"), self.main(self.network()))
        self.assertTrue((self.home / "install.log").is_file())
        self.archive = good
        self.assertEqual((0, ""), self.main(self.network()))
        self.assertTrue((self.home / "versions" / "argv").is_file())
        self.assertFalse((self.home / "install.log").exists())

    def test_every_network_read_has_the_timeout(self) -> None:
        with mock.patch.object(urllib.request, "urlopen") as urlopen:
            INSTALL.open_url("https://example.invalid/x")
        self.assertEqual((("https://example.invalid/x",), {"timeout": INSTALL.NETWORK_TIMEOUT}), (urlopen.call_args.args, urlopen.call_args.kwargs))


class TestTheRefusals(InstallCase):
    def test_a_download_with_another_digest_leaves_nothing(self) -> None:
        code, stderr = self.main(self.network(archive=b"not the archive"))
        self.assertEqual(2, code)
        self.assertRegex(stderr, rf"^Error: {NAME} downloaded with SHA-256 {sha(b'not the archive')}, the release's sums give {sha(self.archive)}\n$")
        self.assertEqual([], self.cache_files())
        self.assertFalse(self.home.exists())

    def test_a_failed_download_leaves_nothing(self) -> None:
        network = self.network()
        del network.files[INSTALL.asset_url(VERSION, NAME)]
        code, stderr = self.main(network)
        self.assertEqual(2, code)
        self.assertIn(f"{INSTALL.asset_url(VERSION, NAME)}: HTTP Error 404", stderr)
        self.assertEqual([], self.cache_files())

    def test_a_missing_sums_file_asks_whether_the_release_is_published(self) -> None:
        url = INSTALL.asset_url(VERSION, "SHA256SUMS-linux-x64")
        network = self.network()
        del network.files[url]
        code, stderr = self.main(network)
        self.assertEqual(2, code)
        self.assertIn(url, stderr)
        self.assertIn(f"is SWCraft v{VERSION} published", stderr)

    def test_a_connection_broken_mid_download_leaves_nothing(self) -> None:
        network = self.network()
        network.files[INSTALL.asset_url(VERSION, NAME)] = BrokenStream()
        code, stderr = self.main(network)
        self.assertEqual(2, code)
        self.assertTrue(stderr.startswith(f"Error: {INSTALL.asset_url(VERSION, NAME)}: "), stderr)
        self.assertEqual([], [path for path in self.cache.rglob("*") if path.is_file()])

    def test_a_sums_file_that_does_not_name_the_archive_once_is_refused(self) -> None:
        line = f"{sha(self.archive)}  {NAME}\n"
        for sums, reason in (
            ("", "on 0 lines"),
            (line + line, "on 2 lines"),
            (f"{sha(self.archive)}  other.zip\n", "on 0 lines"),
            (f"{'X' * 64}  {NAME}\n", "not a SHA-256"),
        ):
            with self.subTest(reason=reason, sums=sums):
                code, stderr = self.main(self.network(sums=sums))
                self.assertEqual(2, code)
                self.assertIn(reason, stderr)
                self.assertFalse(self.cache.exists())

    def test_an_installer_that_fails_is_refused(self) -> None:
        self.archive = archive_bytes("exit 3\n")
        code, stderr = self.main(self.network())
        self.assertEqual((2, "Error: the archive's installer exited 3\n"), (code, stderr))

    def test_an_installer_that_does_not_finish_is_refused(self) -> None:
        def timing_out(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])

        code, stderr = self.main(self.network(), run=timing_out)
        self.assertEqual(2, code)
        self.assertIn("the archive's installer did not finish", stderr)

    def test_a_relative_root_is_refused_before_any_download(self) -> None:
        network = self.network()
        code, stderr = self.main(network, root="relative")
        self.assertEqual((2, "Error: --root must be an absolute path, not relative\n"), (code, stderr))
        self.assertEqual([], network.opened)

    def test_a_version_that_is_not_one_release_is_refused(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = INSTALL.main(["--swcraft-version", ">=0.26", "--root", str(self.root)], opener=self.network())
        self.assertEqual(2, code)
        self.assertIn("one exact release", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
