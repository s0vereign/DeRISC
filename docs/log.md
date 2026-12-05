# Log

## 2026-11-21
- Created repository skeleton (section 7 of HANDOFF.md) and uv environment.
- Open: section 11 questions, Dockerfile, toolchain.py, normalise.py.

## 2026-12-05
- Resumed after a two-week break. Section 11 answers:
  - Licence: MIT (already in `LICENSE` and `pyproject.toml`).
  - Local machine: macOS on Apple silicon (arm64), Docker 29.8 installed.
  - Employment agreement: not yet confirmed. The repository stays private until it is.
  - Name: chose to rename the repository from RISCformer to DeRISC, but "De-RISC" is already an EU Horizon 2020 RISC-V project (grant 869945). Name still to be decided before renaming.
  - GPU provider: cheapest fit is a 24 GB RTX 4090 on Vast.ai (verified hosts), roughly $0.30–0.55/h in Dec 2026.
- Schedule re-planned (all milestones moved by about four weeks, updated in HANDOFF.md section 6): stage 0 on 3 Jan, M1 on 28 Feb, M2 on 21 Mar, M3 on 25 Apr, M4 on 9 May 2027.
- Open: project name, commit the skeleton, Dockerfile, `docs/toolchain.md`, `toolchain.py`, `normalise.py`, dataset choice (ExeBench vs AnghaBench), L3 self-check on 1,000 functions.
- Next step: write `docker/Dockerfile` with a digest-pinned Debian base, pinned `gcc-riscv64-linux-gnu`, binutils, `libc6-dev-riscv64-cross` and `qemu-user`, and a non-root user; check that a static test program returns 42 under `qemu-riscv64`.
