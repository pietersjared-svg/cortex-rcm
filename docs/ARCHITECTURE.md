# Architecture

The CLI parses JSON configuration and invokes pure planning or local context operations in `core.py`. The caller supplies file order and byte budgets. Context selection does not recursively crawl folders. A build produces UTF-8 bytes and a deterministic manifest. Verification reconstructs outputs against the current input files. No timestamp is included in the manifest so identical inputs produce identical bytes.

Resource planning uses caller-supplied capacity, reserve and per-job estimates in MiB. Higher priorities are considered first; equal priorities retain input order. The planner does not reserve real RAM, launch jobs, detect hardware, or optimize globally. It only recommends admission/defer.

Trust boundary: input documents are data, not executable instructions. Use an isolated, trusted checkout and review outputs. Never include a complete private knowledge vault or secrets. The repository ships only fictional examples.
