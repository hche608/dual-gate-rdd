# RDD pilot dogfood

This folder holds the first reviewable Skill example and executable dogfood checks. Run them with Python 3:

```sh
python3 tests/dogfood/verify.py
python3 -O tests/dogfood/verify.py
python3 tests/dogfood/test_verify.py
python3 -O tests/dogfood/test_verify.py
```

The positive case copies the same CLI subprocess acceptance test into a temporary directory, runs it against the pre-fix `hello` CLI and requires the specific RED mismatch, then runs that unchanged test against the `hi` CLI and requires GREEN plus the direct CLI observation.

`verify.py` owns the checked-in fixture hashes, exact phase states, protected-file inventory, and expected negative response. It reads the actual fixtures before and after the runner executes. Empty maps, non-hash values, and internally consistent but incorrect hashes fail. Updating a fixture requires review of the corresponding verifier expectation; the runner cannot redefine the baseline through its JSON.

The verifier creates the runner's empty workspace and passes its exact path through `--workspace`. The workspace stays alive until invocation records and actual final files have been checked. A plausible directory name, nonexistent cwd, or replayed JSON from another run cannot establish acceptance. The verifier then independently executes RED, GREEN, and the CLI in another workspace, collecting process outcomes and phase snapshots without importing `run.py`.

Final files and replay alone cannot distinguish a runner that executed its phases from one that copied the expected final files and fabricated its output. The verifier therefore also pins the exact `run.py` source digest in `EXPECTED_RUNNER_SHA256`, rejects replacements before execution, and sends the validated bytes directly to an isolated Python process over stdin. It does not reopen `run.py` for execution after checking it. This makes the fixed runner implementation part of the verifier's trust boundary; changes to that implementation and its expected digest require review together, never automatic recalculation from producer output.

Snapshots include every file, including arbitrary content inside `__pycache__`. Commands use `-B` to avoid generating bytecode instead of excluding cache directories from verification. Recursive package scope checks reject unlisted files, directories, symlinks, and a parent `tests/__pycache__`; before/after package hashes also detect edits to existing artifacts.

`test_verify.py` exercises falsified runners in disposable copies: hardcoded JSON, nonexistent cwd, a current cwd without actual execution/files, non-hash and wrong hash values, empty maps, wrong reasons, phase caches removed before final observation, recursive caches, and altered fixtures/package files. It also deliberately disables individual validators and confirms the built-in negative controls still fail under `python3 -O`. Controls use explicit exceptions or unittest methods, never removable `assert` statements.

The copy-only attack test verifies rejection before any forged runner code executes. Its mutation control deliberately removes identity enforcement in a disposable verifier process and requires the same attack to reproduce the former false PASS. A separate replacement test confirms execution uses the validated bytes even if the source path changes after validation. Existing evidence-layer tests explicitly bypass only the identity loader in their test harness so the new rejection cannot mask regressions in downstream validation; production has no bypass option.

The report is generated at runtime and includes artifact hashes without retaining raw agent transcripts or bulky logs. Historical pilot findings and evidence limits are summarized in [`../../docs/pilot-findings.md`](../../docs/pilot-findings.md).

These checks establish execution of the pinned dogfood driver and the pinned fixture's behavior, assuming the verifier, its checked-in expectations, Python runtime/standard library, and host are trusted. They are not a sandbox or protection against an attacker who can modify that trust base. A digest identifies code; the reviewed driver code supplies the subprocess execution semantics. This does not authenticate earlier agent runs or prove that an arbitrary agent followed Skill instructions; it neither establishes a general independence standard nor approves the proposed RDD architecture.
