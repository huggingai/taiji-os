"""Run commands through the Taiji OS Mac launcher."""

import json
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple, Optional, Sequence, Union


DEFAULT_CLI = Path("/Applications/Taiji OS.app/Contents/Resources/taiji")
PathArg = Union[str, Path]


class Result(NamedTuple):
    returncode: int
    stdout: bytes
    stderr: bytes
    reports: list[dict]


def run(
    command: Union[Sequence[str], str],
    *,
    input: bytes = b"",
    disk: Optional[PathArg] = None,
    source: Optional[PathArg] = None,
    socket: Optional[PathArg] = None,
    cli: PathArg = DEFAULT_CLI,
    timeout: Optional[float] = None,
) -> Result:
    """Pass literal arguments or a guest shell line. A fresh guest is offline."""
    if not command:
        raise ValueError("Provide a command or a guest shell line")
    if socket is not None and (disk is not None or source is not None):
        raise ValueError("A running guest already has its disk and source")

    args = ["-c", command] if isinstance(command, str) else ["--", *command]
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryFile() as report:
        if socket is None:
            image = Path(work) / "work.img" if disk is None else disk
            launch = [cli, "--offline", "--disk", image]
            if source is not None:
                launch.extend(["--source", source])
        else:
            launch = [cli, "--socket", socket]

        fd = report.fileno()
        process = subprocess.run(
            [*launch, "exec", "--report-fd", str(fd), *args],
            input=input,
            pass_fds=(fd,),
            capture_output=True,
            timeout=timeout,
        )
        report.seek(0)
        reports = [json.loads(line) for line in report]
    return Result(process.returncode, process.stdout, process.stderr, reports)
