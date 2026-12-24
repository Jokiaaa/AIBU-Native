"""Run from a clean download. Tests create isolated workspaces only."""
import os, re, shutil, subprocess, sys, tempfile, unittest, zipfile, hashlib
from pathlib import Path, PureWindowsPath
BASE=Path(__file__).resolve().parent
class Native(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'新公司 test'
        self.root.mkdir()
        for name in ['start.py','init.py','template.zip','Start-Windows.cmd','Start-Mac.command']:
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
        result=subprocess.run(cmd,cwd=self.root,input=b'Demo\nLocal\none\n4\n',capture_output=True,env=env,timeout=60)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue((self.c/'COMPANY.md').exists())

if __name__=='__main__':unittest.main(verbosity=2)
