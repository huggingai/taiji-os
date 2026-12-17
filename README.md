# Taiji OS

Taiji OS is a small Rust operating system that boots to a shell. An external agent can send a command, pipe in data, and read stdout, stderr and the exit status.

[Boot in your browser](https://taiji-os.huggingai.cn/#browser) · [Download the developer preview](https://github.com/huggingai/taiji-os/releases/tag/v0.1.0-preview.25) · [Changelog](CHANGELOG.md)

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

At the guest prompt, try the same pipeline with two allowances.

```sh
limit --profile guide --pages 7 cat /README.md | wc -c
limit --profile guide --pages 8 cat /README.md | wc -c
limit --profile guide
```

The first command fails to start the second stage. The second prints the guide’s byte count. The query shows both budgets, newest first. On the seven-page row, `limit_mask=2` identifies the second stage.

Use a name for comparable inputs. The shell remembers the last eight runs for each of eight recently updated name and budget pairs. A program can recover from a denied request, so check its status and output before deciding to retry. Clients connected to the same running shell can query the history until shutdown.

## Downloads

| Download | Run it |
| --- | --- |
| [Mac app (.dmg)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.25/taiji-os-0.1.0-preview.25-macos-arm64.dmg) | Apple Silicon, macOS 11.3 or later. Open the disk image and drag Taiji OS into Applications. QEMU is included. This preview is ad-hoc signed and has not been notarized by Apple. |
| [Linux or Windows with QEMU (.tar.gz)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.25/taiji-os-0.1.0-preview.25-aarch64-virt.tar.gz) | Extract the archive and follow the command in its README using the host’s `qemu-system-aarch64`. Keep the same work disk between boots to retain files. |

After closing the guest window, you can call the guest from a Mac terminal.

```sh
cd '/Applications/Taiji OS.app/Contents/Resources'
./taiji --offline exec -c 'help cases'
```

Compare your download’s SHA-256 digest with its entry in [SHA256SUMS](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.25/SHA256SUMS). Preview 25 uses the same QEMU and GLib binaries as preview 22. The shared source archive contains the dependency sources, both patches and the build script. [Download the Mac runtime sources](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.22/taiji-os-0.1.0-preview.22-macos-runtime-sources.tar)

## Optional query expansion

On native QEMU, run these commands at the guest prompt to install Lexpand and search with its offline model. The browser emulator currently reports a model validation error for this example.

```sh
pkg add /bin/packages/le.tar
echo 'Proximal Policy Optimization Algorithms' > titles.txt
le --model /bin/packages/lexpand.lxp PPO | rg -iF -f - titles.txt
```
