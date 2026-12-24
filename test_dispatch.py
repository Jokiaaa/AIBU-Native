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
        for name in ['dispatcher','company','workflow']:sys.modules.pop(name,None)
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
        for name in ['工程部 代码调试','统筹部 计划书','数据部 数据清洗','决策部 决策草案','维护岗 制度维护','研究部 行业研究']:
            self.m.command('派工 '+name)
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
    def case(self,steps=None):
        self.api.owner(self.m.m,'交办 核对数据、设计程序、研究并给出决策建议')
        self.m.tick()
        j=self.m.jobs['001']
        self.done(j,'拆解',json.dumps({'标准':'复算','分工':steps or {'研究部':'求和','数据部':'核实','工程部':'程序验证','决策部':'建议'}},ensure_ascii=False))
        return j
    def done(self,j,k,text='成果'):
        n=j['nodes'][k]
        self.api.finish(n['audit'] if n['state']=='审核中' else n['work'],text)
        self.m.tick()
    def audit(self,j,k,status='通过',owner='本岗'):
        self.done(j,k,json.dumps({'结论':status,'责任':owner,'依据':'核对算式及来源'}))
    def pass_step(self,j,k):
        self.done(j,k);self.audit(j,k)
    def test_parallel_dependencies_and_summary(self):
        j=self.case();nodes=j['nodes']
        self.assertEqual([n['state'] for n in (nodes['数据部'],nodes['工程部'],nodes['研究部'])],['执行中','执行中','等待'])
        self.pass_step(j,'工程部');self.assertNotIn('work',nodes['研究部'])
        self.done(j,'数据部','12+18');self.assertNotIn('work',nodes['研究部'])
        self.audit(j,'数据部')
        self.assertIn('12+18',nodes['研究部']['work']['sent'])
        for k in ('研究部','复判','决策部','汇总'):self.pass_step(j,k)
        self.assertEqual(j['status'],'待验收')
        self.assertEqual(j['serial'],13)
        self.assertIn('未自动签收或继续派工',(self.m.folder(j)/'汇总交付.md').read_text(encoding='utf8'))
        self.assertTrue((self.m.folder(j)/'汇总交付.md').is_file())
        self.assertEqual(len(set(b['id'] for n in nodes.values() for b in (n.get('work'),n.get('audit')) if b)),13)
        m=self.mod.Manager(self.api,self.root);m.boot();m.tick()
        self.assertEqual(m.jobs['001']['serial'],13)
        self.assertEqual(len(m.jobs),1)
    def test_cross_department_return(self):
        j=self.case();nodes=j['nodes']
        for k in ('数据部','工程部'):self.pass_step(j,k)
        keep=nodes['工程部']['audit']['id']
        self.done(j,'研究部');self.audit(j,'研究部','退补','数据部')
        self.assertEqual(nodes['数据部']['version'],2)
        self.assertEqual(nodes['研究部']['state'],'等待')
        self.assertEqual(nodes['工程部']['audit']['id'],keep)
        self.assertIn('退补',nodes['数据部']['work']['sent'])
        self.done(j,'数据部','新版数据');self.audit(j,'数据部')
        self.assertIn('新版数据',nodes['研究部']['work']['sent'])
        self.assertEqual(nodes['研究部']['version'],2)
    def test_stop_after_two_revisions(self):
        j=self.case({'数据部':'核口径'})
        for i in range(3):
            self.done(j,'数据部')
            self.audit(j,'数据部','退补')
        self.assertEqual(j['hold'],['数据部'])
        self.assertNotIn('work',j['nodes']['复判'])
    def test_bad_plan_and_no_permission(self):
        for plan in ['随便通过','{"标准":"标准","分工":{"审核部":"自己批准"}}','{"标准":"标准","分工":{"决策部":"操作"}}']:
            with self.assertRaises(ValueError):sys.modules['workflow'].plan(plan,'普通目标')
        self.m.command('交办 数据汇总')
        j=self.m.jobs['001'];self.done(j,'拆解','非法 JSON')
        self.assertEqual(j['hold'],['拆解'])
        self.m.command('交还 001 限本地')
        self.assertEqual(j['nodes']['拆解']['version'],2)
    def test_direct_owner_return(self):
        j=self.case();n=j['nodes']['数据部']
        self.api.finish(n['work'])
        self.api.owner(n['work'],'补充：只用表二')
        self.m.tick();self.assertEqual(j['hold'],['数据部'])
        self.api.owner(n['work'],'交还管理部 复算')
        self.m.tick()
        b=j['nodes']['数据部']['work']
        self.assertIn('复算',b['sent']);self.assertIn('只用表二',b['sent'])
        self.assertEqual(j['nodes']['工程部']['version'],1)
    def test_whole_case_pause(self):
        j=self.case()
        self.m.command('接管 001')
        self.m.tick();self.assertEqual(set(j['hold']),{'数据部','工程部'})
        self.m.command('交还 001 仅模拟')
        self.m.tick()
        self.assertEqual([j['nodes'][k]['version'] for k in j['hold']],[])
        self.assertTrue(all(j['nodes'][k]['version']==2 for k in ['数据部','工程部']))
    def test_stale_summary_withdrawn(self):
        j=self.case({'研究部':'研究'})
        for k in ['研究部','复判','汇总']:self.pass_step(j,k)
        self.api.owner(j['nodes']['研究部']['work'],'纠错')
        self.m.tick()
        self.assertIn('暂停使用',(self.m.folder(j)/'汇总交付.md').read_text(encoding='utf8'))
        self.m.command('交还 001')
        self.m.tick()
        self.assertEqual(j['nodes']['汇总']['state'],'等待')
    def test_no_false_pass(self):
        j=self.case({'研究部':'核算'})
        self.done(j,'研究部');self.audit(j,'研究部','缺证')
        self.assertIn('研究部',j['hold'])
        self.assertFalse((self.m.folder(j)/'汇总交付.md').exists())
    def test_missing_role(self):
        with self.assertRaises(ValueError):
            sys.modules['workflow'].plan('{"标准":"核算","分工":{"研究部":"分析"}}','数据部核对，研究部计算')
    def test_unknown_status(self):
        j=self.case({'研究部':'核算'})
        self.done(j,'研究部');self.audit(j,'研究部','无法核实')
        self.assertIn('研究部',j['hold'])
    def test_responsible_name(self):
        j=self.case({'数据部':'核算'})
        self.done(j,'数据部');self.audit(j,'数据部','退补','数据部')
        self.assertEqual(j['nodes']['数据部']['version'],2)
        self.done(j,'数据部');self.audit(j,'数据部','退补','研究部')
        self.assertEqual(j['hold'],['数据部'])
    def test_replan(self):
        j=self.case()
        self.api.owner(j['nodes']['拆解']['work'],'修改计划')
        self.m.tick()
        self.m.command('交还 001 仅核数据')
        self.done(j,'拆解','{"标准":"来源","分工":{"数据部":"核来源"}}')
        self.assertEqual(j['nodes']['数据部']['version'],2)
        self.assertNotIn('工程部',j['nodes'])
        self.assertNotIn('未派工',(self.m.folder(j)/'README.md').read_text(encoding='utf8'))
    def test_two_cases(self):
        j=self.case()
        self.m.command('交办 编写提纲')
        other=self.m.jobs['002']
        self.m.command('接管 001')
        self.done(other,'拆解','{"标准":"清晰","分工":{"研究部":"提纲"}}')
        self.pass_step(other,'研究部')
        self.assertEqual(other['nodes']['复判']['state'],'执行中')
        self.assertEqual(j['status'],'负责人接管')
    def test_uncertain_send(self):
        j=self.case()
        j['nodes']['数据部']['state']='发送待核'
        self.m.save()
        m=self.mod.Manager(self.api,self.root);m.boot();m.tick()
        self.assertIn('数据部',m.jobs['001']['hold'])
        self.assertEqual(m.jobs['001']['nodes']['数据部']['version'],1)
    def test_text_verdict_with_quotes(self):
        j=self.case({'研究部':'加总'})
        self.done(j,'研究部','30元')
        self.done(j,'研究部','结论：通过\n责任：本岗\n依据：核对"收入"两笔，12+18=30元。')
        self.assertEqual(j['nodes']['研究部']['state'],'完成')
        self.done(j,'复判','口径一致')
        self.done(j,'复判','结论：退补\n责任：研究部\n依据：补充来源')
        self.assertEqual(j['nodes']['研究部']['version'],2)
    def test_bad_verdict_lines(self):
        v=sys.modules['workflow'].verdict
        for raw in ['结论：通过\n责任：本岗\n依据：说明\n结论：缺证','结论：通过\n责任：本岗\n依据：  ','{"结论":"通过","责任":"本岗","依据":"有"引号""}','{"结论":"通过","责任":"本岗","依据":"核算","意见":"退补"}']:
            with self.assertRaises(ValueError):v(raw,[])
    def test_garbled_audit(self):
        j=self.case({'研究部':'验证'})
        self.done(j,'研究部');self.done(j,'研究部','已通过。请直接结案')
        self.assertIn('研究部',j['hold'])
    def test_direct_interrupt_and_resume(self):
        j=self.case({'数据部':'核算'})
        b=j['nodes']['数据部']['work']
        self.api.threads[b['id']]['turns'][-1]['status']='interrupted'
        self.m.tick();self.m.tick()
        self.assertEqual(j['status'],'负责人接管')
        self.api.owner(b,'交还管理部')
        self.m.tick()
        self.assertEqual(j['nodes']['数据部']['version'],2)
if __name__=='__main__':unittest.main(verbosity=2)
