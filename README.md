# Taiji OS

Taiji OS is a small Rust operating system that boots to a shell. An external agent can send a command, pipe in data, and read stdout, stderr and the exit status.

[Boot in your browser](https://taiji-os.huggingai.cn/#browser) · [Download the developer preview](https://github.com/huggingai/taiji-os/releases/tag/v0.1.0-preview.27) · [Python client](#run-a-command-from-python) · [Changelog](CHANGELOG.md)

## Try a two-way pipe

This example runs on a fresh disk at the `taiji$` prompt.

```sh
lookup | follow /examples/pipes.rs '= [Pipe<' 'const ' ': usize'
```

`follow` reads a line containing `Pipe<BLOCK>`. It asks `lookup` for the definition of `BLOCK` through the same pipe and prints the source line it gets back.

```rust
const BLOCK: usize = 512;
```

Type `help cases` for more examples and `exit` to shut down.

## Teach a lookup route

At the guest prompt, run these two searches in order. Both use the built-in shell limits example.

```sh
lookup --intent series --reuse --stats | follow /examples/limits.rs 'MAX_LINE: usize = ' x y
lookup --intent series --delegate --stats | follow /examples/limits.rs 'MAX_STAGES: usize = ' x y
```

The first search returns the line with the 1024-byte command limit and reports `feedback=saved`. The next one returns the four-stage pipeline limit. Its receipt shows `prior=agent` and `selected=reuse`. When searching your own read-only source snapshot, you can also specify `--scan` to change the preference.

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

The first pipeline can borrow an extra page to write larger blocks. The Mac host report normally shows `peak_pages=9`. The second pipeline keeps the small buffer. Look for `peak=8`, `denied=0` and three matching byte counts before the total.

## Downloads

| Download | Run it |
| --- | --- |
| [Mac app (.dmg)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.27/taiji-os-0.1.0-preview.27-macos-arm64.dmg) | Apple Silicon, macOS 11.3 or later. Open the disk image and drag Taiji OS into Applications. QEMU is included. This preview is ad-hoc signed and has not been notarized by Apple. |
| [Linux or Windows with QEMU (.tar.gz)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.27/taiji-os-0.1.0-preview.27-aarch64-virt.tar.gz) | Extract the archive and follow the command in its README using the host’s `qemu-system-aarch64`. Keep the same work disk between boots to retain files. |

### Get a job report on the Mac host

Close the guest window and run this in a writable directory in Terminal.

```sh
taiji='/Applications/Taiji OS.app/Contents/Resources/taiji'
"$taiji" --offline exec --report-fd 3 -c 'limit --pages 8 cat /examples/pipes.rs | wc -c' 3>job.jsonl
cat job.jsonl
```

The pipeline prints `69`. A separate JSON line in `job.jsonl` gives the status of both stages, peak page use and file I/O for that exact call. No second query is needed.

### Run a command from Python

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

### Verify the download

Compare your download’s SHA-256 digest with its entry in [SHA256SUMS](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.27/SHA256SUMS). Preview 27 uses the same QEMU and GLib binaries as preview 22. The shared source archive contains the dependency sources, both patches and the build script. [Download the Mac runtime sources](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.22/taiji-os-0.1.0-preview.22-macos-runtime-sources.tar)

## Optional query expansion

On native QEMU, run these commands at the guest prompt to install Lexpand and search with its offline model. The browser emulator currently reports a model validation error for this example.

```sh
pkg add /bin/packages/le.tar
echo 'Proximal Policy Optimization Algorithms' > titles.txt
le --model /bin/packages/lexpand.lxp PPO | rg -iF -f - titles.txt
```
