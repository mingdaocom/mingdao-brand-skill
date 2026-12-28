"""Bootstrap a fresh environment without modifying system Python."""
import argparse,os,subprocess,sys,venv
from pathlib import Path
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('env',type=Path)
    cli.add_argument('--wheels',type=Path)
    cli.add_argument('--index-url')
    cli.add_argument('--smoke',type=Path)
    a=cli.parse_args()
    if a.env.exists():cli.error('请选择新的虚拟环境目录')
    if not (3,11)<=sys.version_info[:2]<=(3,13):cli.error('请使用 Python 3.11–3.13')
    script_dir=Path(__file__).resolve().parent
    repo_root=script_dir.parents[1]
    venv.EnvBuilder(with_pip=True,symlinks=os.name!='nt').create(a.env)
    py=a.env.resolve()/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    opts=(['--no-index','--find-links',a.wheels] if a.wheels else ['--index-url',a.index_url] if a.index_url else [])
    subprocess.run([py,'-Im','pip','install','--disable-pip-version-check','--only-binary=:all:',*opts,'-r',script_dir/'requirements.txt'],check=True)
    subprocess.run([py,'-Im','pip','check'],check=True)
    subprocess.run([py,'-B',repo_root/'scripts/common/material_symbols.py','verify-assets'],check=True)
    if a.smoke:
        ex_dir=repo_root/'examples/exhibition'
        for name in ['01-board','27-backdrop','04-rollup','20-partner-rollup','07-product-fold','26-interaction','35-product-ad-navy','36-partner-ad-navy']:
            subprocess.run([py,'-B',script_dir/'make.py',ex_dir/(name+'.json'),a.smoke/name],check=True)
    print(py)
if __name__=='__main__':main()
