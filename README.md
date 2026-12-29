# RevisionBench Credit

Does prior work help an agent revise a credit decision after a correction?

Imagine a loan analyst correcting revenue in a spreadsheet. The formulas now
show a breach, but yesterday’s memo still says the borrower passes. This pilot
tests whether a grader catches the contradiction and whether the spreadsheet
will still work after the next correction.

**Status:** Grader and fixture tests complete. No model results yet.

Five fictional borrowers share a deliberately simplified
contract. Nothing here should be used for lending decisions.

## Reviewer walkthrough

[Download the interactive reviewer page](https://github.com/gitsofaryan/RevisionBench/raw/refs/heads/main/index.html) and open it in a browser. The file works offline without installation.

Start with Aster’s larger revenue cut. Coverage drops from 4.17× to 2.50×. Reconcile the memo, then try the smaller correction to see why the original verdict can still be right. Move the cost slider to expose a pasted value. The study design section shows the exact prompt pair and answer for the selected case.

The page embeds a snapshot of the public fixtures and reported audit results. The slider illustrates one formula and does not rerun the spreadsheet audit.

## Try the example

Download [the offline demo](RevisionBench-Credit-Demo.html) and open the file
in a browser. Select Aster and compare its two revenue cuts. The larger one
changes the interest rate. Click **Reconcile the verdict** to fix the planted
memo error. The demo uses only local data.

| Audit | Result |
| --- | --- |
| Direction-only rule on numerical verdicts | 10/10 before matching, 5/10 after |
| Single-field errors detected | 210/210 |
| Planted formula replacements caught by checking current values | 0/105 |
| Same replacements caught after changing costs | 105/105 |

These results describe planted errors in a single contract family.
See [the audit output](audit-results.json) and [implementation](audit.py).
All examples are public development fixtures. Use separate unseen cases
for any blind evaluation.

## Reproduce the audit

Python 3.10+ is sufficient for the core tests and runner. From this folder:

    python -m unittest -v
    python export.py

The spreadsheet audit also needs openpyxl and LibreOffice Calc (soffice on PATH).
On Windows, add the LibreOffice program folder to PATH first.
Use an isolated environment with LibreOffice installed.

    python -m pip install -r requirements.txt
    python audit.py

Compare the printed JSON with audit-results.json. The audit uses temporary generated
XLSX fixtures. It does not execute formulas from model responses or outside files.
Reference run: Python 3.12, openpyxl 3.1.5, LibreOfficeDev 26.8.0.0.alpha0.

## What changed

1. Guess PASS on rising revenue and BREACH on falling revenue. Exclude five
   name-only controls. This gets 10/10 verdicts on the original cases. It says
   nothing about the other 13 fields. Run shortcut(True) to reproduce.
2. In the revised cases, each borrower's two economic corrections have the
   same sign but different outcomes. The same shortcut gets 5/10. Magnitude,
   wording, formatting and template identity remain possible cues.
3. A one-field mutation test corrupts each of 14 fields once per update.
   All 210 were detected. The separate five stale-verdict tests are targeted
   checks and should not be added to that count.
4. For each updated state we constructed seven broken spreadsheets, replacing
   one derived formula with its current numeric value. Rechecking the same
   numbers missed all 105. Changing costs by -5 and +5 million separately
   and comparing recalculated results to Python caught each faulty case
   on at least one change. All 45 intact rows (15 x 3 costs) matched.
   The test checks seven derived fields and the verdict, not visual layout,
   citation quality or arbitrary workbook programs. It cannot detect every
   possible hardcode. The Python rules and spreadsheet share assumptions.

## Optional two-model pilot

Use two distinct model versions with a local OpenAI-compatible chat server.
In LM Studio, load the models, enable the local server, then substitute the
exact model identifiers for MODEL_A and MODEL_B below.

    python pilot.py --models MODEL_A MODEL_B --base http://localhost:1234/v1

Up to 60 completions. This sends only synthetic packets. Check costs before
using any paid endpoint. For a trusted HTTPS endpoint, specify its base URL
and set PILOT_KEY in your environment. Keep credentials out of the folder.
The server must support temperature=0 and max_tokens=1500. Do not use an
endpoint that silently aliases both model IDs. Record the actual snapshots,
quantization, context length and server settings with the results.

Each request has its own chat context. Within a pair the prompt is identical
except for the previous object. The model returns JSON representations of a
workbook and memo. It does not edit an XLSX file. The actual Calc test is
a separate verifier experiment. Model inputs must never include the repository,
answers.json, source code, branch labels, or evaluation logs.

Each response needs all 14 fields. Numeric tolerance is 0.00001 absolute.
A malformed response fails. A network failure stops the run. Resume with
the same command; use a different --out folder for a new trial. Keep the
same model versions and endpoint if resuming. Cached responses are reused.
The runner prints both pass counts, fresh-only, revision-only, both and
neither. Separate the five controls from the ten financial changes using
summary-0.json and summary-1.json. A positive fresh minus revision gap
favors starting fresh. Do not treat 15 items as independent borrowers or
interpret a tie as evidence of equivalence. Check every discordant case.

No model was run for the supplied results. The larger design adds native
files, expert review, multiple agreement structures, and two mapping arms.
This is a standalone demonstration. Keep pre-existing code separate from
any future fellowship work and discuss any reuse before incorporating it.

## Walkthrough

Open RevisionBench-Credit-Demo.html in a browser. Choose Aster and switch
between its smaller and larger cuts. The memo is intentionally initialized
with the prior verdict. Use Reconcile the verdict to repair it. The fixed
cases are generated offline with python build_demo.py. Run node test_demo.js
to exercise all 15 branches with a lightweight simulated DOM.
python verify_offline.py tests response parsing and cache replay using
fabricated responses in a temporary directory. It never calls a real model.
