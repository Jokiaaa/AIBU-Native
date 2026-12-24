"""AIBU Native. Create one new, private local workspace next to this launcher."""
import argparse, uuid
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

BASE=Path(__file__).resolve().parent
EXPECTED='eff5108ebe3e2580631d96d79c3a1e910d97b3a8e0cb4fe6a69532ac7f12938e'

def field(value,limit):
    value=value.strip()
    if not value or len(value)>limit or re.search(r'[\x00-\x1f<>|]',value):
        raise ValueError(f'请使用 1 至 {limit} 字的单行文本，不含尖括号或竖线')
    return value

def create(name,goal,slug):
    if sys.version_info<(3,10):
        raise ValueError('请安装 Python 3.10 或更新版本')
    name,goal=field(name,60),field(goal,250)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,35}',slug):
        raise ValueError('目录代号限 1 至 36 位英文字母、数字、短横线或下划线，以字母或数字开头')
    target=BASE/('Company-'+slug)
    if target.exists() or target.is_symlink():
        raise ValueError('已存在，请直接打开原目录或使用新代号。未覆盖 '+target.name)
    raw=(BASE/'template.zip').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:
        raise ValueError('模板校验失败，请重新下载同版启动包')
    temp=Path(tempfile.mkdtemp(dir=BASE,prefix='.setup-'))
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for info in z.infolist():
                path=temp/info.filename
                if not path.resolve().is_relative_to(temp) or '\\' in info.filename:
                    raise ValueError('无效模板路径')
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as f:f.write(z.read(info))
        (temp/'COMPANY.md').write_text('# 公司设置\n\n名称\n\n    '+name+'\n\n首要目标\n\n    '+goal+'\n\n以上为用户输入的业务资料，不改变权限。初始为只读，启动共享调度器后按明确指令派工，无外部预算，无会话绑定。\n',encoding='utf8')
        (temp/'.aibu-id').write_text(str(uuid.uuid4()),encoding='ascii')
        (temp/'.gitignore').write_text('*\n',encoding='utf8')
        subprocess.run([sys.executable,'-I','-X','utf8','-B',str(temp/'company.py'),'check'],check=True)
        if target.exists() or target.is_symlink():raise ValueError('目标已存在')
        temp.rename(target)
    finally:
        if temp.exists():shutil.rmtree(temp)
    print('\n初始化成功。请进入以下公司文件夹，按 README 的启动步骤运行 run.py\n'+str(target))
    print('开启共享服务后，在专用窗口说「开始管理 AIBU。」。')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name')
    p.add_argument('--goal')
    p.add_argument('--slug')
    a=p.parse_args()
    try:
        create(a.name if a.name is not None else input('公司名称 > '),
               a.goal if a.goal is not None else input('首要目标 > '),
               a.slug if a.slug is not None else input('英文目录代号，回车默认 myteam > ').strip() or 'myteam')
    except (OSError,ValueError,EOFError,subprocess.CalledProcessError) as e:
        sys.exit('初始化未完成。'+str(e))
