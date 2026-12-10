# Taiji OS

Taiji OS is a small Rust operating system that boots to a shell. An external agent can send a command, pipe in data, and read stdout, stderr and the exit status.

[Boot in your browser](https://taiji-os.huggingai.cn/#browser) · [Download the developer preview](https://github.com/huggingai/taiji-os/releases/tag/v0.1.0-preview.23)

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

## Run locally

| Download | Run it |
| --- | --- |
| [Mac app (.dmg)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.23/taiji-os-0.1.0-preview.23-macos-arm64.dmg) | Apple Silicon, macOS 11.3 or later. Open the disk image and drag Taiji OS into Applications. QEMU is included. This preview is ad-hoc signed and has not been notarized by Apple. |
| [AArch64 image (.tar.gz)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.23/taiji-os-0.1.0-preview.23-aarch64-virt.tar.gz) | Extract the archive and follow the command in its README using the host’s `qemu-system-aarch64`. Keep the same work disk between boots to retain files. |
| [Browser edition (.zip)](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.23/taiji-os-0.1.0-preview.23-web.zip) | Extract and serve the directory as a static site over HTTPS or localhost with the included cross-origin isolation headers. Start the guest in a desktop browser. |

After closing the guest window, you can call the guest from a Mac terminal.

```sh
cd '/Applications/Taiji OS.app/Contents/Resources'
./taiji --offline exec -c 'help cases'
```

Each release includes file checksums. Preview 23 uses the same QEMU and GLib binaries as preview 22. The shared source archive contains the dependency sources, both patches and the build script. [Download the Mac runtime sources](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.22/taiji-os-0.1.0-preview.22-macos-runtime-sources.tar)

## Optional query expansion

If a document might spell out an acronym, you can ask Lexpand for search terms and pass them to `rg`. For example, this guest pipeline finds a paper titled *Proximal Policy Optimization Algorithms* from the query `PPO`.

```sh
le --model /usr/local/share/le-0.1.1.lxp PPO | rg -iF -f - titles.txt
```

The optional bundle includes the AArch64 command, offline model and installation instructions for a persistent work disk. [Download Lexpand 0.1.1 for Taiji OS](https://github.com/huggingai/taiji-os/releases/download/v0.1.0-preview.23/taiji-le-0.1.1-aarch64.tar.gz)
