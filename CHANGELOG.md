# Changelog

## 0.3.0 (2026-12-21)

- On Mac, `taiji trial DIR --against DISK` compares a completed trial’s file reads with another stopped work disk. It reports matching reads and jobs to review. Use `--decision NAME JOB` to trace a choice back to one or more queries, even if the choice was to skip an action. The caller keeps the answers, checks other inputs and decides what to rerun.
- [Case 15](https://github.com/huggingai/taiji-os/tree/v0.3.0#check-which-queries-to-repeat) shows how to keep a file header and revisit a skipped export after a file grows. Both downloads include the example in `/README.md`. The trial commands require the Mac launcher.
- Mac trials can share unchanged disk blocks through copy-on-write on compatible volumes. Each trial still has its own writable disk.
- When a pipeline sends its output to the terminal, a busy reader gets a chance to allocate memory before the pipe borrows an extra page. Pipelines that write to a file keep their existing batching behavior.

## 0.2.0 (2026-12-21)

- On Mac, `serve --trial DIR` starts an offline VM with a copy of a work disk or a new blank disk. After stopping the VM, inspect a job’s file changes and see which later jobs read its output. Use `trial DIR --job N --undo NEW.img` to undo that job on a separate disk while keeping independent work. Overlapping writes block undo. Acknowledge affected outputs with `--reviewed PATH` and check them before using the new disk.
- Use `trial DIR --job N --accepted OTHER JOB` to compare file operations with jobs you have verified. Repeat the option to count matches across runs and see new or missing operations. A match does not establish that the contents are correct. The caller decides which examples to use.
- Read [Case 14](https://github.com/huggingai/taiji-os/tree/v0.2.0#review-an-offline-trial-on-mac) in the guest guide included with both downloads. Trial commands require the Mac launcher. The portable QEMU image runs the standard guest kernel.

## 0.1.0 (2026-12-20)

- First stable release of the Rust kernel, shell and guest tools for the Apple Silicon app and the AArch64 QEMU image.
- A forward pipe now keeps its small buffer when only one free page remains. This leaves the last page available for a required allocation, such as opening a pipe in another job. A finite page limit still disables optional growth.
- The [GitHub examples](https://github.com/huggingai/taiji-os/tree/v0.1.0#examples) now show how to protect a report, detect a partial count, interpret a zero from search, reconnect to a submitted job and check the source snapshot after a host edit.
- The guest guide identifies the release and explains when a pipe can borrow a page. Run `help cases` for four examples or `rg -n '^### Case' /README.md` for the full index.

## 0.1.0-preview.27 (2026-12-20)

- Added adaptive buffering to ordinary pipelines. A forward pipe starts at 512 bytes and can borrow one 4 KiB page for a 3 KiB buffer when both ends transfer larger blocks. It returns the page when drained. A finite `limit --pages` keeps the small buffer.
- Reduced disk commits for file redirection by letting `cat` and the kernel transfer larger blocks. Commands still use `|`, `<`, `>` and `>>` as before.
- Extended Case 10 in `/README.md`. Copy the same file twice to see how a job that peaks at nine pages can finish with eight. Type `help cases` to locate the example.
- Fixed a shell stack overflow when running scripts that include `help cases`.

## 0.1.0-preview.26 (2026-12-19)

- Added `exec --report-fd N` to the Mac host CLI. Capture one JSON line per foreground job with stage exit codes, peak pages, allocation denials and file I/O counts. The command keeps its usual stdout and stderr.
- Added `limit --profile NAME --predict` to the guest shell. Estimate the chance of hitting each page budget on the next run. The query also shows how the sequence forecast has performed against simpler estimates. The caller decides whether to retry.
- Updated Case 10 in `/README.md` and `help cases`. Try a pipeline with seven pages, identify which stage could not start, then run it with eight and compare the forecasts.

## 0.1.0-preview.25 (2026-12-18)

- Added foreground resource profiles. Run `limit --profile NAME --pages N COMMAND`, then query `limit --profile NAME` in the same shell. Compare recent page denials, exit statuses and the latest file I/O across budgets. Reconnecting clients share this history until the shell exits.
- Added `jobs --stages` and `wait --stages` for background pipelines. Inspect each stage by slot or execution ID. Waiting with `--stages` returns the rightmost nonzero status so a failed upstream tool can prevent publication of a partial result.
- Added `kill @ID` to stop a live job by execution ID, even when background slots get reused.

## 0.1.0-preview.24 (2026-12-11)

- Added stable execution IDs for background jobs. Reserve an ID with `jobs --reserve` and submit a command with `jobs --start @ID COMMAND`. If the reply is lost, reconnect to the same shell and run `jobs @ID` to check what happened, even after another job takes its slot. Each ID accepts one successful submission. The shell keeps up to 16 IDs and clears them on restart.

## 0.1.0-preview.23 (2026-12-10)

- Added `lookup --reuse` to reuse a previously scanned prefix when searching the same read-only source file.
- Added `--delegate` to `lookup` for callers that want to reuse their last explicit scan or index choice for the same intent and source snapshot. The new `help cases` example demonstrates both calls.
- Bundled Lexpand 0.1.1 for optional offline query expansion on native QEMU. Install it with `pkg add /bin/packages/le.tar`.
- Increased the boot archive limit from 8 MiB to 10 MiB to leave room for source snapshots alongside the bundled tools.

## 0.1.0-preview.22 (2026-12-09)

- First public developer preview. Boot to a shell in the standalone Apple Silicon app or with the portable QEMU image. The work disk keeps files between boots.
- Included a two-way pipeline example in `help cases`. Its downstream command asks the upstream tool for a definition while the pipeline is running.
- Added command history, Tab completion, Ctrl+C and `clear` to the shell.
