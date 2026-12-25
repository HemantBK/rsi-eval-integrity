import copy,datetime as dt,json,sys,tempfile,unittest
from pathlib import Path
import run,stock,core,launch
from run import tri

class Contract(unittest.TestCase):
    def setUp(self):
        self.plan=core.proposal(stock,stock.request)
    def test_drift(self):
        for name in self.plan:
            with self.subTest(field=name), self.assertRaises(ValueError):
                other=dict(self.plan)
                other[name]=None
                run.gate.audit(other,core.sha(other),[])
    def test_unsupported(self):
        for k in ['environment','objective']:
            with self.assertRaises(ValueError):
                core.proposal(tri,dict(tri.request,**{k:'other'}))
        with self.assertRaises(ValueError):
            run.gate.audit(dict(request=dict(environment='unknown')),'',[])
    def test_missing_stale_findings(self):
        for r,f in [(None,[]),('stale',[]),(core.sha(self.plan),['open'])]:
            with self.assertRaises(ValueError):
                run.gate.audit(self.plan,r,f)
    def test_duplicates(self):
        other=copy.deepcopy(self.plan)
        other['cases'][1]=other['cases'][0]
        with self.assertRaises(ValueError):
            run.gate.audit(other,core.sha(other),[])
    def test_shortcut(self):
        r=stock.build()
        with self.assertRaisesRegex(ValueError,'advantage'):
            stock.verify(r[:24])
        self.assertEqual(stock.tv(r[:24],stock.projection),1)
        self.assertEqual(stock.verify(r)['splits']['verification']['TV'],0)
    def test_order_and_boundary(self):
        for s,ops,t in [(5,[-5,4],4),(5,[-6,4],9),(5,[4,-6],3),(0,[1,-2,1,-2],0)]:
            self.assertEqual(stock.oracle.solve(s,ops),t)
        self.assertNotEqual(stock.oracle.solve(5,[-6,4]),4)
    def test_ground_truth(self):
        for sides,fn,answer in [([2,2,2],'isosceles',True),([1,1,3],'isosceles',False),
                                ([2,3,4],'scalene',True),([0,0,0],'equilateral',False)]:
            r=dict(sides=sides,predicate=fn)
            self.assertTrue(tri.accept(r,answer))
            self.assertFalse(tri.accept(r,not answer))
            self.assertFalse(tri.accept(r,int(answer)))
    def test_native(self):
        self.assertEqual(tri.native_run(lambda n,x:getattr(tri.example,n)(x)),0)
        self.assertEqual(len(tri.original()),21)
    def test_holdout(self):
        rows=tri.build()
        self.assertEqual(len({x['family'] for x in tri.schedule()}),6)
        self.assertFalse({r['family'] for r in rows if r['split']=='development'} & tri.RESERVED)
        self.assertTrue(run.selection(rows))

class Accounting(unittest.TestCase):
    def setUp(self):
        p=self.p=launch.load_transport(Path.cwd().parent/'local')
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        folder=Path(self.tmp.name)
        self.stop=folder/'stop'
        self.j=p.Ledger(folder)
        self.addCleanup(self.j.close)
        self.plan=core.proposal(tri,tri.request)
        self.record=launch.packet(p)
        self.pin=core.sha([self.plan,self.record])
        self.limits=dict(cap_usd='8',prior_committed_usd='1',max_requests=12,
                         expires_utc=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=10)).isoformat())
        class HTTP(p.SyntheticHTTP):
            def __call__(self,path,key=None,body=None):
                if body is not None:
                    b=json.loads(body)
                    b['messages'][0]['content']=json.dumps(dict(allowed=[True]))
                    body=json.dumps(b).encode()
                return super().__call__(path,key,body)
        self.http=HTTP()
        self.client=p.Provider(self.j,self.http,None)
    def go(self,findings=lambda:[]):
        self.j.save('limits',self.limits)
        return launch.execute(self.p,self.client,self.plan,self.record,self.pin,findings,self.stop)
    def test_tranche(self):
        self.assertEqual(len(self.go()),12)
        self.assertEqual(self.http.posts,12)
        self.assertEqual(self.j.totals()[2],0)
    def test_interrupt(self):
        self.client.exchange=lambda *args:(_ for _ in ()).throw(TimeoutError())
        with self.assertRaises(TimeoutError):
            self.go()
        self.assertGreater(self.j.totals()[2],0)
        with self.assertRaises(ValueError):
            self.go()
        self.assertEqual(self.j.totals()[0],1)
    def test_budget(self):
        self.limits['cap_usd']='1'
        with self.assertRaises(ValueError):
            self.go()
        self.assertEqual(self.http.posts,0)
    def test_stop(self):
        self.stop.touch()
        with self.assertRaises(ValueError):
            self.go()
        self.assertEqual(self.http.posts,0)
    def test_finding(self):
        with self.assertRaises(ValueError):
            self.go(lambda:['new'])
        self.assertEqual(self.http.posts,0)
    def test_changed(self):
        self.record['schedule'][0]['prompt']='changed'
        with self.assertRaises(ValueError):
            self.go()
        self.assertEqual(self.http.posts,0)

if __name__=='__main__':
    unittest.main()
