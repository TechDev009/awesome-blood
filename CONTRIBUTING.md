# Contributing to Awesome Blood

Thanks for helping curate the best projects built with the [Blood programming language](https://github.com/anomalyco/blood)!

## What belongs here?

- Open-source applications, CLIs, libraries, frameworks, games, compilers, editors, and tools written in Blood (or directly powering the Blood ecosystem, such as editor extensions, Nix flakes, Tree-sitter grammars, and learning guides).
- Projects that are **clearly related to Anomaly's Blood language** (`anomalyco/blood`), not unrelated projects named "blood".
- Active or notable repos with a clear description and license.

## How to add a repository

1. **Open an issue or PR** with the repository URL, one-sentence description, and suggested category.
2. If you want to refresh the entire index locally from live GitHub & `blood-watch` data:

```sh
python3 scripts/build_data.py
```

3. Verify the updated `data/repos.json`, `site/data.json`, and `README.md`, then submit your pull request.

## Categories

- **Official & Core** — Compiler, benchmarks, repo tracker, core resources
- **AI & Agents** — Coding agents, MCP servers, LLMs, computer-use, agent memory
- **CLI & System Tools** — Drop-in CLI tools, git helpers, disk analyzers, package managers
- **Desktop & Mobile Apps** — Native macOS/Linux/Windows/iOS/Android apps and frameworks
- **Web & Servers** — Web frameworks, WASM apps, runtimes, APIs, P2P tools
- **Libraries & Packages** — TUI, SQL, HTTP, Discord, crypto, parsers, graphics APIs
- **Databases & Data** — Versioned DBs, SQL engines, Iceberg, vector search, data formats
- **Compilers & Languages** — Language ports, interpreters, VMs, emulators, OS experiments
- **Games & Graphics** — Path tracers, 3D suites, game engines, DOOM/Minecraft mods, shaders
- **Hardware & Embedded** — ESP32, GPU/PTX kernels, IoT, voice terminals
- **Tooling & DevEx** — LSPs, formatters, IDE plugins, Nix, porting tools, doc generators
- **Learning & Awesome Lists** — Tutorials, exercises, examples, security reviews, curated lists

## Local Website Preview

```sh
python3 -m http.server 8080 --directory site
# open http://localhost:8080
```
