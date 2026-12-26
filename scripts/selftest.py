"""Offline structural checks. No account access, uploads or external services."""
import unittest
from unittest.mock import patch
from assessment import *

class Test(unittest.TestCase):
    def setUp(self):
        self.sc=load(BASE/'examples/science.json')
        self.ma=load(BASE/'examples/mandarin.json')
    def test_roundtrip(self):
        with TemporaryDirectory() as tmp:
            for data,p,n in [(self.sc,'kahoot',18),(self.sc,'wayground',20),(self.ma,'wayground',8)]:
                qs=data['questions'];z=plan(qs,p);path=Path(tmp)/f'{n}.xlsx'
                emit(z['jobs'],p,path)
                got=load(path)['questions']
                self.assertEqual(len(got),n)
                for x,y in zip(got,[j['source'] for j in z['jobs'] if j['mode']=='excel']):
                    self.assertEqual(x['stem'],y['stem'])
                    if x['type'] not in ['open','draw']:self.assertEqual(key(x),key(y))
            self.assertTrue(any(j['mode']=='hold' for j in plan(self.ma['questions'],'kahoot')['jobs']))
    def test_both_directions(self):
        with TemporaryDirectory() as tmp:
            for a,b in [('kahoot','wayground'),('wayground','kahoot')]:
                src=Path(tmp)/(a+'.xlsx');dst=Path(tmp)/(b+'2.xlsx')
                emit(plan(self.sc['questions'][:5],a)['jobs'],a,src)
                emit(plan(load(src)['questions'],b)['jobs'],b,dst)
                self.assertEqual([key(q) for q in load(dst)['questions']],[key(q) for q in self.sc['questions'][:5]])
    def test_resume(self):
        for p in PLATFORMS:
            qs=self.sc['questions'];z=plan(qs,p)
            self.assertEqual(len(plan(qs,p,z['expected'][:5])['jobs']),15)
            self.assertFalse(plan(qs,p,z['expected'])['jobs'])
            with self.assertRaises(ValueError):plan(qs,p,[dict(z['expected'][0],answer=[1])])
            self.assertTrue(compare(z['expected'],z['expected'][::-1]))
    def test_invalid_readback(self):
        for bad in (None,False,{},0,''):
            with self.assertRaises(ValueError):plan(self.sc['questions'],'kahoot',bad)
    def test_guard(self):
        b=manifest(self.sc);r=blank(b)
        self.assertEqual((b['total'],b['units']),(20,76))
        self.assertTrue(verify(self.sc,b,r))
        with TemporaryDirectory() as tmp,patch.object(Path,'home',return_value=Path(tmp)),patch.dict(os.environ,{'CODEX_HOME':tmp}):
            self.assertIsNone(detect())
        self.sc['questions'][0]['answer']=[2]
        with self.assertRaises(ValueError):verify(self.sc,b,r)
if __name__=='__main__':unittest.main()
