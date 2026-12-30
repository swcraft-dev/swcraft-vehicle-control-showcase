"""Install the pinned SWCraft release from its GitHub Release, for the verify workflow's runner.

The Linux workstation archive of ``--swcraft-version`` is checked against the release's published
``SHA256SUMS-linux-x64`` before anything of it runs. Everything lives under ``--root``: the archive
in ``archives/<version>/<sha256>/``, used only when its digest, computed on this run, equals the sums
line; a download is written to a temporary file beside its entry and moved into place only after its
digest matched; every other entry is then removed, so one archive is kept. The archive is unpacked
into a temporary directory and installed by its own ``swcraft_install.sh`` into ``installation/``,
which is removed first, so every run installs afresh and a failed run leaves nothing to trust.
``installation/current/bin`` then holds ``swcraft`` and the interpreter beside it, as
``tests/swcraft_on_path.py`` finds them. Two runs must not share a root at once: the workflow's root
is its runner host's, and each host runs one job at a time.

Exit 0 when installed; 2 with one ``Error:`` line for any refusal. It only reads from the network:
one GET per asset, no credential. The sums file is integrity, not authenticity: it comes from the
same release as the archive. Maintainer tooling, not a kit member.

Usage::

    python scripts/install_pinned_swcraft.py --swcraft-version 0.27.0 --root DIR
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO

from repository_rules import VERSION_RE

RELEASES = "https://github.com/swcraft-dev/swcraft/releases/download"
#: The runner's platform, as the release names its archive and sums file.
PLATFORM = "linux-x64"
#: The two folders of ``--root``.
ARCHIVES = "archives"
INSTALLATION = "installation"
DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
CHUNK = 1 << 20
#: Seconds one network read may wait.
NETWORK_TIMEOUT = 60
#: Seconds the archive's offline installer may take, well inside the job's timeout.
INSTALL_TIMEOUT = 600

Opener = Callable[[str], BinaryIO]
Runner = Callable[..., "subprocess.CompletedProcess[bytes]"]


class InstallError(RuntimeError):
    """A refusal; the message is printed as it is."""


def archive_name(version: str) -> str:
    return f"swcraft-{version}-{PLATFORM}.zip"


def asset_url(version: str, name: str) -> str:
    return f"{RELEASES}/v{version}/{name}"


def open_url(url: str) -> BinaryIO:
    """Open *url* for reading, with the network timeout."""
    return urllib.request.urlopen(url, timeout=NETWORK_TIMEOUT)


def fetch_sums(version: str, opener: Opener) -> str:
    """Return the release's sums file; a missing one asks whether the release is published."""
    url = asset_url(version, f"SHA256SUMS-{PLATFORM}")
    try:
        with opener(url) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        raise InstallError(f"{url}: {error}; is SWCraft v{version} published with its Linux archive?") from None
    except (OSError, http.client.HTTPException) as error:
        raise InstallError(f"{url}: {error}") from None


def expected_digest(sums: str, name: str) -> str:
    """Return the SHA-256 the sums text gives *name*; exactly one well-formed line must name it."""
    digests = [line.split()[0] for line in sums.splitlines() if line.split()[1:] == [name]]
    if len(digests) != 1:
        raise InstallError(f"the release's sums file names {name} on {len(digests)} lines, not one")
    if not DIGEST_RE.match(digests[0]):
        raise InstallError(f"the release's sums file gives {name} the digest {digests[0]!r}, not a SHA-256")
    return digests[0]


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, target: Path, digest: str, opener: Opener) -> None:
    """Write *url* to *target* only when its SHA-256 is *digest*; nothing is left at *target* otherwise."""
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".partial")
    try:
        actual = hashlib.sha256()
        try:
            with os.fdopen(handle, "wb") as out, opener(url) as response:
                for chunk in iter(lambda: response.read(CHUNK), b""):
                    actual.update(chunk)
                    out.write(chunk)
        except (OSError, http.client.HTTPException) as error:
            raise InstallError(f"{url}: {error}") from None
        if actual.hexdigest() != digest:
            raise InstallError(f"{target.name} downloaded with SHA-256 {actual.hexdigest()}, the release's sums give {digest}")
        os.replace(temporary, target)
    finally:
        Path(temporary).unlink(missing_ok=True)


def cached_archive(archives: Path, version: str, name: str, digest: str, opener: Opener) -> Path:
    """Return the archive at its cache entry, checked on this run; downloaded when absent or wrong."""
    entry = archives / version / digest / name
    if entry.is_file() and file_digest(entry) == digest:
        print(f"{name}: cached in {entry.parent.as_posix()}, SHA-256 checked: {digest}")
    else:
        entry.unlink(missing_ok=True)
        print(f"{name}: not cached in {entry.parent.as_posix()}, downloading")
        download(asset_url(version, name), entry, digest, opener)
        print(f"{name}: downloaded, SHA-256 checked: {digest}")
    prune(archives, keep=entry)
    return entry


def prune(archives: Path, keep: Path) -> None:
    """Remove everything under *archives* but *keep*, which is ``<archives>/<version>/<digest>/<name>``."""
    for folder, kept in ((archives, keep.parent.parent), (keep.parent.parent, keep.parent), (keep.parent, keep)):
        for path in folder.iterdir():
            if path == kept:
                continue
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()


def install(archive: Path, installation: Path, run: Runner = subprocess.run) -> None:
    """Install *archive* into *installation*, which is removed first."""
    if installation.exists():
        shutil.rmtree(installation)
    with tempfile.TemporaryDirectory() as temporary:
        unpacked = Path(temporary)
        with zipfile.ZipFile(archive) as members:
            members.extractall(unpacked)
        command = ["sh", str(unpacked / "swcraft_install.sh"), "--home", str(installation), "--no-path", "--no-vsix"]
        try:
            completed = run(command, cwd=unpacked, check=False, timeout=INSTALL_TIMEOUT)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise InstallError(f"the archive's installer did not finish: {error}") from None
    if completed.returncode != 0:
        raise InstallError(f"the archive's installer exited {completed.returncode}")


def main(argv: list[str] | None = None, *, opener: Opener = open_url, run: Runner = subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--swcraft-version", required=True, help="the release swcraft.yaml pins")
    parser.add_argument("--root", required=True, type=Path, help=f"absolute: holds {ARCHIVES}/ and {INSTALLATION}/")
    args = parser.parse_args(argv)
    root: Path = args.root
    try:
        if not VERSION_RE.match(args.swcraft_version):
            raise InstallError(f"--swcraft-version must be one exact release, not {args.swcraft_version!r}")
        if not root.is_absolute():
            raise InstallError(f"--root must be an absolute path, not {root.as_posix()}")
        name = archive_name(args.swcraft_version)
        digest = expected_digest(fetch_sums(args.swcraft_version, opener), name)
        archive = cached_archive(root / ARCHIVES, args.swcraft_version, name, digest, opener)
        install(archive, root / INSTALLATION, run)
    except (InstallError, OSError, http.client.HTTPException, UnicodeDecodeError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(f"SWCraft {args.swcraft_version} installed: {(root / INSTALLATION / 'current' / 'bin').as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
