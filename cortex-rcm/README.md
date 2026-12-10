# Cortex RCM

**Resource & Context Manager** — a lightweight, provider-neutral toolkit for preparing reproducible AI context bundles and planning declared memory budgets.

Release 1.0.0 | Python 3.11+ | MIT | Zero third-party runtime dependencies

## Why RCM?

Teams using multiple AI coding agents need a consistent, reviewable set of project documents. RCM selects explicitly approved text files in priority order, assembles a byte-bounded context file, and records SHA-256 digests. It also provides a simple advisory memory allocation planner for declared workloads. It works locally without an API key or network connection.

## Quick start

From the repository root, with Python 3.11 or later:

```shell
python -m unittest discover -s tests -v
python -m cortex_rcm build --root examples/context --files examples/files.json --out demo-output
python -m cortex_rcm verify --root examples/context --out demo-output
python -m cortex_rcm plan --jobs examples/jobs.json --total-mib 16384 --reserve-mib 4096
```

On Windows, use `py -3` in place of `python` if necessary. `demo-output` must not already exist. Choose a new output directory for subsequent builds. No installation is required to run from the repository root. Optional packaging: `python -m pip install .`.

### Outputs

- `context.txt`: selected UTF-8 text with source labels; review it before giving it to any AI.
- `manifest.json`: included/omitted paths, bytes, SHA-256 hashes and bundle digest.
- `plan`: JSON containing priority-ordered advisory admission decisions. In the sample, review and build fit within 12,288 MiB; research is deferred.

The JSON allowlist is an ordered array of relative POSIX paths. Earlier files have priority; files that do not fit are omitted, and later smaller files may still fit. Byte budgets are not token counts. An oversized source or suspicious content fails the build rather than silently including it.

## Security and scope

RCM uses explicit selection, file-type/path checks, bounded reads, link checks and heuristic credential screening. These are defense-in-depth measures, not a guarantee of confidentiality. Use a trusted, stable local source tree; concurrent malicious file changes, hard links, hidden credentials, personal information and prompt injection are not comprehensively addressed. Manually review every bundle and manifest before sharing. No network calls, agent execution, live telemetry, model routing, OS resource enforcement or provider synchronization are implemented. Hash verification is not a digital signature or proof of author identity.

See [architecture](docs/ARCHITECTURE.md), [publishing guide](docs/GITHUB_WINDOWS.md), [security policy](SECURITY.md) and [contributing](CONTRIBUTING.md).

## Roadmap

- 1.1: configurable policy profiles and richer context reporting.
- 1.2: optional provider-specific token estimators and portable resource telemetry.
- 2.0: reviewed agent handover format and optional provider adapters with explicit permissions.

Roadmap items are proposals, not implemented features. Issues and reproducible contributions are welcome.
