"""Regenerate the review set in a fresh directory."""
import argparse, json, sys
from pathlib import Path
from make import ROOT, build

def run(out,source_han=False):
    errors=[]
    examples_dir=ROOT/'examples'/'exhibition'
    for path in sorted(examples_dir.glob('*.json')):
        try:
            raw=json.loads(path.read_text('utf8'))
            if source_han:raw['source_han']=True
            build(raw,path.parent,out/path.stem)
        except Exception as e:
            errors.append(f'{path.stem}：{e}')
    if errors: sys.exit('\n'.join(errors))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('out',type=Path)
    ap.add_argument('--source-han',action='store_true',help='强制使用主库 NotoSansSC-VF.ttf 动态实例化 400/700 备用字体')
    args=ap.parse_args()
    run(args.out,source_han=args.source_han)
