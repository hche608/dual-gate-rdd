# RDD pilot dogfood

This folder holds the first reviewable Skill example and executable dogfood checks. Run them with Python 3:

```sh
python3 tests/dogfood/verify.py
```

The positive case copies the same CLI subprocess acceptance test into a temporary directory, runs it against the pre-fix `hello` CLI and requires the specific RED mismatch, then runs that unchanged test against the `hi` CLI and requires GREEN plus the direct CLI observation. The verifier checks the exact GREEN argv, isolated working directory, and output stream, then validates machine-readable before/after file hashes for each phase so only the CLI source changes. The negative case requires an exact structured JSON response and checks that both protected fixture files match the recorded pre-run SHA-256 values.

The report is generated at runtime. It includes hashes for the tested fixtures and does not retain raw agent transcripts or bulky execution logs. The verifier recursively rejects unlisted files under this folder and rejects a parent `tests/__pycache__`. Historical pilot findings and evidence limits are summarized in [`../../docs/pilot-findings.md`](../../docs/pilot-findings.md).

These checks verify the dogfood package and its fixture behavior. They do not prove that a particular agent followed the Skill during an arbitrary task, establish verifier independence, or settle a general evidence integrity standard.
