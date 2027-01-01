#!/usr/bin/env python3
"""
Build the curated Awesome Blood dataset, README.md, and site/data.json
from live/cached Blood ecosystem sources:
  - anomalyco/blood-watch (data/latest.json)
  - neiii/awesome-blood (projects.json)
  - ExtraBinoss/awesome-blood (README.md)
  - GitHub Search API live snapshots (optional, freshens star counts)

Run:
  python3 scripts/build_data.py --from-cache
  python3 scripts/build_data.py                 # fetches fresh data via gh CLI
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"

# Official built-in apps & resources inside anomalyco/blood or blood-lang.org
OFFICIAL_EXTRAS: list[dict[str, Any]] = [
    {
        "id": "blood-lang/bgrep",
        "name": "bgrep",
        "owner": "anomalyco",
        "repo": "anomalyco/blood",
        "url": "https://blood-lang.org/bgrep",
        "githubUrl": "https://github.com/anomalyco/blood/tree/HEAD/apps/bgrep",
        "description": "Drop-in ripgrep replacement with rg flags, --json output, PCRE-style lookaround and backreferences, and built-in .gz/.zst search — zero C or PCRE2.",
        "category": "CLI & System Tools",
        "tags": ["official", "cli", "grep", "search", "regex"],
        "official": True,
        "featured": True,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/bgrep",
    },
    {
        "id": "blood-lang/bfd",
        "name": "bfd",
        "owner": "anomalyco",
        "repo": "anomalyco/blood",
        "url": "https://blood-lang.org/bfd",
        "githubUrl": "https://github.com/anomalyco/blood/tree/HEAD/apps/bfd",
        "description": "Parallel drop-in replacement for fd that honors .gitignore, .ignore, and .fdignore with fd's file types, filters, and exec.",
        "category": "CLI & System Tools",
        "tags": ["official", "cli", "find", "files"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/bfd",
    },
    {
        "id": "blood-lang/bdu",
        "name": "bdu",
        "owner": "anomalyco",
        "repo": "anomalyco/blood",
        "url": "https://blood-lang.org/bdu",
        "githubUrl": "https://github.com/anomalyco/blood/tree/HEAD/apps/bdu",
        "description": "Disk usage analyzer with an interactive streaming TUI and scriptable modes including JSON and ncdu export, matching du to the byte.",
        "category": "CLI & System Tools",
        "tags": ["official", "cli", "disk", "tui"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/bdu",
    },
    {
        "id": "blood-lang/bjq",
        "name": "bjq",
        "owner": "anomalyco",
        "repo": "anomalyco/blood",
        "url": "https://blood-lang.org/bjq",
        "githubUrl": "https://github.com/anomalyco/blood/tree/HEAD/apps/bjq",
        "description": "Streaming jq replacement with bindings, reduce/foreach, update operators, formatters, and a pure-Blood regex engine built for NDJSON.",
        "category": "CLI & System Tools",
        "tags": ["official", "cli", "json", "ndjson"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/bjq",
    },
    {
        "id": "blood-lang/bawk",
        "name": "bawk",
        "owner": "anomalyco",
        "repo": "anomalyco/blood",
        "url": "https://blood-lang.org/bawk",
        "githubUrl": "https://github.com/anomalyco/blood/tree/HEAD/apps/bawk2",
        "description": "POSIX awk with SIMD field scanning and a built-in lazy DFA regex engine, benchmarked against mawk and gawk.",
        "category": "CLI & System Tools",
        "tags": ["official", "cli", "awk", "simd"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/bawk",
    },
    {
        "id": "anomalyco/tree-sitter-blood",
        "name": "tree-sitter-blood",
        "owner": "anomalyco",
        "repo": "anomalyco/tree-sitter-blood",
        "url": "https://github.com/anomalyco/tree-sitter-blood",
        "githubUrl": "https://github.com/anomalyco/tree-sitter-blood",
        "description": "Official Tree-sitter grammar and generated parser mirror for Blood editor integrations.",
        "category": "Tooling & DevEx",
        "tags": ["official", "tree-sitter", "editor", "grammar"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 0.0,
        "stars": 4,
        "forks": 0,
        "language": "C",
        "license": "MIT",
        "pushedAt": "2026-12-22T11:01:02Z",
        "createdAt": "2026-12-18T00:00:00Z",
    },
    {
        "id": "anomalyco/blood-watch",
        "name": "blood-watch",
        "owner": "anomalyco",
        "repo": "anomalyco/blood-watch",
        "url": "https://github.com/anomalyco/blood-watch",
        "githubUrl": "https://github.com/anomalyco/blood-watch",
        "description": "Official tracker of public Blood repositories on GitHub, written in Blood with daily snapshots, LOC tracking, and star history.",
        "category": "Official & Core",
        "tags": ["official", "tracker", "analytics", "web"],
        "official": True,
        "featured": True,
        "curated": True,
        "bloodShare": 0.85,
        "stars": 7,
        "forks": 0,
        "language": "Blood",
        "license": "MIT",
        "pushedAt": "2026-12-24T23:14:50Z",
        "createdAt": "2026-12-20T00:00:00Z",
    },
    {
        "id": "anomalyco/homebrew-tap",
        "name": "homebrew-tap",
        "owner": "anomalyco",
        "repo": "anomalyco/homebrew-tap",
        "url": "https://github.com/anomalyco/homebrew-tap",
        "githubUrl": "https://github.com/anomalyco/homebrew-tap",
        "description": "Official Homebrew formulae for each Blood CLI tool, plus blood-tools to install all five at once.",
        "category": "Tooling & DevEx",
        "tags": ["official", "homebrew", "installer", "macos"],
        "official": True,
        "featured": False,
        "curated": True,
        "bloodShare": 0.0,
        "language": "Ruby",
        "license": "MIT",
        "installCmd": "brew install anomalyco/tap/blood-tools",
    },
]

# Hand-picked spotlight repos (always featured if present)
FEATURED_SLUGS = {
    "anomalyco/blood",
    "anomalyco/crypt",
    "anomalyco/thorn",
    "anomalyco/bpack",
    "anomalyco/casket",
    "anomalyco/thermite",
    "anomalyco/blood-benchmarks",
    "anomalyco/blood-watch",
    "blood-lang/bgrep",
    "cyriltovena/leech",
    "danielwh2/native-kit",
    "erkamyaman/blood-native",
    "kllymx/firecrawl-blood",
    "orhun/batatui",
    "0xkernveil/blooddb",
    "vixhal-baraiya/microgpt-blood",
    "marrowmc/marrow",
    "hona/marrow",
    "bengfly/retina",
    "vincentkoc/blood-anything",
    "galfrevn/typ0",
    "devagrawal09/clots",
    "urosnikolic/bloodql",
    "robzilla1738/blood-computer-use",
    "robzilla1738/blood-transfusion",
    "tryalan-ai/bpip",
    "ryuzcorp/blade",
    "vercel-labs/blood-xxh3",
    "r44vc0rp/bloom",
    "nexxeln/torrential",
    "nexxeln/btorrent",
    "anveld-dev/bandage",
    "matthewp/artery",
    "rvcas/spatter",
    "matsilva/bloodlings",
}

# Explicit community & maintainer repos always fetched live and kept curated
COMMUNITY_INCLUDES: dict[str, str] = {
    "usecallback/heme": "AI & Agents",
    "techdev009/blood-plasma": "Libraries & Packages",
    "techdev009/bloodydb": "Databases & Data",
    "techdev009/fast-code-graph": "AI & Agents",
    "techdev009/awesome-blood": "Learning & Awesome Lists",
    "ogentoai/bloodseo": "Web & Servers",
    # Community submissions (#1-#9)
    "qromadigital/sculptis": "Games & Graphics",
    "yuseferi/blood-contrib": "Libraries & Packages",
    "yuseferi/blood-actionlint": "Tooling & DevEx",
    "yuseferi/blood-apidiff": "Tooling & DevEx",
    "yuseferi/blood-compat": "Tooling & DevEx",
    "yuseferi/blood-hadolint": "Tooling & DevEx",
    "yuseferi/blood-load": "CLI & System Tools",
    "yuseferi/blood-lychee": "CLI & System Tools",
    "yuseferi/blood-repocheck": "Tooling & DevEx",
    "yuseferi/blood-watchexec": "CLI & System Tools",
    "tethor/artery": "Desktop & Mobile Apps",
    "pranshubasak/bloodtray": "Desktop & Mobile Apps",
    "vhailors/blood-projects": "Learning & Awesome Lists",
    "aoprisan/ccsync": "CLI & System Tools",
  "yanstd888/bloodwall": "AI & Agents",
    "v2nt/bleedability": "CLI & System Tools",
    "levitateos/bloodloss": "Compilers & Languages",
    "undetectedlabs/blood-browser-stealth": "Web & Servers",
    "zul-qarnain/blood-instructor": "AI & Agents",
    "z99we/bloodkit": "Tooling & DevEx",
    "blood-labs/blood-dav": "Web & Servers",
    "levi1queda/blood-wayland": "Libraries & Packages",
    "saie12/blood-embedded": "Hardware & Embedded",
    "codeceptjs/bloodcept": "Tooling & DevEx",
    "duketopceo/bleed-git": "CLI & System Tools",
    "caionunespn/rubro": "Desktop & Mobile Apps",
    "culpritsql/blood-mssql": "Libraries & Packages",
    "coinpaprika/dexpaprika-sdk-blood": "Libraries & Packages",
    "kriai/drip": "Desktop & Mobile Apps",
    "wazirrohiman/bloodwings-core": "Games & Graphics",
    "lazy9sascha/contract-as-a-code": "Tooling & DevEx",
    "wes/bloodbank": "Tooling & DevEx",
    "hu553in/garrote": "CLI & System Tools",
    "abaans/hemoglyph": "Games & Graphics",
    "abaans/liquid-blood": "Games & Graphics",
    "gernot-ohner/simpulse": "Libraries & Packages",
    "gilbertsahumada/pib": "AI & Agents",
    "madewithblood/gpuvista-oss": "Web & Servers",
}

DESCRIPTION_OVERRIDES: dict[str, str] = {
    "aoprisan/ccsync": "Sync and back up Claude Code state across machines, with git sync, encrypted archives, profiles and a TUI. Blood port in /blood.",
    "madewithblood/gpuvista-oss": "Self-hosted GPU cloud price and availability tracker with a web dashboard, read-only API, and PostgreSQL history.",
}

EXTERNAL_EXTRAS: list[dict[str, Any]] = [
    {
        "id": "gitlab/AhmedWael216/blooddoc",
        "name": "blooddoc",
        "owner": "AhmedWael216",
        "repo": "AhmedWael216/blooddoc",
        "url": "https://gitlab.com/AhmedWael216/blooddoc",
        "githubUrl": "https://gitlab.com/AhmedWael216/blooddoc",
        "homepage": "https://ahmedwael216.gitlab.io/blooddoc/index.html",
        "description": "A fast website documentation builder written in Blood.",
        "category": "Tooling & DevEx",
        "tags": ["cli", "docs", "gitlab"],
        "official": False,
        "featured": False,
        "curated": True,
        "bloodShare": 1.0,
        "language": "Blood",
        "license": "",
        "cloneCmd": "git clone https://gitlab.com/AhmedWael216/blooddoc.git",
    },
]

# Explicit false positives / unrelated repos to exclude
EXCLUDED_PATTERNS = re.compile(
    r"(bloodstrike|blood-donation|blood_donation|bloodbank|blood-bank|"
    r"blood-donor|blood-flow-restriction|bloodtype|plasma-donor|"
    r"nitro-boost-max|healthy-wealthy|lifechain|blood-sugar|blood-pressure|"
    r"blood-glucose|hemoglob|phlebotom|hematolog)",
    re.I,
)

EXCLUDED_EXACT = {
    "shrutika-goyal/bloodstrike-helper",
    "r5n-labs/vscode-snippets",
    "bigwhite/experiments",
    "codecrafters-io/build-your-own-redis",
    "jamesward/easyracer",
    "indexable-inc/blaze",
    "openagentsinc/openagents",
    "zupat/related_post_gen",
    "everruns/bashkit",
    "arjaythedev/twelve-dollar-server-challenge",
    "evmts/guillotine",
    "irfndi/prism-liquidity-agent",
    "purefunctor/purescript-iris",
    "harjjotsinghh/helicon",
    "rustiphyde/blood_lang",
    "jkindrix/blood",
    "edmundmiller/dotfiles",
    "lassejlv/skills",
}

CATEGORY_ORDER = [
    "Official & Core",
    "AI & Agents",
    "CLI & System Tools",
    "Desktop & Mobile Apps",
    "Web & Servers",
    "Libraries & Packages",
    "Databases & Data",
    "Compilers & Languages",
    "Games & Graphics",
    "Hardware & Embedded",
    "Tooling & DevEx",
    "Learning & Awesome Lists",
]

EXTRABINOSS_CAT_MAP = {
    "Web apps": "Web & Servers",
    "Desktop apps": "Desktop & Mobile Apps",
    "Mobile apps": "Desktop & Mobile Apps",
    "Games": "Games & Graphics",
    "AI and coding agents": "AI & Agents",
    "Creative tools": "Games & Graphics",
    "Command line": "CLI & System Tools",
    "Hardware": "Hardware & Embedded",
    "Servers and APIs": "Web & Servers",
    "Networking": "Libraries & Packages",
    "Operating systems": "Compilers & Languages",
    "Databases and data formats": "Databases & Data",
    "Libraries": "Libraries & Packages",
    "Game engines and tools": "Games & Graphics",
    "Developer tools": "Tooling & DevEx",
    "Learning": "Learning & Awesome Lists",
}


def gh_api(path: str) -> Any:
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def download_gh_file(repo: str, path: str, dest: Path) -> bool:
    r = subprocess.run(
        ["gh", "api", f"repos/{repo}/contents/{path}", "--jq", ".download_url"],
        capture_output=True,
        text=True,
    )
    url = r.stdout.strip()
    if r.returncode != 0 or not url:
        return False
    dl = subprocess.run(["curl", "-fsSL", url, "-o", str(dest)], capture_output=True)
    return dl.returncode == 0 and dest.exists() and dest.stat().st_size > 0


def parse_extrabinoss(path: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return result
    current_cat = "Libraries & Packages"
    text = path.read_text(encoding="utf-8", errors="replace")
    link_re = re.compile(
        r"^- \[([^\]]+)\]\(https://github\.com/([^/\s)]+/[^/\s)#?]+)[^)]*\)"
        r"(?:\s*\(\[`@[^`]+`\]\([^)]+\)\))?\s*[—-]\s*(.+?)(?:\s*·\s*`([\d,]+)\s*LOC`)?\s*$"
    )
    for line in text.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading in EXTRABINOSS_CAT_MAP:
                current_cat = EXTRABINOSS_CAT_MAP[heading]
            continue
        m = link_re.match(line.strip())
        if not m:
            continue
        display, full_name, desc, loc_str = m.groups()
        key = full_name.lower()
        loc = int(loc_str.replace(",", "")) if loc_str else 0
        result[key] = {
            "full_name": full_name,
            "display_name": display.strip(),
            "description": desc.strip(),
            "category": current_cat,
            "loc": loc,
        }
    return result


def parse_neiii(path: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return result
    data = json.loads(path.read_text(encoding="utf-8"))
    for p in data.get("projects", []):
        url = p.get("url", "").rstrip("/")
        m = re.match(r"^https://github\.com/([^/]+/[^/?#]+)$", url)
        if not m:
            continue
        fn = m.group(1)
        result[fn.lower()] = {
            "full_name": fn,
            "display_name": p.get("name", fn.split("/")[-1]),
            "description": p.get("description", ""),
            "neiii_cat": p.get("category", ""),
            "neiii_subcat": p.get("subcategory") or "",
        }
    return result


def classify_category(name: str, desc: str, topics: list[str], owner: str, hint: str | None = None) -> str:
    low_name = name.lower()
    low_desc = (desc or "").lower()
    low_all = f"{low_name} {low_desc} {' '.join(topics).lower()}"

    if owner.lower() == "anomalyco":
        if any(k in low_name for k in ("blood", "blood-benchmarks", "blood-watch")):
            return "Official & Core"
        if any(k in low_name for k in ("thorn", "bpack", "casket", "thermite")):
            return "CLI & System Tools"
        if "tree-sitter" in low_name or "homebrew" in low_name:
            return "Tooling & DevEx"
        if "crypt" in low_name:
            return "Desktop & Mobile Apps"
        if "psychoscript" in low_name:
            return "Compilers & Languages"

    # Awesome lists / learning always win
    if "awesome-blood" in low_name or "awesome blood" in low_desc or "bloodlings" in low_name:
        return "Learning & Awesome Lists"
    if any(k in low_all for k in ("tutorial", "by-example", "learn blood", "interactive lessons", "handbook", "course", "sample programs", "security review")):
        return "Learning & Awesome Lists"

    if hint and hint in CATEGORY_ORDER:
        return hint

    if any(k in low_all for k in ("esp32", "arduino", "rp2040", "raspberry", "stm32", "embedded", "firmware", "hardware", "cuda", "ptx", "nvidia", "dgx", "gpu kernel", "gpio", "riscv", "xtensa")):
        return "Hardware & Embedded"
    if any(k in low_all for k in ("mcp", "ai agent", "coding agent", "llm", "gpt", "transformer", "neural", "machine learning", "deep learning", "inference", "computer-use", "computer use", "rag", "embedding", "whisper", "dictation", "voice", "agent memory")):
        return "AI & Agents"
    if any(k in low_all for k in ("database", "sqlite", "postgres", "mysql", "clickhouse", "iceberg", "mongodb", "mongo", "redis", "vector search", "vector db", "sql query", "time-series", "timeseries", "duckdb", "parquet", "key-value", "kv store", "orm")):
        return "Databases & Data"
    if any(k in low_all for k in ("minecraft", "doom", "path tracer", "ray tracer", "ray-tracing", "vulkan", "webgl", "webgpu", "3d", "blender", "shader", "game engine", "2d game", "platformer", "roguelike", "tetris", "snake", "chess", "sprite", "graphics api", "renderer", "video from code", "animation")):
        return "Games & Graphics"
    if any(k in low_all for k in ("compiler", "interpreter", "virtual machine", "bytecode", "luau", "lua ", "php ", "typescript", "javascript runtime", "lisp", "scheme", "forth", "prolog", "emulator", "16-bit", "cpu emulator", "operating system", "kernel", "assembler", "scripting language", "preprocessor", "react compiler")):
        return "Compilers & Languages"
    if any(k in low_all for k in ("language server", "lsp", "formatter", "linter", "intellij", "vscode", "vs code", "neovim", "zed ", "tree-sitter", "nix ", "flake", "build system", "package manager", "porting", "blood-anything", "docs site", "benchmark", "testcontainers", "profiler", "debugger", "ci ", "homebrew")):
        return "Tooling & DevEx"
    if any(k in low_all for k in ("ios", "android", "expo", "react native", "uikit", "appkit", "desktop app", "macos", "native ui", "mail client", "email client", "video player", "screen recorder", "window manager", "pdf reader", "code editor", "database gui", "kanban")):
        return "Desktop & Mobile Apps"
    if any(k in low_all for k in ("durable objects", "web framework", "http", "openapi", "rest api", "websocket", "graphql", "cloudflare", "webassembly", "wasm", "html", "css", "dashboard", "invoice", "browser", "server", "proxy", "dns", "vpn", "mesh", "p2p", "encrypted file")):
        return "Web & Servers"
    if any(k in low_all for k in ("cli", "terminal", "ripgrep", "grep", "disk usage", "disk explorer", "file finder", "file explorer", "git worktree", "dotfile", "system monitor", "top ", "pip ", "uv ", "npm ", "docker", "oci image", "shell", "command line", "replacement for", "drop-in", "awk", "jq", "sed")):
        return "CLI & System Tools"
    if any(k in low_all for k in ("library", "sdk", "client", "driver", "parser", "serializer", "hash", "xxh3", "crypto", "tls", "tui", "ratatui", "bot library", "discord", "opentelemetry", "otel", "query builder", "typesetter", "framework", "crate", "package", "widget")):
        return "Libraries & Packages"
    return "CLI & System Tools"


def extract_tags(name: str, desc: str, topics: list[str], official: bool, blood_share: float, license_id: str) -> list[str]:
    tags: list[str] = []
    if official:
        tags.append("official")
    low = f"{name} {desc} {' '.join(topics)}".lower()
    keyword_map = [
        ("mcp", "mcp"),
        ("ai", "ai"),
        ("wasm", "wasm"),
        ("webassembly", "wasm"),
        ("tui", "tui"),
        ("gpu", "gpu"),
        ("metal", "macos"),
        ("macos", "macos"),
        ("linux", "linux"),
        ("windows", "windows"),
        ("ios", "mobile"),
        ("android", "mobile"),
        ("sql", "sql"),
        ("sqlite", "sqlite"),
        ("postgres", "postgres"),
        ("http", "http"),
        ("cli", "cli"),
        ("lsp", "lsp"),
        ("nix", "nix"),
        ("git", "git"),
        ("docker", "containers"),
        ("oci", "containers"),
        ("zero-unsafe", "zero-unsafe"),
        ("vector", "vector-search"),
        ("game", "game"),
        ("awesome", "awesome-list"),
    ]
    seen = set(tags)
    for needle, label in keyword_map:
        if needle in low and label not in seen:
            tags.append(label)
            seen.add(label)
        if len(tags) >= 5:
            break
    if blood_share >= 0.85 and "pure-blood" not in seen and len(tags) < 6:
        tags.append("pure-blood")
    return tags


def is_false_positive(full_name: str, desc: str, blood_share: float, in_curated: bool) -> bool:
    low_fn = full_name.lower()
    if low_fn in EXCLUDED_EXACT:
        return True
    if in_curated:
        return False
    if EXCLUDED_PATTERNS.search(f"{full_name} {desc}"):
        return True
    # Filter unrelated high-star repos that happen to contain 1 tiny .blood file
    if blood_share < 0.05 and not any(
        k in f"{low_fn} {(desc or '').lower()}"
        for k in ("blood", "anomalyco", "batatui", "bloodlings", "blood-lang", "bpip", "bgpu", "spatter")
    ):
        return True
    # Filter personal dotfiles / generic skills repos with low Blood share
    if blood_share < 0.25 and any(k in low_fn for k in ("/dotfiles", "/skills", "/nix-config", "/nvim")):
        return True
    return False


def fetch_github_search(dest: Path) -> list[dict[str, Any]]:
    """Query GitHub Search API for fresh Blood language repos & star counts."""
    queries = [
        "topic:blood-lang+created:>2026-12-10",
        "topic:bloodlang+created:>2026-12-10",
        "topic:blood+created:>2026-12-11",
        "blood-lang+created:>2026-12-10",
        '"written+in+Blood"+created:>2026-12-10',
        '"built+in+Blood"+created:>2026-12-10',
        '"built+with+Blood"+created:>2026-12-10',
        '"anomalyco/blood"+created:>2026-12-10',
        "awesome-blood+created:>2026-12-10",
    ]
    found: dict[str, dict[str, Any]] = {}
    # Always include fresh org repos for anomalyco so official stars/forks never go stale
    org_repos = gh_api("orgs/anomalyco/repos?per_page=100&sort=updated")
    if isinstance(org_repos, list):
        for r in org_repos:
            fn = r.get("full_name")
            if not fn:
                continue
            found[fn.lower()] = {
                "full_name": fn,
                "name": r.get("name") or fn.split("/")[-1],
                "owner": (r.get("owner") or {}).get("login") or fn.split("/")[0],
                "description": r.get("description") or "",
                "url": r.get("html_url") or f"https://github.com/{fn}",
                "homepage": r.get("homepage") or "",
                "stars": int(r.get("stargazers_count") or 0),
                "forks": int(r.get("forks_count") or 0),
                "language": r.get("language") or "Blood",
                "license": (r.get("license") or {}).get("spdx_id") if isinstance(r.get("license"), dict) else "",
                "topics": r.get("topics") or [],
                "created_at": r.get("created_at") or "",
                "pushed_at": r.get("pushed_at") or "",
                "archived": bool(r.get("archived")),
            }
    # Always fetch explicit community/maintainer includes directly
    for slug in COMMUNITY_INCLUDES:
        r = gh_api(f"repos/{slug}")
        if isinstance(r, dict) and r.get("full_name"):
            fn = r["full_name"]
            found[fn.lower()] = {
                "full_name": fn,
                "name": r.get("name") or fn.split("/")[-1],
                "owner": (r.get("owner") or {}).get("login") or fn.split("/")[0],
                "description": r.get("description") or "",
                "url": r.get("html_url") or f"https://github.com/{fn}",
                "homepage": r.get("homepage") or "",
                "stars": int(r.get("stargazers_count") or 0),
                "forks": int(r.get("forks_count") or 0),
                "language": r.get("language") or "Blood",
                "license": (r.get("license") or {}).get("spdx_id") if isinstance(r.get("license"), dict) else "",
                "topics": r.get("topics") or [],
                "created_at": r.get("created_at") or "",
                "pushed_at": r.get("pushed_at") or "",
                "archived": bool(r.get("archived")),
            }
    for q in queries:
        for page in (1, 2):
            data = gh_api(f"search/repositories?q={q}&sort=stars&order=desc&per_page=100&page={page}")
            if not data or not data.get("items"):
                break
            for r in data["items"]:
                fn = r.get("full_name")
                if not fn:
                    continue
                found[fn.lower()] = {
                    "full_name": fn,
                    "name": r.get("name") or fn.split("/")[-1],
                    "owner": (r.get("owner") or {}).get("login") or fn.split("/")[0],
                    "description": r.get("description") or "",
                    "url": r.get("html_url") or f"https://github.com/{fn}",
                    "homepage": r.get("homepage") or "",
                    "stars": int(r.get("stargazers_count") or 0),
                    "forks": int(r.get("forks_count") or 0),
                    "language": r.get("language") or "Blood",
                    "license": (r.get("license") or {}).get("spdx_id") if isinstance(r.get("license"), dict) else "",
                    "topics": r.get("topics") or [],
                    "created_at": r.get("created_at") or "",
                    "pushed_at": r.get("pushed_at") or "",
                    "archived": bool(r.get("archived")),
                }
            if len(data["items"]) < 100:
                break
    items = list(found.values())
    if items:
        dest.write_text(json.dumps(items, indent=2), encoding="utf-8")
    return items


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-cache", action="store_true", help="Use /tmp cached JSON files instead of live gh calls")
    args = ap.parse_args()

    bw_path = Path("/tmp/blood_watch_latest.json")
    neiii_path = Path("/tmp/neiii_projects.json")
    eb_path = Path("/tmp/extrabinoss_readme.md")
    raw_path = Path("/tmp/blood_repos_raw.json")

    if not args.from_cache:
        print("Fetching latest blood-watch snapshot...", file=sys.stderr)
        download_gh_file("anomalyco/blood-watch", "data/latest.json", bw_path)
        print("Fetching neiii/awesome-blood projects.json...", file=sys.stderr)
        download_gh_file("neiii/awesome-blood", "projects.json", neiii_path)
        print("Fetching ExtraBinoss/awesome-blood README.md...", file=sys.stderr)
        download_gh_file("ExtraBinoss/awesome-blood", "README.md", eb_path)
        print("Querying GitHub Search API for fresh Blood repos...", file=sys.stderr)
        try:
            fetched = fetch_github_search(raw_path)
            print(f"Found {len(fetched)} repos via GitHub Search API", file=sys.stderr)
        except Exception as exc:
            print(f"Warning: GitHub Search skipped ({exc})", file=sys.stderr)

    bw = json.loads(bw_path.read_text(encoding="utf-8")) if bw_path.exists() else {"repos": []}
    neiii = parse_neiii(neiii_path)
    eb = parse_extrabinoss(eb_path)
    raw_list = json.loads(raw_path.read_text(encoding="utf-8")) if raw_path.exists() else []
    raw_map = {r["full_name"].lower(): r for r in raw_list}

    # Merge repos keyed by lower(full_name)
    merged: dict[str, dict[str, Any]] = {}

    for r in bw.get("repos", []):
        fn = r["name"]
        key = fn.lower()
        merged[key] = {
            "id": fn,
            "name": fn.split("/")[-1],
            "owner": r.get("owner") or fn.split("/")[0],
            "repo": fn,
            "url": f"https://github.com/{fn}",
            "githubUrl": f"https://github.com/{fn}",
            "description": (r.get("description") or "").strip(),
            "stars": int(r.get("stars") or 0),
            "forks": int(r.get("forks") or 0),
            "codeLines": int(r.get("codeLines") or 0),
            "files": int(r.get("files") or 0),
            "bloodShare": float(r.get("bloodShare") or 0.0),
            "otherLanguage": r.get("otherLanguage") or "",
            "license": r.get("license") or "",
            "createdAt": r.get("createdAt") or "",
            "pushedAt": r.get("pushedAt") or "",
            "archived": bool(r.get("archived")),
            "group": r.get("group") or "community",
            "topics": [],
            "sources": ["blood-watch"],
        }

    # Freshen with live GitHub search metadata & add brand-new repos
    for key, r in raw_map.items():
        fn = r["full_name"]
        if key in merged:
            m = merged[key]
            m["stars"] = max(m["stars"], int(r.get("stars") or 0))
            m["forks"] = max(m["forks"], int(r.get("forks") or 0))
            if r.get("topics"):
                m["topics"] = r["topics"]
            if r.get("description") and len(r["description"]) > len(m["description"]):
                m["description"] = r["description"].strip()
            if r.get("pushed_at") and r["pushed_at"] > m["pushedAt"]:
                m["pushedAt"] = r["pushed_at"]
            if r.get("homepage"):
                m["homepage"] = r["homepage"]
            if not m["license"] and r.get("license"):
                m["license"] = r["license"]
            m["sources"].append("github")
        else:
            # Only add if genuinely Blood-related
            desc = (r.get("description") or "").strip()
            topics = r.get("topics") or []
            all_text = f"{fn} {desc} {' '.join(topics)}".lower()
            if key not in COMMUNITY_INCLUDES and not any(
                k in all_text
                for k in (
                    "blood-lang",
                    "bloodlang",
                    "written in blood",
                    "built in blood",
                    "built with blood",
                    "anomalyco/blood",
                    "blood programming",
                    "awesome-blood",
                    "for blood",
                    "in pure blood",
                    "in blood",
                )
            ):
                continue
            merged[key] = {
                "id": fn,
                "name": r.get("name") or fn.split("/")[-1],
                "owner": r.get("owner") or fn.split("/")[0],
                "repo": fn,
                "url": r.get("url") or f"https://github.com/{fn}",
                "githubUrl": r.get("url") or f"https://github.com/{fn}",
                "homepage": r.get("homepage") or "",
                "description": desc,
                "stars": int(r.get("stars") or 0),
                "forks": int(r.get("forks") or 0),
                "codeLines": 0,
                "files": 0,
                "bloodShare": 0.0,
                "otherLanguage": r.get("language") or "Blood",
                "license": r.get("license") or "",
                "createdAt": r.get("created_at") or "",
                "pushedAt": r.get("pushed_at") or "",
                "archived": bool(r.get("archived")),
                "group": "anomaly" if fn.lower().startswith("anomalyco/") else "community",
                "topics": topics,
                "sources": ["github"],
            }

    # Enrich with ExtraBinoss descriptions, LOC & categories
    eb_cats: dict[str, str] = {}
    for key, e in eb.items():
        eb_cats[key] = e["category"]
        if key in merged:
            m = merged[key]
            m["sources"].append("extrabinoss")
            if e["loc"] > m["codeLines"]:
                m["codeLines"] = e["loc"]
            if not m["description"] and e["description"]:
                m["description"] = e["description"]
            # Prefer concise ExtraBinoss display name if repo name is generic
            m.setdefault("displayName", e["display_name"])

    # Enrich with neiii/awesome-blood
    neiii_set: set[str] = set()
    for key, n in neiii.items():
        neiii_set.add(key)
        if key in merged:
            m = merged[key]
            m["sources"].append("neiii")
            if n["description"] and (not m["description"] or len(m["description"]) < 25):
                m["description"] = n["description"]
            m["displayName"] = n["display_name"]

    # Add official built-in CLI tools & extra anomalyco repos
    for extra in OFFICIAL_EXTRAS:
        key = extra["id"].lower()
        if key in merged:
            m = merged[key]
            m["official"] = True
            m["featured"] = bool(extra.get("featured")) or m.get("featured", False)
            m["curated"] = True
            if extra.get("installCmd"):
                m["installCmd"] = extra["installCmd"]
            if not m["description"]:
                m["description"] = extra["description"]
            if extra.get("url"):
                m["url"] = extra["url"]
        else:
            merged[key] = {
                "id": extra["id"],
                "name": extra["name"],
                "owner": extra["owner"],
                "repo": extra["repo"],
                "url": extra["url"],
                "githubUrl": extra["githubUrl"],
                "description": extra["description"],
                "stars": int(extra.get("stars") or 0),
                "forks": int(extra.get("forks") or 0),
                "codeLines": int(extra.get("codeLines") or 0),
                "files": int(extra.get("files") or 0),
                "bloodShare": float(extra.get("bloodShare") or 0.0),
                "otherLanguage": extra.get("language") or "Blood",
                "license": extra.get("license") or "MIT",
                "createdAt": extra.get("createdAt") or "",
                "pushedAt": extra.get("pushedAt") or "",
                "archived": False,
                "group": "anomaly",
                "topics": extra.get("tags") or [],
                "sources": ["official"],
                "official": True,
                "forcedCategory": extra["category"],
                "installCmd": extra.get("installCmd") or "",
            }

    # Add explicit non-GitHub community repos (e.g., GitLab)
    for extra in EXTERNAL_EXTRAS:
        key = extra["id"].lower()
        merged[key] = {
            "id": extra["id"],
            "name": extra["name"],
            "owner": extra["owner"],
            "repo": extra["repo"],
            "url": extra["url"],
            "githubUrl": extra["githubUrl"],
            "homepage": extra.get("homepage") or "",
            "description": extra["description"],
            "stars": int(extra.get("stars") or 0),
            "forks": int(extra.get("forks") or 0),
            "codeLines": int(extra.get("codeLines") or 0),
            "files": int(extra.get("files") or 0),
            "bloodShare": float(extra.get("bloodShare") or 0.0),
            "otherLanguage": extra.get("language") or "Blood",
            "license": extra.get("license") or "",
            "createdAt": extra.get("createdAt") or "",
            "pushedAt": extra.get("pushedAt") or "",
            "archived": False,
            "group": "community",
            "topics": extra.get("tags") or [],
            "sources": ["community"],
            "official": False,
            "curated": bool(extra.get("curated", True)),
            "forcedCategory": extra["category"],
            "cloneCmd": extra.get("cloneCmd") or "",
        }

    # Finalize, filter, classify
    final_items: list[dict[str, Any]] = []
    for key, m in merged.items():
        if m.get("archived"):
            continue
        in_curated_list = (key in neiii_set) or bool(m.get("official")) or bool(m.get("curated")) or (key in FEATURED_SLUGS) or (key in COMMUNITY_INCLUDES)
        if is_false_positive(m["id"], m["description"], m["bloodShare"], in_curated_list):
            continue
        # Skip empty, 0-star, no-description repos with < 200 LOC
        if not in_curated_list and m["stars"] == 0 and not m["description"] and m["codeLines"] < 200:
            continue

        # Normalize Anomalyco core/official flag
        is_official = bool(m.get("official")) or (
            m["owner"].lower() == "anomalyco"
            and m["repo"].lower() in {
                "anomalyco/blood",
                "anomalyco/thorn",
                "anomalyco/bpack",
                "anomalyco/casket",
                "anomalyco/thermite",
                "anomalyco/crypt",
                "anomalyco/psychoscript",
                "anomalyco/blood-benchmarks",
                "anomalyco/blood-watch",
                "anomalyco/tree-sitter-blood",
                "anomalyco/homebrew-tap",
            }
        )

        # Filter out 0-bloodShare noise from anomalyco (hex=1%, baku=2%, isocast=7%)
        if m["owner"].lower() == "anomalyco" and not is_official and m["bloodShare"] < 0.15:
            continue

        # Category
        cat = m.get("forcedCategory") or COMMUNITY_INCLUDES.get(key) or classify_category(
            m["id"],
            m["description"],
            m.get("topics", []),
            m["owner"],
            hint=eb_cats.get(key),
        )

        # Curated / Featured tiering
        is_featured = (key in FEATURED_SLUGS)
        is_curated = (
            is_featured
            or is_official
            or bool(m.get("curated"))
            or (key in neiii_set)
            or (key in COMMUNITY_INCLUDES)
            or (m["stars"] >= 4 and bool(m["description"]))
            or (m["stars"] >= 2 and m["bloodShare"] >= 0.4 and bool(m["description"]))
            or ("awesome-blood" in key and m["stars"] >= 3)
        )

        tags = extract_tags(
            m["id"], m["description"], m.get("topics", []), is_official, m["bloodShare"], m["license"]
        )

        # Clean description (strip trailing markdown clutter if any)
        raw_desc = DESCRIPTION_OVERRIDES.get(key) or m["description"]
        desc = re.sub(r"\s+", " ", raw_desc).strip()
        if len(desc) > 220:
            desc = desc[:217].rstrip() + "..."

        item = {
            "id": m["id"],
            "name": m.get("displayName") or m["name"],
            "repo": m["repo"],
            "owner": m["owner"],
            "url": m["url"],
            "githubUrl": m["githubUrl"],
            "homepage": m.get("homepage") or "",
            "description": desc or "Open-source project built with the Blood programming language.",
            "category": cat,
            "tags": tags,
            "stars": m["stars"],
            "forks": m["forks"],
            "codeLines": m["codeLines"],
            "files": m["files"],
            "bloodShare": round(m["bloodShare"], 3),
            "language": "Blood" if m["bloodShare"] >= 0.5 or not m["otherLanguage"] else m["otherLanguage"],
            "license": m["license"] if m["license"] not in ("NOASSERTION", "Other", "") else "",
            "createdAt": m["createdAt"],
            "pushedAt": m["pushedAt"],
            "official": is_official,
            "featured": is_featured,
            "curated": is_curated,
            "installCmd": m.get("installCmd") or "",
            "cloneCmd": m.get("cloneCmd") or f"git clone https://github.com/{m['repo']}.git",
            "sources": sorted(set(m["sources"])),
        }
        final_items.append(item)

    # Sort default: official core first? Better: featured/stars desc
    final_items.sort(key=lambda x: (x["stars"], x["codeLines"], x["id"].lower()), reverse=True)

    # Stats & timeline from blood-watch
    cat_counts = Counter(x["category"] for x in final_items)
    curated_items = [x for x in final_items if x["curated"]]
    featured_items = [x for x in final_items if x["featured"]]
    official_items = [x for x in final_items if x["official"]]
    total_loc = sum(x["codeLines"] for x in final_items)
    total_stars = sum(x["stars"] for x in final_items)
    unique_owners = len({x["owner"].lower() for x in final_items})

    core_info = bw.get("core", {})
    releases = core_info.get("releases", [])
    latest_release = releases[-1]["tag"] if releases else "v0.0.22"
    core_stars = int(core_info.get("stars", 0))
    core_forks = int(core_info.get("forks", 0))
    star_history = list(bw.get("starHistory", []))
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    snapshot_date = bw.get("date") or dt.date.today().isoformat()

    # Override core stats & latest release with live GitHub API when online
    if not args.from_cache:
        live_core = gh_api("repos/anomalyco/blood")
        if isinstance(live_core, dict) and live_core.get("stargazers_count"):
            core_stars = max(core_stars, int(live_core["stargazers_count"]))
            core_forks = max(core_forks, int(live_core.get("forks_count") or 0))
            snapshot_date = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
            # Keep anomalyco/blood row itself synced with live stars
            for item in final_items:
                if item["id"].lower() == "anomalyco/blood":
                    item["stars"] = core_stars
                    item["forks"] = core_forks
                    break
            # Append live point to starHistory if newer
            if not star_history or star_history[-1].get("stars", 0) < core_stars:
                star_history.append({"at": now_iso, "stars": core_stars})
        live_rel = gh_api("repos/anomalyco/blood/releases/latest")
        if isinstance(live_rel, dict) and live_rel.get("tag_name"):
            latest_release = live_rel["tag_name"]

    # Re-sort after live core star refresh and recompute totals
    final_items.sort(key=lambda x: (x["stars"], x["codeLines"], x["id"].lower()), reverse=True)
    total_stars = sum(x["stars"] for x in final_items)

    # Deduplicated ecosystem LOC from blood-watch when available
    dedup_loc = int((bw.get("totals") or {}).get("codeLines") or total_loc)

    # Build clean metadata object
    meta = {
        "generatedAt": now_iso,
        "snapshotDate": snapshot_date,
        "totalRepos": len(final_items),
        "curatedRepos": len(curated_items),
        "featuredRepos": len(featured_items),
        "officialRepos": len(official_items),
        "totalOwners": unique_owners,
        "totalCodeLines": dedup_loc,
        "grossCodeLines": total_loc,
        "totalStars": total_stars,
        "coreStars": core_stars,
        "coreForks": core_forks,
        "latestRelease": latest_release,
        "categories": [
            {"name": c, "count": cat_counts[c]} for c in CATEGORY_ORDER if cat_counts[c] > 0
        ],
        "repoCreation": bw.get("repoCreation", []),
        "starHistory": star_history,
        "coreAreas": core_info.get("areas", []),
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SITE_DIR.mkdir(parents=True, exist_ok=True)

    full_payload = {"meta": meta, "repos": final_items}
    (DATA_DIR / "repos.json").write_text(json.dumps(full_payload, indent=2), encoding="utf-8")
    (DATA_DIR / "featured.json").write_text(json.dumps(featured_items, indent=2), encoding="utf-8")
    # Compact JSON for fast browser load
    (SITE_DIR / "data.json").write_text(json.dumps(full_payload, separators=(",", ":")), encoding="utf-8")

    # Generate README.md
    readme = generate_readme(meta, final_items)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    print(
        f"Built {len(final_items)} total repos ({len(curated_items)} curated, "
        f"{len(featured_items)} featured, {len(official_items)} official) | "
        f"{total_loc:,} LOC | {total_stars:,} stars | {unique_owners} owners"
    )
    for c in meta["categories"]:
        print(f"  {c['name']:26s} {c['count']:4d}")


def fmt_loc(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}k"
    return str(n)


REPO_SLUG = "TechDev009/awesome-blood"
SITE_URL = "https://techdev009.github.io/awesome-blood/"


def generate_readme(meta: dict[str, Any], items: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append('<div align="center">')
    lines.append("")
    lines.append('<img src="site/favicon.svg" alt="Awesome Blood" width="88" height="88">')
    lines.append("")
    lines.append("# Awesome Blood [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)")
    lines.append("")
    lines.append(
        "**A curated index and live interactive website of the coolest open-source repositories built with "
        "[Blood](https://github.com/anomalyco/blood)**<br>"
        "<sub>The blazing-fast, memory-safe systems language by [Anomaly](https://anoma.ly) (the team behind [OpenCode](https://github.com/anomalyco/opencode)).</sub>"
    )
    lines.append("")
    lines.append(
        f"[![Live Website](https://img.shields.io/badge/Live%20Website-Explore%20Directory-c81e32?style=for-the-badge&logo=githubpages&logoColor=white)]({SITE_URL}) "
        f"[![Submit a Repo](https://img.shields.io/badge/Submit%20a%20Repo-Get%20Listed-18181b?style=for-the-badge&logo=github&logoColor=white)](https://github.com/{REPO_SLUG}/issues/new?template=submit-project.yml)"
    )
    lines.append("")
    lines.append(
        f"![Repos](https://img.shields.io/badge/repos-{meta['totalRepos']:,}-bf1a2d?style=flat-square) "
        f"![Curated](https://img.shields.io/badge/curated-{meta['curatedRepos']:,}-18181b?style=flat-square) "
        f"![Blood LOC](https://img.shields.io/badge/Blood%20LOC-{fmt_loc(meta['totalCodeLines'])}-9f1239?style=flat-square) "
        f"![Builders](https://img.shields.io/badge/builders-{meta['totalOwners']:,}-3f3f46?style=flat-square) "
        f"![Core](https://img.shields.io/badge/core-{meta['latestRelease']}-27272a?style=flat-square) "
        f"![License](https://img.shields.io/badge/license-MIT-4b5563?style=flat-square)"
    )
    lines.append("")
    lines.append(
        f"[**Browse Website**]({SITE_URL}) · "
        "[Featured](#featured-spotlight) · "
        "[Categories](#contents) · "
        "[Add Your Repo](#how-to-get-your-repo-added) · "
        "[Official Docs](https://blood-lang.org) · "
        "[Core Repo](https://github.com/anomalyco/blood)"
    )
    lines.append("")
    lines.append("</div>")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Ecosystem Snapshot")
    lines.append("")
    lines.append(
        f"> Blood launched in **December 2026** as an early pre-alpha systems language — no garbage collector, "
        f"no lifetime parameters, typed effects (`needs` / `fails`), structured concurrency, and native + WebAssembly output. "
        f"It has already crossed **{meta['coreStars']:,} core stars**."
    )
    lines.append("")
    lines.append("| Verified Repos | Curated Picks | Official Anomaly | Deduplicated Blood LOC | Builders | Core Release |")
    lines.append("|:---:|:---:|:---:|:---:|:---:|:---:|")
    lines.append(
        f"| **{meta['totalRepos']:,}** | **{meta['curatedRepos']:,}** | **{meta['officialRepos']}** | "
        f"**{fmt_loc(meta['totalCodeLines'])}** | **{meta['totalOwners']:,}** | **`{meta['latestRelease']}`** |"
    )
    lines.append("")
    lines.append("## Interactive Website")
    lines.append("")
    lines.append(
        f"Explore every single repository in the fast, zero-dependency web app at **[{SITE_URL}]({SITE_URL})**:"
    )
    lines.append("")
    lines.append("- **Instant Search & Filtering** — fuzzy search (`/` shortcut), `Curated` / `Official` / `All` scope toggle, and 12 category filters with live counts.")
    lines.append("- **Live Ecosystem Charts** — daily repository creation velocity and `anomalyco/blood` star growth curve.")
    lines.append("- **Grid & Table Views** — Blood `%` composition bars, uniform category badges, sorting by Stars / LOC / Updated / Newest / A–Z.")
    lines.append("- **Quick Actions** — native detail modal with full metrics, source links, and one-click copyable `git clone` / `brew install` commands.")
    lines.append("- **Blood Crimson Light & Dark Themes** — respects system color scheme with a manual toggle, styled custom dropdown, and zero browser-default blue chrome.")
    lines.append("")
    lines.append("## Featured Spotlight")
    lines.append("")
    lines.append("| Project | Category | Stars | Blood LOC | Description |")
    lines.append("|---|---|---:|---:|---|")
    featured = sorted([x for x in items if x["featured"]], key=lambda x: x["stars"], reverse=True)
    for r in featured[:20]:
        desc = r["description"].replace("|", "\\|")
        star_s = f"{r['stars']:,}" if r["stars"] > 0 else "—"
        loc_s = fmt_loc(r["codeLines"]) if r["codeLines"] > 0 else "—"
        official_mark = " `official`" if r["official"] else ""
        lines.append(f"| **[{r['name']}]({r['url']})**{official_mark} | {r['category']} | {star_s} | {loc_s} | {desc} |")
    lines.append("")
    lines.append("## Contents")
    lines.append("")
    curated_by_cat: dict[str, list[dict[str, Any]]] = {}
    for c in CATEGORY_ORDER:
        sub = [x for x in items if x["category"] == c and x["curated"]]
        if sub:
            curated_by_cat[c] = sub
    toc_links = []
    for c, sub in curated_by_cat.items():
        anchor = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
        toc_links.append(f"[{c}](#{anchor}) ({len(sub)})")
    lines.append(" · ".join(toc_links))
    lines.append("")

    for c, sub in curated_by_cat.items():
        lines.append(f"## {c}")
        lines.append("")
        shown = sub[:30]
        for r in shown:
            star_badge = f" · ★ {r['stars']:,}" if r["stars"] > 0 else ""
            loc_badge = f" · `{fmt_loc(r['codeLines'])} LOC`" if r["codeLines"] > 0 else ""
            official_badge = " `official`" if r["official"] else ""
            lines.append(f"- **[{r['name']}]({r['url']})**{official_badge} — {r['description']}{star_badge}{loc_badge}")
        if len(sub) > len(shown):
            lines.append(
                f"- *…plus {len(sub) - len(shown)} more curated entries in "
                f"[`data/repos.json`](data/repos.json) and the [interactive website]({SITE_URL}).*"
            )
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## How to Get Your Repo Added")
    lines.append("")
    lines.append(
        "Built something cool in Blood? To get listed in the curated index on both this `README.md` and the "
        f"[interactive website]({SITE_URL}), please **open both an issue and a pull request** (and tag your repo `blood-lang` for auto-discovery):"
    )
    lines.append("")
    lines.append("### Step 1 — Open a Submission Issue")
    lines.append("")
    lines.append(
        f"Submit your project using the **[Submit a Blood Project](https://github.com/{REPO_SLUG}/issues/new?template=submit-project.yml)** "
        "form with your repo URL, one-sentence description, and category."
    )
    lines.append("")
    lines.append("### Step 2 — Open a Pull Request")
    lines.append("")
    lines.append("```sh")
    lines.append("git clone https://github.com/<your-username>/awesome-blood.git")
    lines.append("cd awesome-blood")
    lines.append('# Add "owner/repo": "Category" to COMMUNITY_INCLUDES in scripts/build_data.py')
    lines.append('# (Non-GitHub repos like GitLab go in EXTERNAL_EXTRAS)')
    lines.append("python3 -m py_compile scripts/build_data.py")
    lines.append("```")
    lines.append("")
    lines.append(
        "Open a PR linking your issue (e.g. `Closes #<issue-number>`). You don't need to hand-edit "
        "`README.md`, `data/*.json`, or `site/data.json` — our automated [GitHub Actions sync](.github/workflows/sync.yml) "
        "regenerates them every 6 hours and redeploys the site. See [CONTRIBUTING.md](CONTRIBUTING.md) for full details."
    )
    lines.append("")
    lines.append("### Bonus — Automatic Discovery")
    lines.append("")
    lines.append("1. Make your repository **public** on GitHub.")
    lines.append("2. Add the **`blood-lang`** topic under your repo's **About → Topics** settings.")
    lines.append("3. Write a concise one-sentence description and include a `README.md`.")
    lines.append("4. Our automated [GitHub Actions sync](.github/workflows/sync.yml) picks up new repos from `blood-watch`, community awesome lists, and GitHub Search every 6 hours and redeploys the site.")
    lines.append("")
    lines.append("#### What We Look For")
    lines.append("")
    lines.append("- Built with or directly supporting Anomaly's **[Blood language](https://github.com/anomalyco/blood)** (no unrelated medical/game repos named \"blood\").")
    lines.append("- Public GitHub repository with a clear **description** and runnable **README**.")
    lines.append("- Clean category fit across one of the 12 sections listed in [CONTRIBUTING.md](CONTRIBUTING.md).")
    lines.append("- **Tip:** Repositories with a `blood-lang` topic, strong Blood source share, and clear documentation automatically qualify faster for **Curated** and **Featured Spotlight** status.")
    lines.append("")
    lines.append("## Quick Start (Local Development)")
    lines.append("")
    lines.append("```sh")
    lines.append("# Preview the interactive website locally")
    lines.append("python3 -m http.server 8080 --directory site")
    lines.append("# → open http://localhost:8080")
    lines.append("")
    lines.append("# Refresh the dataset from live GitHub & blood-watch snapshots")
    lines.append("python3 scripts/build_data.py")
    lines.append("```")
    lines.append("")
    lines.append("## Credits & Sources")
    lines.append("")
    lines.append("Cross-referenced and kept fresh with gratitude from:")
    lines.append("- **[anomalyco/blood](https://github.com/anomalyco/blood)** — Official Blood language, self-hosting compiler & CLI tools")
    lines.append("- **[anomalyco/blood-watch](https://github.com/anomalyco/blood-watch)** — Official public repository tracker, LOC stats & star history")
    lines.append("- **[neiii/awesome-blood](https://github.com/neiii/awesome-blood)** — Community curated projects")
    lines.append("- **[ExtraBinoss/awesome-blood](https://github.com/ExtraBinoss/awesome-blood)** — Community categorized index")
    lines.append("- **[hashgraph-online/awesome-blood](https://github.com/hashgraph-online/awesome-blood)** — Canonical documentation links")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<div align="center">')
    lines.append("")
    lines.append(
        f"<sub>Independent community catalog · Not officially affiliated with Anomaly · "
        f"Snapshot: <code>{meta['snapshotDate']}</code> · Updated: <code>{meta['generatedAt']}</code> · "
        f"<a href=\"LICENSE\">MIT License</a></sub>"
    )
    lines.append("")
    lines.append("</div>")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
