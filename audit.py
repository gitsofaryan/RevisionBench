"""Adversarial checks against a synthetic pilot. No model calls or model submissions."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
import subprocess
from tempfile import TemporaryDirectory

from pilot import cases, grade, solve

DERIVED = ('ebitda', 'addback', 'adjusted', 'leverage', 'rate', 'interest', 'coverage')


def shortcut(original):
    scores = Counter()
    for _, kind, ledger, notice in cases(original=original):
        if kind == 'control':
            continue
        guess = 'PASS' if notice['revenue'] > ledger['revenue'] else 'BREACH'
        scores['total'] += 1
        scores['correct'] += int(guess == solve(ledger, notice)['memo']['verdict'])
    return dict(scores)


def cells():
    """Write ephemeral XLSX unit-test fixtures, one formula circuit per row.
    Only trusted formulas below are executed. Never load outside workbooks here.
    """
    from openpyxl import Workbook, load_workbook
    wb = Workbook()
    ws = wb.active
    ws.append(['revenue','debt','cash','costs','request',*DERIVED,'verdict'])
    refs = []
    for name, kind, ledger, notice in cases():
        initial = solve(ledger, notice)['workbook']
        for key in (None, *DERIVED):
            for change in (0, -5, 5):
                record = dict(ledger, costs=ledger['costs'] + change)
                gold = solve(record, notice)
                refs.append((name, kind, key, change, gold))
                r = len(refs) + 1
                expr = [f'=A{r}-D{r}',f'=MIN(E{r},F{r}*20%)',f'=F{r}+G{r}',
                        f'=(B{r}-C{r})/H{r}',f'=IF(I{r}>4,9%,6%)',
                        f'=B{r}*J{r}',f'=H{r}/K{r}']
                if key:
                    expr[DERIVED.index(key)] = initial[key]
                ws.append([notice.get('revenue',ledger['revenue']),ledger['debt'],
                           ledger['cash'],record['costs'],record['requested'],
                           *expr, f'=IF(L{r}<3,"BREACH","PASS")'])
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        source = folder/'cases.xlsx'
        dest = folder/'recalculated'
        dest.mkdir()
        wb.save(source)
        subprocess.run(['soffice', '-env:UserInstallation='+(folder/'profile').as_uri(),
                        '--headless','--convert-to','xlsx:Calc MS Excel 2007 XML','--outdir',str(dest),str(source)],
                       check=True, stdout=subprocess.DEVNULL, timeout=420)
        out = load_workbook(dest/source.name, data_only=True)
        rows = list(out.active.iter_rows(min_row=2,values_only=True))
        out.close()
    if len(rows) != len(refs):
        raise ValueError('Fixture count mismatch')
    clean = 0
    missed = set()
    detected = set()
    by_field = Counter()
    for row,(name,kind,key,change,gold) in zip(rows,refs):
        if any(type(v) not in (float,int) for v in row[5:12]) or row[12] not in ('PASS','BREACH'):
            raise ValueError('No usable cached results in the recalculated workbook')
        correct = all(abs(row[i]-gold['workbook'][f]) <= 1e-7
                      for i,f in enumerate(DERIVED,5)) and row[12]==gold['memo']['verdict']
        uid = (name,kind,key)
        if key is None:
            if not correct:
                raise AssertionError((uid,change,row,gold))
            clean += 1
        elif not change:
            if correct:
                missed.add(uid)
        elif not correct:
            detected.add(uid)
    by_field.update(u[2] for u in detected)
    return dict(clean_rows=clean, pasted_total=len(refs)//3-15,
                initial_value_check_misses=len(missed),
                perturbation_detections=len(detected), detections_by_field=dict(by_field))


def audit():
    n = mutations = stale = 0
    for name,kind,l,notice in cases():
        gold, old = solve(l,notice), solve(l,{})
        if grade(gold,gold,old):
            raise AssertionError(name)
        n += 1
        for section,fields in gold.items():
            for key,v in fields.items():
                bad = deepcopy(gold)
                bad[section][key] = v+0.01 if isinstance(v,float) else 'wrong'
                if len(grade(bad,gold,old)) != 1:
                    raise AssertionError(key)
                mutations += 1
        if kind=='flip':
            bad = deepcopy(gold)
            bad['memo']['verdict'] = old['memo']['verdict']
            if grade(bad,gold,old) != ['memo.verdict:update']:
                raise AssertionError('Missed stale decision')
            stale += 1
    return {'original_direction_only':shortcut(True),'revised_direction_only':shortcut(False),
            'references_accepted':n,'single_field_mutations_caught':mutations,
            'stale_verdict_only_caught':stale,'calc':cells()}


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2, sort_keys=True))
