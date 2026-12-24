"""Run from a clean download. Tests create isolated workspaces only."""
import json, os, re, shutil, subprocess, sys, tempfile, unittest, zipfile, hashlib
from pathlib import Path, PureWindowsPath
BASE=Path(__file__).resolve().parent
class Native(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'新公司 test'
        self.root.mkdir()
        for name in ['init.py','template.zip','Start-Windows.cmd','Start-Mac.command']:
            shutil.copy2(BASE/name,self.root/name)
        self.c=self.root/'Company-one'

    def call(self,script,*args,ok=True):
        p=subprocess.run([sys.executable,'-I','-X','utf8','-B',str(script),*args],cwd=self.root,capture_output=True,encoding='utf8')
        self.assertEqual(p.returncode==0,ok,p.stdout+p.stderr)
        return p.stdout

    def init(self,slug='one',ok=True):
        return self.call('init.py','--name','示例公司','--goal','离线计划','--slug',slug,ok=ok)

    def test_isolation(self):
        self.init()
        self.call(self.c/'company.py','new','数字合计')
        self.init('two')
        self.init(ok=False)
        self.assertTrue((self.c/'05_Operations/tasks/001/handoff.md').is_file())
        self.assertFalse((self.root/'Company-two/05_Operations/tasks/001').exists())
        self.assertIn('数字合计',(self.c/'05_Operations/README.md').read_text(encoding='utf8'))
        self.call(self.c/'company.py','new','无效|标题',ok=False)
        self.call(self.c/'company.py','check')
        self.assertIn('交叉核验',self.call(self.c/'company.py','search','交叉核验'))

    def test_onboarding(self):
        first='开始管理 AIBU。'
        self.assertIn(first,self.init())
        m=self.c/'02_Departments/management'
        for f in (BASE/'README.md',BASE/'AGENTS.md',self.c/'AGENTS.md',m/'负责人引导.md'):
            self.assertIn(first,f.read_text(encoding='utf8'))
        guide=(m/'负责人引导.md').read_text(encoding='utf8')
        for phrase in ('今日简报','检查交付','我要验收','只读','独立审核','initialization_prompts.md'):
            self.assertIn(phrase,guide)
        self.assertTrue((m/'initialization_prompts.md').is_file())
        self.assertFalse((self.c/'05_Operations/tasks/001').exists())

    def test_controls(self):
        self.init('../test',False)
        self.init('C:\\company',False)
        with (self.root/'template.zip').open('ab') as f:f.write(b'bad')
        self.init(ok=False)
        self.assertFalse(self.c.exists())

    def test_management(self):
        self.init()
        tech=self.c/'02_Departments/engineering/technology'
        self.call(tech/'tests/test_management_checkpoint.py')
        self.call(tech/'code/check_management_checkpoint.py','check','受理')
        self.call(tech/'code/check_management_checkpoint.py','check','收尾')
        self.assertEqual(len(list((self.c/'05_Operations/tasks').iterdir())),1)
        self.assertEqual((self.c/'02_Departments/management/conversation_registry.md').read_text(encoding='utf8').count('未绑定'),8)

    def projects(self):
        self.init()
        roles=['management','engineering','audit','research','coordination','decision','data']
        records=[]
        for role in roles:
            path=str((self.c if role=='management' else self.c/'02_Departments'/role).resolve())
            records.append(dict(path=path,rootPaths=[path],projectId=role,hostId='demo',projectKind='local'))
        self.registry=self.c/'.local-projects.json'
        return records

    def run_map(self,rows,action='preview',ok=True):
        p=subprocess.run([sys.executable,'-I','-B','-X','utf8',str(self.c/'projects.py'),action],
                         input=json.dumps(dict(projects=rows)),capture_output=True,encoding='utf8')
        self.assertEqual(p.returncode==0,ok,p.stdout+p.stderr)
        return p.stdout

    def test_bind(self):
        rows=self.projects()
        other=str(self.root/'other'/'02_Departments'/'research')
        rows.append(dict(rows[3],path=other,rootPaths=[other],projectId='outside'))
        self.run_map(rows)
        self.assertFalse(self.registry.exists())
        self.run_map(rows,'bind')
        snapshot=self.registry.read_bytes()
        self.assertEqual(len(json.loads(snapshot)),7)
        self.assertNotIn(b'outside',snapshot)
        self.run_map(rows,'bind')
        self.assertEqual(self.registry.read_bytes(),snapshot)

    def test_ambiguous(self):
        rows=self.projects()
        for last in [dict(rows[-1],hostId='other'),dict(rows[-1],projectId='audit'),
                     dict(rows[-1],projectKind='remote'),dict(rows[-1],rootPaths=[]),
                     dict(rows[-1],projectId='')]:
            self.run_map(rows[:-1]+[last],'bind',False)
        self.run_map(rows+[rows[0]],'bind',False)
        self.run_map(rows[1:],'bind',False)
        self.assertFalse(self.registry.exists())

    def test_restore(self):
        rows=self.projects()
        self.run_map(rows,'bind')
        old=self.registry.read_bytes()
        self.run_map(rows[:-1],'bind',False)
        rows[-1]['projectId']='changed'
        self.run_map(rows,'preview',False)
        self.run_map(rows[:-1],'rebind',False)
        self.assertEqual(old,self.registry.read_bytes())
        self.run_map(rows,'rebind')
        self.assertEqual(json.loads(self.registry.read_bytes())['data']['projectId'],'changed')

    def test_native_rules(self):
        self.init()
        for file in ['dispatcher.py','workflow.py','transport.py','run.py','.local-projects.json']:
            self.assertFalse((self.c/file).exists())
        m=self.c/'02_Departments/management'
        guide=(m/'桌面项目与会话.md').read_text(encoding='utf8')
        for key in ['list_projects','read_thread','list_threads','wait_threads','create_thread','send_message_to_thread','接管','交还','未要求决策','待复核']:
            self.assertIn(key,guide)
        self.assertIn('任务按目标编号，对话按工作需要选择',(m/'rules.md').read_text(encoding='utf8'))

    def test_platform(self):
        with zipfile.ZipFile(self.root/'template.zip') as z:
            self.assertEqual(len(z.namelist()),len(set(p.casefold() for p in z.namelist())))
            for n in z.namelist():
                self.assertFalse(PureWindowsPath(n).is_absolute() or '..' in PureWindowsPath(n).parts)
                self.assertNotRegex(n,r'[<>:"\\|?*]')
                self.assertLess(len(n),160)
                if n.endswith('.py'):compile(z.read(n),n,'exec')
        env=dict(os.environ,AIBU_TEST='1',PYTHONUTF8='1')
        cmd=['cmd.exe','/d','/c','Start-Windows.cmd'] if os.name=='nt' else ['/bin/bash','Start-Mac.command']
        result=subprocess.run(cmd,cwd=self.root,input=b'Demo\nLocal\none\n',capture_output=True,env=env,timeout=60)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue((self.c/'COMPANY.md').exists())

if __name__=='__main__':unittest.main(verbosity=2)
