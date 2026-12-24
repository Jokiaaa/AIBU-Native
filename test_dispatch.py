"""Offline lifecycle, replay and interruption checks in a disposable company."""
import os,sys,json,unittest,tempfile,subprocess,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
class Fake:
    def __init__(self):
        self.threads={}
        self.n=0
    def call(self,method,**p):
        if method=='thread/start':
            id=str(len(self.threads))
            self.threads[id]=dict(id=id,cwd=p['cwd'],turns=[])
            return dict(thread=self.threads[id])
        t=self.threads[p['threadId']]
        if method in ('thread/read','thread/resume'):return dict(thread=t)
        if method=='thread/name/set':
            t['name']=p['name'];return {}
        if method=='turn/start':
            self.n+=1
            u=dict(id=str(self.n),status='inProgress',items=[dict(type='userMessage',content=p['input'])])
            t['turns'].append(u)
            return dict(turn=u)
        if method=='turn/interrupt':
            assert t['turns'][-1]['id']==p['turnId']
            t['turns'][-1]['status']='interrupted'
            return {}
        raise AssertionError(method)
    def finish(self,b,text='ok'):
        u=self.threads[b['id']]['turns'][-1]
        u['items'].append(dict(type='agentMessage',text=text));u['status']='completed'
    def owner(self,b,text):
        self.call('turn/start',threadId=b['id'],input=[dict(type='text',text=text)])
        self.finish(b)

class Test(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        for f in ('init.py','template.zip'):shutil.copy2(base/f,self.root/f)
        subprocess.run([sys.executable,'-I','-B','-X','utf8',str(self.root/'init.py'),'--name','A','--slug','a','--goal','test'],check=True,stdout=subprocess.DEVNULL)
        self.c=self.root/'Company-a'
        sys.path.insert(0,str(self.c));self.addCleanup(sys.path.pop,0)
        for name in ['dispatcher','company']:sys.modules.pop(name,None)
        import dispatcher
        self.mod=dispatcher
        self.api=Fake()
        self.m=dispatcher.Manager(self.api,self.root)
        self.m.boot();self.api.finish(self.m.m)
    def job(self):
        self.api.owner(self.m.m,'派工 研究部 12+18')
        self.m.tick()
        return self.m.jobs['001']
    def test_route(self):
        j=self.job()
        self.api.finish(j['bindings']['执行'],'30')
        self.m.tick()
        self.assertEqual(len(self.api.threads),3)
        self.assertEqual(j['bindings']['复核']['role'],'审核部')
        self.api.finish(j['bindings']['复核'],'需补充依据')
        self.m.tick()
        self.assertEqual(j['status'],'待验收')
        self.assertEqual(j['review'],'需补充依据')
        m2=self.mod.Manager(self.api,self.root);m2.boot();m2.tick()
        self.assertEqual(len(self.api.threads),3)
        self.assertEqual(len(list(self.m.folder(j).glob('0*-*'))),2)
        self.assertEqual(len(m2.jobs),1)
        self.assertIn('待验收',(self.c/'05_Operations/README.md').read_text(encoding='utf8'))
    def test_interrupt(self):
        j=self.job()
        self.m.command('接管 001')
        self.assertEqual(j['status'],'负责人接管')
        self.m.tick()
        self.assertEqual(len(self.api.threads),2)
        self.m.command('交还 001 核算')
        self.assertEqual(j['round'],2)
        b=j['bindings']['执行']
        self.api.threads[b['id']]['turns'][-1]['status']='interrupted'
        self.m.tick();self.assertEqual(j['status'],'负责人接管')
        self.api.owner(b,'交还管理部')
        self.m.tick();self.m.tick()
        self.assertEqual(j['round'],3)
    def test_manual(self):
        j=self.job();b=j['bindings']['执行']
        self.api.finish(b,'交还管理部')
        self.api.owner(b,'我要接管')
        self.m.tick();self.m.tick()
        self.assertEqual(j['status'],'负责人接管')
        self.assertNotIn('复核',j['bindings'])
        self.api.owner(b,'交还管理部 更正')
        self.m.tick()
        self.assertIn('更正',b['sent'])
    def test_controls(self):
        self.m.command('派工 审核部 自审')
        self.assertFalse(self.m.jobs)
        j=self.job()
        self.m.command('派工 研究部 12+18')
        self.assertEqual(len(self.m.jobs),1)
        self.api.threads[j['bindings']['执行']['id']]['cwd']=str(self.root)
        with self.assertRaises(ValueError):self.m.tick()
    def test_several(self):
        for name in ['代码调试','计划书','数据清洗','交易决策草案','制度维护','行业研究']:
            self.m.command('交办 '+name)
        self.assertEqual(len(set(j['role'] for j in self.m.jobs.values())),6)
    def test_revised_delivery(self):
        j=self.job();b=j['bindings']['执行']
        self.api.finish(b,'v1');self.m.tick()
        first=j['bindings']['复核']
        self.api.owner(b,'修正输入')
        self.m.tick()
        self.assertEqual(j['stage'],'执行')
        self.assertEqual(self.api.threads[first['id']]['turns'][-1]['status'],'interrupted')
        self.m.command('交还 001')
        self.api.finish(b,'v2');self.m.tick()
        self.assertNotEqual(first['id'],j['bindings']['复核']['id'])
        self.assertEqual(j['delivery'],'v2')
    def test_unknown_send(self):
        j=self.job();b=j['bindings']['执行']
        self.api.finish(b,'交还管理部')
        b.pop('turn');b.pop('sent');j['status']='待核发送'
        self.m.tick();self.m.tick()
        self.assertEqual(j['status'],'负责人接管')
        self.assertEqual(j['round'],1)
    def test_failure(self):
        j=self.job();b=j['bindings']['执行']
        self.api.threads[b['id']]['turns'][-1]['status']='failed'
        self.m.tick()
        self.assertEqual(j['status'],'负责人接管')
        self.assertFalse(j.get('delivery'))
if __name__=='__main__':unittest.main(verbosity=2)
