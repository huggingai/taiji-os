"""Retry one read-only pipeline when the second stage cannot start."""

import argparse
import sys

from taiji_agent import DEFAULT_CLI, Result, run


def count_bytes(cli: str, pages: int) -> Result:
    result = run(f"limit --pages {pages} cat /examples/pipes.rs | wc -c", cli=cli)
    print(f"{pages} pages, exit {result.returncode}", file=sys.stderr)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default=str(DEFAULT_CLI))
    args = parser.parse_args()
    result = count_bytes(args.cli, 7)
    if result.returncode == 126 and len(result.reports) == 1:
        job = result.reports[0]
        if not job["started"] and job["failed_stage"] == 2 and job["limit_mask"] == 2:
            print("wc could not start. Retrying once with one more page.", file=sys.stderr)
            result = count_bytes(args.cli, 8)

    sys.stderr.buffer.write(result.stderr)
    sys.stdout.buffer.write(result.stdout)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
