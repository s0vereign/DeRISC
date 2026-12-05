# DeRISC: handoff for Claude Code

You are starting a new project with its owner, Maximilian. This file is the full brief. Read it before doing anything, then begin with "First session" at the bottom. Nothing exists yet: no repository, no code, no data.

## 1. What we are building

DeRISC is a neural decompiler for RISC-V that proves its own answers. A model translates the assembly of one compiled function into C. We then recompile that C with the same compiler and flags and compare the result with the original. If it matches, the output is *verified*.

The headline metric is the **verified round-trip rate**: the share of test functions for which the model produces C that recompiles to the original.

The project is a public portfolio piece. Its purpose is to show research judgment and ML engineering skill to hiring managers, so a small, finished, reproducible result is worth more than an ambitious unfinished one. It does not need to be novel, and we never claim it is first at anything (see section 9).

## 2. About the owner

- Computational physicist. Expert in C++17, CUDA, JAX, Monte Carlo methods and HPC. Comfortable with PyTorch and Python.
- New to fine-tuning language models and to the Hugging Face stack. Explain choices in that area briefly; do not explain C++, numerics or statistics.
- Works on this in the evenings, about 6 hours a week until 31 January 2027 and about 13 hours a week after that.
- This is a personal project on personal time and personal hardware. Never use, request or reference data, code or compute from his employer.

## 3. Fixed scope for version 1

Do not widen any of these without asking.

| Decision | Choice |
| --- | --- |
| Target | RV64GC, Linux ABI |
| Compiler | `riscv64-linux-gnu-gcc`, one pinned version, inside a Docker image |
| Optimisation | `-O0` only |
| Unit | One C function at a time |
| Model input | Disassembly of the compiled function (`objdump -d` of the object file), normalised |
| Model output | C source for that function |
| Base model | An open code model of roughly 1B to 1.5B parameters, fine-tuned with LoRA adapters |

Out of scope until milestone M1 is public: optimised code, other instruction sets, C++, whole-binary decompilation, custom model architectures, training from scratch.

## 4. Verification levels

Every generated function gets the highest level it reaches.

- **L0, fails:** the C does not compile.
- **L1, compiles:** it compiles with the pinned toolchain in the function's original context (headers and type definitions).
- **L2, behaves:** it passes the function's input/output tests when run under `qemu-riscv64`.
- **L3, exact:** its normalised disassembly is identical to the original's.

L3 is the "verified" badge. Always report L2 next to it, because different C can produce the same behaviour with different instructions.

**Normalisation** must be one function, used for training inputs and for comparison, and it needs thorough unit tests: strip addresses and raw instruction bytes, rename local labels canonically in order of appearance, keep external symbol names, and collapse whitespace. Write down each rule in `docs/normalisation.md`.

## 5. Data

- Check existing datasets of compilable C functions before building one. ExeBench (functions with dependencies and input/output examples) and AnghaBench are the two to evaluate first. Confirm their current location, format and licence yourself; do not rely on memory.
- Functions need their type definitions and headers to compile. Prefer a dataset that ships them.
- Target size: 100k to 300k function pairs for training, 2k to 5k for test.
- Split train, validation and test **by source project**, never by function, and deduplicate on a hash of the normalised C. Leakage between splits would invalidate the headline number.
- Drop functions whose input exceeds the model's context after tokenising, and record how many were dropped.
- Keep only permissively licensed sources and record the licence per source in the data card.
- No data in git. Use a `data/` directory that is ignored, plus a script that rebuilds everything from scratch.

## 6. Milestones and acceptance criteria

| Stage | Due | Done when |
| --- | --- | --- |
| 0. Setup | 3 Jan 2027 | The whole pipeline runs end to end on 1,000 functions with one command: compile, disassemble, normalise, pair, recompile the reference C, and confirm it reaches L3 |
| 1. Baseline (M1) | 28 Feb 2027 | Dataset and data card built; evaluation harness tested; zero-shot score for an off-the-shelf model; LoRA fine-tune; results table with confidence intervals; demo page; README written as a short paper; model published |
| 2. Search (M2) | 21 Mar 2027 | Sample k candidates per function and keep the first that verifies; plot of verified rate against k with cost per verified function; failure analysis |
| 3. Self-training (M3) | 25 Apr 2027 | Verified outputs on held-out assembly are fed back as training data for two or three rounds, compared with a control |
| 4. Write-up (M4) | 9 May 2027 | Blog post, short paper, leak-detection example on recovered C |

