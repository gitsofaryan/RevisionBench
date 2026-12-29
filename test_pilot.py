from pilot import *
from copy import deepcopy
import unittest

class Checks(unittest.TestCase):
    def test_branches(self):
        self.assertEqual(len(tasks()),30)
        for name,k,l,n in cases():
            g,p=solve(l,n),solve(l,{})
            self.assertEqual(g==p,k=='control')
            self.assertEqual(g['memo']['verdict']!=p['memo']['verdict'],k=='flip')
            if k=='flip':
                for field in ('ebitda','addback','rate','interest','coverage'):
                    self.assertNotEqual(g['workbook'][field],p['workbook'][field])
    def test_mutations(self):
        for _,_,l,n in cases():
            g,p=solve(l,n),solve(l,{})
            self.assertEqual(grade(g,g,p),[])
            for s in g:
                for key,val in g[s].items():
                    a=deepcopy(g)
                    a[s][key]=val+0.01 if type(val)==float else 'wrong'
                    self.assertEqual(len(grade(a,g,p)),1)
    def test_manual(self):
        _,_,l,n=next(cases())
        g=solve(l,n)
        self.assertAlmostEqual(g['workbook']['interest'],4.32)
        self.assertEqual(g['memo']['coverage'],2.5)
        self.assertEqual(g['memo']['verdict'],'BREACH')
        self.assertTrue(grade(solve(l,{}),g,solve(l,{})))
    def test_boundaries(self):
        l=dict(id='L',revenue=110,costs=100,requested=3,debt=50,cash=2)
        self.assertEqual(solve(l,{})['workbook']['rate'],.06)
        l.update(revenue=127,debt=100,requested=0,cash=0)
        self.assertEqual(solve(l,{})['memo']['verdict'],'PASS')
    def test_bad(self):
        g=tasks()[0][4]
        for x in (None,{},[],True):
            self.assertTrue(grade(x,g,g))
        for x in (True,float('nan'),float('inf'),'48'):
            a=deepcopy(g)
            a['workbook']['debt']=x
            self.assertTrue(grade(a,g,g))

class LeakageAndScoring(unittest.TestCase):
    def test_direction_alone(self):
        from audit import shortcut
        self.assertEqual(shortcut(True), {'correct':10, 'total':10})
        self.assertEqual(shortcut(False), {'correct':5, 'total':10})

    def test_same_direction_opposite_decisions(self):
        pairs = {}
        for name, kind, ledger, note in cases():
            if kind != 'control':
                value = (note['revenue'] > ledger['revenue'], solve(ledger,note)['memo']['verdict'])
                pairs.setdefault(name, []).append(value)
        self.assertEqual(len(pairs),5)
        for (direction_a,verdict_a),(direction_b,verdict_b) in pairs.values():
            self.assertEqual(direction_a,direction_b)
            self.assertNotEqual(verdict_a,verdict_b)

    def test_ambiguous_response(self):
        with self.assertRaises(ValueError):
            parse_response('{"memo": {}, "memo": {}}')

    def test_prior_contrast(self):
        pairs={}
        for name,kind,mode,text,gold,prior in tasks():
            packet = json.loads(text[len(RULES):])
            if mode=='revision':
                self.assertEqual(packet.pop('previous'),prior)
            self.assertEqual(set(packet),{'ledger','notice'})
            pairs.setdefault((name,kind),[]).append((packet,gold))
        self.assertEqual(len(pairs),15)
        for a,b in pairs.values():
            self.assertEqual(a,b)

    def test_request_binds(self):
        ledger=dict(id='L',revenue=110,costs=100,requested=1,debt=41,cash=0)
        self.assertEqual(solve(ledger,{})['workbook']['addback'],1)
