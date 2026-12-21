# Taiji OS

Taiji OS is a small Rust operating system that boots to a shell. Your agent runs outside the VM. It can pass data through ordinary pipes, inspect each stage of a failed job and reconnect to the same shell. On a Mac, it can also undo a job on a separate disk and check which queries to repeat after a file changes.

[Boot in your browser](https://taiji-os.huggingai.cn/#browser) · [Download v0.3.0](https://github.com/huggingai/taiji-os/releases/tag/v0.3.0) · [Python client](#run-a-command-from-python) · [Changelog](CHANGELOG.md)

## Why Taiji OS?

The name Taiji comes from the I Ching. We like the idea that two sides can shape each other’s next move. In a two-way pipe, a reader sees `BLOCK` and asks for its definition. The line that came downstream determines what the reader asks for, and that question determines what the upstream tool reads next.

## Examples

Run guest examples offline at the `taiji$` prompt on a fresh work disk. The host examples use the CLI inside the Mac app.

| When you need to… | Try this |
| --- | --- |
| Find the definition of a name you just read | [Ask through a pipe](#try-a-two-way-pipe) · [Reuse a search choice](#teach-a-lookup-route) |
| Avoid replacing a good file with a bad result | [Catch a missing tool](#keep-a-working-report-if-a-tool-cannot-start) · [Catch a partial count](#catch-a-partial-count) |
| Decide what a zero means | [Compare search exit codes](#tell-an-empty-search-from-a-broken-one) |
| Choose how much memory to allow | [Predict budget denials](#compare-memory-budgets) · [Try a smaller budget](#can-a-nine-page-job-run-with-eight) |
| Resume work from a new client | [Check a submitted job](#reconnect-without-submitting-twice) · [Check a source snapshot](#check-which-version-of-a-file-the-vm-sees) |
| Compare a job with earlier runs or undo its file changes | [Review an offline trial on Mac](#review-an-offline-trial-on-mac) |
| Decide which answers still apply after a file changes | [Check which queries to repeat](#check-which-queries-to-repeat) |
| Run a job from an external agent | [Read a JSON report](#get-a-job-report-on-the-mac-host) · [Retry from Python](#run-a-command-from-python) |
| Search for the full name of an acronym | [Expand a query offline](#optional-query-expansion) |

## Try a two-way pipe

**Guest.** How big is the buffer in `Pipe<BLOCK>`? Follow the name `BLOCK` back to its definition.

```sh
lookup | follow /examples/pipes.rs '= [Pipe<' 'const ' ': usize'
```

`follow` reads a line containing `Pipe<BLOCK>`. It asks `lookup` for the definition of `BLOCK` through the same pipe and prints the source line it gets back.

```rust
const BLOCK: usize = 512;
```

Type `help cases` for four starter examples, `rg -n '^### Case' /README.md` for the 15-case index and `exit` to shut down. Some cases in the full guide require a host setup.

## Teach a lookup route

At the guest prompt, run these two searches in order. Both use the built-in shell limits example.

```sh
lookup --intent series --reuse --stats | follow /examples/limits.rs 'MAX_LINE: usize = ' x y
lookup --intent series --delegate --stats | follow /examples/limits.rs 'MAX_STAGES: usize = ' x y
```

The first search returns the line with the 1024-byte command limit and reports `feedback=saved`. The next one returns the four-stage pipeline limit. Its receipt shows `prior=agent` and `selected=reuse`. When searching your own read-only source snapshot, you can also specify `--scan` to change the preference.

## Keep a working report if a tool cannot start

**Guest · Case 09.** On a fresh disk, try to replace a report with the output of a missing command.

```sh
mkdir /report-demo && echo previous > /report-demo/result
cat /examples/pipes.rs | missing-tool > /report-demo/result
echo $?
cat /report-demo/result
```

Expect `127`, then `previous`. The shell loads all foreground stages before it opens the output or starts the first stage. If a program fails *after* it starts writing, use a temporary file as in the next example.

## Catch a partial count

**Guest · Case 03.** The first input exists. The second is missing. Run this in a fresh shell with no other background jobs.

```sh
echo previous > count.txt
cat /examples/pipes.rs /examples/missing.rs | wc -c > count.next &
wait --stages %1 && mv count.next count.txt
cat count.next
cat count.txt
```

The shell prints `[1]` for the job. `wait --stages` prints `1 0`. The reader failed, even though the counter successfully wrote `69`. The failed stage prevents the rename, so `count.txt` still holds `previous`. Use the job number you received if it differs.

## Tell an empty search from a broken one

**Guest.** Both pipelines print zero. Check the exit status before treating zero as an answer.

```sh
rg -F NO_SUCH_SYMBOL /examples/pipes.rs | wc -l
echo $?
rg -F NO_SUCH_SYMBOL /examples/missing.rs | wc -l
echo $?
```

The first status is `1` (no match). The second is `2` (input error), with a diagnostic on stderr. A caller can accept the first result and investigate the second.

## Compare memory budgets

In a fresh guest shell, try Case 10 from `help cases`. Use the same prompt for all four commands.

```sh
limit --profile guide --pages 7 cat /examples/pipes.rs | wc -c
limit --profile guide --predict
limit --profile guide --pages 8 cat /examples/pipes.rs | wc -c
limit --profile guide --predict
```

At seven pages, `limit_mask=2` tells you that the second stage could not start. At eight, the pipeline prints `69`. The final query estimates the chance of a page denial on the next run in parts per thousand. Look for `limit_per_mille=333` at eight pages and `667` at seven. Each budget has only one observation, so `sequence_supported=0`.

Use a name for comparable inputs. The shell remembers the last eight runs for each of eight recently updated name and budget pairs. A program can recover from a denied request, so check its status and output before deciding to retry. Clients connected to the same running shell can query the history until shutdown.

### Can a nine-page job run with eight?

Try the second part of Case 10 on a fresh work disk.

```sh
cat /README.md | cat > auto.txt
limit --profile copy --pages 8 cat /README.md | cat > fixed.txt
limit --profile copy
wc -c /README.md auto.txt fixed.txt
```

The first pipeline can borrow an extra page to write larger blocks when at least two free pages remain. The Mac host report normally shows `peak_pages=9`. The second pipeline keeps the small buffer. Look for `peak=8`, `denied=0` and three matching byte counts before the total.

## Review an offline trial on Mac

**Mac host · Case 14.** A job deletes a document by mistake. Two more jobs list the directory and count its files. Restore the document, rebuild the listing and count, and keep a separate audit entry.

Start in an empty directory. Create a document, then start
an offline session on a copy of that stopped work disk. Omitting `--disk`
starts a trial on a blank disk. In **both** terminals first run
`export PATH="/Applications/Taiji OS.app/Contents/Resources:$PATH"`.
Each trial keeps two disk images and an event log. Keep this directory
private and use a new name for each trial and each candidate.

```sh
taiji --offline --disk base.img exec -c 'mkdir docs && echo previous > docs/README.md'
taiji --disk base.img --socket ./vm.sock serve --trial run
```

After `ready`, use a second terminal in the same directory.

```sh
taiji --socket ./vm.sock exec -c 'rm docs/README.md'
taiji --socket ./vm.sock exec -c 'ls docs > inventory'
taiji --socket ./vm.sock exec -c 'wc -l < inventory > count'
taiji --socket ./vm.sock exec -c 'echo keep >> audit'
taiji --socket ./vm.sock stop
taiji trial run
taiji trial run --job 1
```

Suppose the deletion was a mistake. The JSON lists the first affected read
per job under `readers`. Job 2 listed an empty directory. Job 3 counted that
listing. Both files appear in `review`. The independent audit entry stays.
Use the trial job ID from the listing, not a shell job number.

If you decide to undo the deletion, acknowledge each affected output by
its exact reported path. The new image still contains the old results.
Check them and explicitly rebuild the listing and count.

```sh
taiji trial run --job 1 --undo next.img --reviewed inventory --reviewed count
taiji --offline --disk next.img exec -c 'cat docs/README.md audit count'
taiji --offline --disk next.img exec -c 'ls docs > inventory && wc -l < inventory > count && cat count'
```

Expect `previous`, `keep`, `0`, then `1`. Use fresh trial and output paths.
Overlapping writers block undo. In the undo report, `remaining.review`
narrows the list when ordinary reads would return identical bytes and
lengths. Metadata, program loading and external inputs can escape this
check. Verify the candidate before using it. Both input images stay intact.

### Compare with jobs you accepted

Check the independent audit entry in the original trial before counting
job 4 as an example. Repeat that job in a second trial on the same base.
In the first terminal run the following.

```sh
taiji --disk base.img --socket ./vm.sock serve --trial again
```

After `ready`, use the second terminal.

```sh
taiji --socket ./vm.sock exec -c 'echo keep >> audit'
taiji --socket ./vm.sock stop
taiji trial again --job 1 --accepted run 4
```

Expect `history.samples=1` and `history.matches=1`. Repeat
`--accepted DIR JOB` for each distinct job you verified in other completed
trials. Omit old examples when the task changes. No history is saved by the
comparison. The caller chooses the examples every time.

`seen` counts prior jobs containing each current operation. Zero means
new to this sample. `missing` lists operations in every example but absent
now. A match compares sets of stages, operations and paths. Paths use
ASCII uppercase. Repeated writes count once. Creating and writing a
temporary file, then replacing a file in the same directory, counts as a
replacement of the destination. See `changes` for the actual names.
Check file contents separately. A match grants no permission to skip review.

## Check which queries to repeat

**Mac host · Case 15.** An agent reads a header and counts the bytes in the same file.
It uses the count to decide whether to export files over 100 bytes. The first
file is 69 bytes long, so there is no export job to inspect.

Start in a new directory. Use the same directory in both terminals and run
`export PATH="/Applications/Taiji OS.app/Contents/Resources:$PATH"` in each.
In the first terminal, create the file and start a trial.

```sh
taiji --offline --disk base.img exec -c 'cat /examples/pipes.rs > code'
taiji --disk base.img --socket ./vm.sock serve --trial checks
```

After `ready`, use the second terminal. Save the answers on the host.

```sh
taiji --socket ./vm.sock exec -c 'head -c 16 code' > header
taiji --socket ./vm.sock exec -c 'wc -c code' > count
taiji --socket ./vm.sock stop
cat count
```

After the first terminal exits, append a second file on the original disk.
Compare that stopped disk with the trial. Name each decision and the job
that supplied its input. Repeat the same name to add more inputs.

```sh
taiji --offline --disk base.img exec -c 'cat /examples/limits.rs >> code'
taiji trial checks --against base.img --decision header 1 --decision export 2
```

Expect `"same_reads":[1]` and `"decisions":{"export":[2],"header":[]}`.
Keep the saved header. Job 2 requested 512 bytes and got only 69. It would
now get more, so repeat the count and reconsider the skipped export.

```sh
taiji --offline --disk base.img exec -c 'wc -c code' > count
cat count
```

The new count is 128. The caller decides what to export. Taiji never runs
the commands again or saves their answers for you.

Use this check for deterministic, successful, read-only queries. Keep the
command, tools, stdin, environment and inputs outside the work disk fixed.
Check any dependency on metadata, time or other state separately. Compare
`disk_sha256` with the exact disk version you plan to use. Keep it stopped
until you act on the report. `same_reads` covers recorded file reads only.
Inspect `review` for changed reads, writes, directory listings, shared mappings
and jobs without a verifiable read. If in doubt, repeat the query.

## Downloads

| Download | Run it |
| --- | --- |
| [Mac app (.dmg)](https://github.com/huggingai/taiji-os/releases/download/v0.3.0/taiji-os-0.3.0-macos-arm64.dmg) | Apple Silicon, macOS 11.3 or later. Open the disk image and drag Taiji OS into Applications. QEMU is included. The app is ad-hoc signed and has not been notarized by Apple. |
| [Linux or Windows with QEMU (.tar.gz)](https://github.com/huggingai/taiji-os/releases/download/v0.3.0/taiji-os-0.3.0-aarch64-virt.tar.gz) | Extract the archive and follow the command in its README using the host’s `qemu-system-aarch64`. Keep the same work disk between boots to retain files. |

### Verify the download

Compare your download’s SHA-256 digest with its entry in [SHA256SUMS](https://github.com/huggingai/taiji-os/releases/download/v0.3.0/SHA256SUMS). Version 0.3.0 uses the same QEMU and GLib binaries as preview 22. The shared source archive contains the dependency sources, both patches and the build script. [Download the Mac runtime sources](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.22/taiji-os-0.1.0-preview.22-macos-runtime-sources.tar)

## Get a job report on the Mac host

Close the guest window and run this in a writable directory in Terminal.

```sh
taiji='/Applications/Taiji OS.app/Contents/Resources/taiji'
"$taiji" --offline exec --report-fd 3 -c 'limit --pages 8 cat /examples/pipes.rs | wc -c' 3>job.jsonl
cat job.jsonl
```

The pipeline prints `69`. A separate JSON line in `job.jsonl` gives the status of both stages, peak page use and file I/O for that exact call. No second query is needed.

## Reconnect without submitting twice

**Mac host.** Use a new empty directory. In one terminal, start an offline VM and leave it running after it prints `ready`.

```sh
taiji='/Applications/Taiji OS.app/Contents/Resources/taiji'
mkdir inputs && echo original > inputs/note.txt
"$taiji" --offline --source inputs --disk work.img --socket ./work.sock serve
```

In another terminal in the same directory, reserve an ID and save it before submitting. This lets a new client check the job even if the submission reply was lost.

```sh
taiji='/Applications/Taiji OS.app/Contents/Resources/taiji'
"$taiji" --socket ./work.sock exec -- jobs --reserve > job.id
id=$(cat job.id)
"$taiji" --socket ./work.sock exec -c "jobs --start $id cat /examples/pipes.rs | wc -c > bytes"
"$taiji" --socket ./work.sock exec -- jobs --stages "$id"
"$taiji" --socket ./work.sock exec -- wait --stages "$id" && "$taiji" --socket ./work.sock exec -- cat bytes
```

Look for `Running` or `Done 0 0`, then `0 0` and `69`. A reserved ID accepts one submission. The running shell retains up to 16 IDs. If you see `Expired`, inspect the output before trying again. IDs do not survive a reboot.

## Check which version of a file the VM sees

**Mac host · Case 02.** Continue in the second terminal. Change the host file while the VM is running, then read it again after a cold boot.

```sh
echo changed > inputs/note.txt
"$taiji" --socket ./work.sock exec -- cat /src/note.txt
"$taiji" --socket ./work.sock stop
"$taiji" --offline --source inputs --disk work.img exec -- cat /src/note.txt /bytes
```

The running shell prints `original`. The new guest prints `changed` and `69`. Booting refreshes the read-only snapshot in `/src`. The result on the work disk survives.

## Run a command from Python

Install the Mac app above and use Python 3.9 or later. The [client](agent/taiji_agent.py) uses only the standard library. From a checkout of this repository, run the [budget example](agent/budget.py).

```sh
python3 agent/budget.py
```

At seven pages, the second stage cannot start. The example checks the report, retries this read-only pipeline once with eight pages, and prints `69` to stdout. The decisions go to stderr. Check the result before retrying other jobs. A job can finish successfully after a denied allocation.

```python
from agent.taiji_agent import run

result = run(["wc", "-w"], input=b"one two three\n")
print(result.returncode, result.stdout, result.stderr)

pipeline = run("cat /examples/pipes.rs | wc -c")
print(pipeline.reports[0]["stage_exits"])  # [0, 0]
```

Pass a list for literal arguments, or a string for the guest shell. Each call starts offline with a disposable work disk. Use `disk="work.img"` to keep guest files, `source="project"` to expose a read-only snapshot at `/src`, or `socket="work.sock"` to join a running guest with its existing disk, source and network settings. Set `cli=` to the launcher path if you installed the app elsewhere.

`returncode` covers the entire command. Each attempted foreground job has one report in execution order. Builtins and skipped commands can leave `reports` empty. Stdout and stderr stay separate as bytes.

The [Apache-2.0 license](agent/LICENSE) covers the Python client and example in `agent/` only. The kernel, release binaries and third-party components are outside this grant.

## Optional query expansion

On native QEMU, run these commands at the guest prompt to install Lexpand and search with its offline model. The browser emulator currently reports a model validation error for this example.

```sh
pkg add /bin/packages/le.tar
echo 'Proximal Policy Optimization Algorithms' > titles.txt
le --model /bin/packages/lexpand.lxp PPO | rg -iF -f - titles.txt
```
