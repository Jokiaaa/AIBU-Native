"""Interactive installer and company selector. Does not open unrelated workspaces."""
import sys,os,subprocess,venv,importlib.util,uuid
from pathlib import Path
base=Path(__file__).resolve().parent
flags=['-I','-B','-X','utf8']
def call(exe,script,*args):
    return subprocess.call([str(exe),*flags,str(script),*args],cwd=script.parent)
def main():
    if sys.version_info<(3,10):sys.exit('请安装 Python 3.10 或更新版本')
    items=sorted(p for p in base.glob('Company-*') if p.is_dir() and p.resolve()==p and (p/'.aibu-id').is_file())
    if items:
        for i,p in enumerate(items,1):print(i,p.name)
        choice=input('输入公司序号，或输入 0 新建 > ').strip()
        if not choice.isdigit() or not 0<=int(choice)<=len(items):sys.exit('序号无效')
        if int(choice):folder=items[int(choice)-1]
        else:items=[]
    if not items:
        before=set(base.glob('Company-*'))
        name=input('公司名称 > ')
        goal=input('首要目标 > ')
        slug=input('英文目录代号，回车默认 myteam > ').strip() or 'myteam'
        if call(sys.executable,base/'init.py','--name='+name,'--goal='+goal,'--slug='+slug):return 1
        folder,=set(base.glob('Company-*'))-before
    print('当前公司',folder.name)
    print('1  本地 Ollama    2  独立账号登录    3  使用已登录账号    4  仅检查')
    mode=input('启动方式（回车仅检查）> ').strip() or '4'
    script=folder/'run.py'
    if mode=='4':return call(sys.executable,script,'--check')
    if mode not in ['1','2','3']:return 1
    v=Path.home()/'.aibu-native-2.1'/'venv-beta1'
    exe=v/('Scripts/python.exe' if os.name=='nt' else 'bin/python3')
    if not exe.exists() or subprocess.call([str(exe),'-I','-c','import websockets; assert websockets.__version__=="15.0.1"']):
        if input('需要在专属虚拟环境从 PyPI 安装 websockets 15.0.1，输入 y 继续 > ').lower()!='y':return 1
        venv.create(v,with_pip=True)
        subprocess.run([str(exe),'-I','-m','pip','install','--only-binary=:all:','websockets==15.0.1'],check=True)
    if mode=='2':return call(exe,script,'--login')
    opts=[]
    if mode=='1':
        model=input('已安装的 Ollama 模型名 > ').strip()
        if not model:return 1
        opts=['--local',model]
    if input('同时打开独立桌面窗口？[Y/n] > ').lower()!='n':opts.append('--desktop')
    return call(exe,script,*opts)
if __name__=='__main__':
    try:sys.exit(main())
    except (KeyboardInterrupt,EOFError):sys.exit(1)