Stage 0 has one sanity check that must pass before anything else is built: the reference C for every function must reach L3 against its own disassembly. If it does not, the normalisation or the build is not deterministic, and that has to be fixed first.

If the fine-tuned baseline verifies fewer than about 10% of test functions, stop and discuss narrowing the benchmark to short functions before starting stage 2.

## 7. Repository layout

```
derisc/
  README.md
  HANDOFF.md
  pyproject.toml
  docker/            Dockerfile with the pinned toolchain and qemu
  configs/           YAML, one per experiment
  src/derisc/
    toolchain.py     compile, disassemble, run under qemu
    normalise.py     the single normalisation function
    data/            dataset building and splitting
    eval/            verification levels, metrics, bootstrap intervals
    train/           LoRA fine-tuning
    search/          stage 2
  scripts/           thin command-line entry points
  tests/
  docs/
  data/              ignored by git
  runs/              ignored by git
```

## 8. Engineering rules

- **Sandbox all generated code.** Model output is untrusted C. Compile and run it only inside the container, with no network, as a non-root user, with time and memory limits on every compile and every execution. Never run it on the host.
- **Reproducibility.** Pin the Docker image, the compiler version and the Python dependencies. Fix random seeds. Every number in the README must be reproducible from a config file and a commit hash.
- **Tests first for the core.** `normalise.py`, `toolchain.py` and the evaluation code need unit tests before any training code is written. A bug there silently corrupts every result.
- **Statistics.** Report bootstrap 95% confidence intervals on every rate, and break results down by function length. The owner will check these.
- **Tooling.** Python 3.11 or later, `uv` for dependencies, `pytest`, `ruff`. Keep scripts thin and logic in the package.
- **Current documentation.** Library interfaces for fine-tuning change quickly. Look up the current documentation for the training and adapter libraries before writing against them.
- **Commits.** Small, with clear messages. The repository is public from the first week, so no secrets, tokens or local paths.

## 9. Spending and scope guardrails

- **Total GPU budget: 1,500 US dollars, hard cap.** Ask before any action that costs money. Before each paid run, state the expected GPU type, hours and cost.
- Debug every training and evaluation script on a tiny subset on CPU or the cheapest available GPU before a full run.
- Use checkpointing so interrupted runs can resume.
- Do not add stages, datasets, model sizes or instruction sets beyond this brief. If something looks worth adding, write it in `docs/ideas.md` and carry on.
- Do not describe the work as the first of its kind in the README or anywhere else.

## 10. Related work to compare against

These are baselines and references, to be cited in the README. Verify details from the papers themselves.

- LLM4Decompile (2024): open decompilation models from 1.3B to 33B parameters; introduced re-compilability and re-executability as metrics. Trained on x86, so its zero-shot RISC-V score is an informative baseline.
- SLaDe (2024): a 200M-parameter sequence-to-sequence decompiler with a custom tokenizer, covering x86 and ARM.
- Nova (2025): hierarchical attention for assembly.
- Decaf (2026): compiler feedback and search, close to stage 2.
- AutoDecompiler (2026): reinforcement learning with feedback-driven refinement, close to stage 3.
- "Recompilation Is Not Enough: Test-Guided Decompiled-C Repair" (2026): read before finalising the verification levels.

## 11. Open questions for the owner

Ask these at the start of the first session.

1. Licence for the repository: MIT or Apache-2.0?
2. GitHub account and repository name. Check that "DeRISC" is not already used by another project or paper.
3. Local machine: operating system, and whether Docker is installed.
4. Preferred GPU rental provider, if any.
5. Has he confirmed that his employment agreement allows publishing this as a personal project? Do not make the repository public until he says yes.

## 12. First session

Goal: finish as much of stage 0 as time allows.

1. Ask the open questions in section 11.
2. Create the repository skeleton from section 7, with `pyproject.toml`, `ruff` and `pytest` configured.
3. Write the Dockerfile with the pinned RISC-V GCC cross-toolchain, binutils and `qemu-user`. Build it and record the exact versions in `docs/toolchain.md`.
4. Implement `toolchain.py`: compile a C function to an object file, disassemble it, and run a test under qemu, each with time and memory limits.
5. Implement `normalise.py` with unit tests, and write `docs/normalisation.md`.
6. Evaluate ExeBench and AnghaBench against section 5 and recommend one, with the licence and the reasons.
7. Run the stage 0 sanity check on 1,000 functions and report the share of reference functions that reach L3 against themselves. It should be 100%; investigate every failure.
8. End the session by updating a `docs/log.md` entry: what was done, what is open, and the next step.
