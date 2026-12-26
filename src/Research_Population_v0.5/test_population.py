import csv,unittest,tempfile,json
from collections import Counter
from pathlib import Path
import population as t
from examples import build
from catalog import build as html

def read(f):
    with f.open(encoding='utf-8') as src:return list(csv.DictReader(src))

class Population(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=t.load()
    def setUp(self):
        fx=tempfile.TemporaryDirectory()
        self.base=Path(fx.name)
        self.addCleanup(fx.cleanup)
    def test_totals(self):
        r=self.p
        self.assertEqual(len(r),10000)
        self.assertEqual(len(set(x['student_id'] for x in r)),10000)
        self.assertEqual(Counter(x['band'] for x in r),dict(A1=1928,A2=1968,A3=2020,A4=1960,A5=2124))
        self.assertEqual(set(Counter(x['class_id'] for x in r).values()),{25})
        self.assertEqual(set(Counter(x['teacher_id'] for x in r).values()),{50})
    def test_no_outcomes(self):
        self.assertEqual(set(self.p[0]),{'student_id','population_id','class_id','teacher_id','band','b','k0','m0','h_relative'})
        with self.assertRaises(TypeError):self.p[0]['k0']=.9
        self.assertTrue(any(r['h_relative']>1 for r in self.p))
    def test_tamper(self):
        f=self.base/'test.csv'
        f.write_bytes(t.MASTER.read_bytes().replace(b'S00001',b'S90000'))
        self.assertRaises(ValueError,t.load,f)
        self.assertRaises(ValueError,t.select,f)
    def test_validation(self):
        for i,text in enumerate(['OTHER,S00001','ORTA-001-v1.0.0,S00001\nORTA-001-v1.0.0,S00001','ORTA-001-v1.0.0,S00901,X']):
            f=self.base/str(i)
            f.write_text('population_id,student_id\n'+text+'\n')
            self.assertRaises(ValueError,t.select,f)
        f=self.base/'changed'
        f.write_text('population_id,student_id,k0\n'+t.PID+',S00001,0\n')
        self.assertRaises(ValueError,t.select,f)
    def test_layer_join(self):
        f=self.base/'extra.csv'
        f.write_text('population_id,student_id,k0\n'+t.PID+',S00002,15\n'+t.PID+',S00001,20\n')
        r=t.attach(self.p[:2],f,prefix='reading')
        self.assertEqual(r[0]['reading__k0'],'20')
        self.assertEqual(self.p[0]['k0'],r[0]['k0'])
        self.assertNotIn('reading__k0',self.p[0])
        self.assertRaises(ValueError,t.attach,self.p[:3],f,prefix='reading')
        self.assertRaises(ValueError,t.attach,r,f,prefix='reading')
    def test_examples(self):
        build(self.base)
        a,b,c=[self.base/n for n in ('A_mathematics','B_reading','C_new_group')]
        self.assertEqual(t.sha(a/'baseline.csv'),t.sha(b/'baseline.csv'))
        self.assertNotEqual(t.sha(a/'assignment.csv'),t.sha(b/'assignment.csv'))
        for work in [a,b,c]:
            for fn in work.iterdir():
                self.assertEqual(t.sha(fn),t.sha(t.ROOT/'examples'/work.name/fn.name))
            self.assertEqual(len(read(work/'assignment.csv')),500)
            self.assertTrue(all(row['value']=='' for row in read(work/'outcome_template.csv')))
        for key in ('student_id','class_id','teacher_id'):
            self.assertTrue(set(x[key] for x in read(a/'baseline.csv')).isdisjoint(x[key] for x in read(c/'baseline.csv')))
    def test_clean_restart(self):
        a,b=self.base/'a',self.base/'b'
        meta=t.create_study(a,study_id='pilot',seed=12,n_units=128,stratify='band')
        (a/'outcome_template.csv').write_text('TEST-OUTCOME')
        info=t.rerun(a,b)
        self.assertEqual(meta['tables'],info['tables'])
        self.assertNotIn('TEST-OUTCOME',(b/'outcome_template.csv').read_text())
        self.assertEqual(t.sha(t.MASTER),t.HASH)
        self.assertRaises(FileExistsError,t.create_study,a,study_id='new',seed=1)
    def test_cluster_filter(self):
        f=self.base/'partial.csv'
        t._write(f,t.HEADER,self.p[:27])
        self.assertRaises(ValueError,t.create_study,self.base/'p',study_id='incomplete',seed=3,include=f,unit='class_id')
    def test_ui(self):
        out=self.base/'html'
        html(t.MASTER,out,t.PID,t.HASH)
        text=out.read_text(encoding='utf8')
        self.assertIn(json.dumps(t.MASTER.read_text(encoding='utf8')),text)
        self.assertIn(t.HASH,text)
        self.assertNotIn('https://',text)
        self.assertEqual(t.sha(out),t.sha(t.ROOT/'Population_Catalog_v1.0.0.html'))
if __name__=='__main__':unittest.main()
