"""Test cache and reporting logic on fabricated responses in a throwaway folder."""
import io
from argparse import Namespace
from contextlib import redirect_stdout
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
from pathlib import Path
from pilot import tasks, run


def main():
    keys = {prompt: gold for _, _, _, prompt, gold, _ in tasks()}

    def fixture(req, timeout):
        body = json.loads(req.data)
        result = keys[body['messages'][0]['content']]
        text = json.dumps(result) if body['model']=='fixture-ok' else 'invalid'
        return io.BytesIO(json.dumps({'choices':[{'message':{'content':text}}]}).encode())

    with TemporaryDirectory() as d, patch('urllib.request.build_opener') as stub:
        stub.return_value.open.side_effect = fixture
        args = Namespace(models=['fixture-ok','fixture-invalid'],
                         base='http://localhost:1234/v1',out=d)
        with redirect_stdout(io.StringIO()):
            run(args)
            run(args)
        assert stub.return_value.open.call_count==60
        for m in (0,1):
            report = json.loads((Path(d)/f'summary-{m}.json').read_text())
            assert len(report)==15
            assert all(x==dict(fresh=1-m,revision=1-m) for x in report.values())
    print('PASS: offline response parsing and cache replay. No inference.')


if __name__=='__main__':
    main()
