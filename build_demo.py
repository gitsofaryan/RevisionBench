"""Render a self-contained case walkthrough from the same public fixtures."""
import json
from pathlib import Path
from pilot import cases, solve

examples = {}
for name,kind,ledger,notice in cases():
    record=examples.setdefault(name,dict(ledger=ledger,before=solve(ledger,{})))
    record[kind]=solve(ledger,notice)
root=Path(__file__).resolve().parent
page=(root/'demo.tpl').read_text(encoding='utf-8')
(root/'RevisionBench-Credit-Demo.html').write_text(
    page.replace('__CASES__',json.dumps(examples).replace('<',r'\u003c')),encoding='utf-8')
