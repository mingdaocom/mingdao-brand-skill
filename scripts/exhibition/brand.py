"""Bind exhibition outputs to official brand-repo logos, fonts, and reference docs."""
import hashlib,json
from artwork import AS,BR,COMMON_ASSETS,NOTO_SC_VF,ROOT,check

def _git_blob_sha1(data):
    return hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()

def _sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as fp:
        for chunk in iter(lambda: fp.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def bind(c):
    spec=json.loads((AS/'brand-rules.json').read_text('utf8'))
    hits=[row for row in spec['categories'] if c['kind'] in row['kinds']]
    check(len(hits)==1,'物料必须对应一类参展规范')
    row=hits[0]
    check(BR['palette']['navy']==['082C5E',91,53,0,63],'墨蓝与品牌色表不符')
    for name in ['明道云&HAP.svg','明道云&HAP_dark.svg','mingdao.svg']:
        b=(ROOT/spec['refs'][name]['path']).read_bytes()
        h=_git_blob_sha1(b)
        check(spec['refs'][name]['blob']==h,'组合标与官方源文件不一致')
    font_manifest=json.loads((COMMON_ASSETS/'fonts'/'nocoly'/'SOURCE.json').read_text('utf8'))
    expected_noto=font_manifest['fonts']['zh-CN']['sha256']
    check(NOTO_SC_VF.is_file() and _sha256(NOTO_SC_VF)==expected_noto,'主库备用字体 NotoSansSC-VF.ttf 缺失或校验不符')
    if c['kind']=='rollup':
        check(150<=c['dpi']<=200,'易拉宝按 150–200 dpi 生成校样')
    keys=dict.fromkeys(spec['common']+row['rules'])
    sources=[]
    for k in keys:
        f=dict(spec['refs'][k])
        p=ROOT/f['path']
        check(p.is_file(),'缺少主库品牌规范文件 '+k)
        b=p.read_bytes()
        check(bool(b.strip()),'主库品牌规范文件为空 '+k)
        current=_git_blob_sha1(b)
        f['current_blob']=current
        f['snapshot_match']=(current==f.get('blob'))
        sources.append(f)
    return dict(category=row['title'],brand_rules=dict(reviewed=spec['date'],sources=sources,manual_review=row['criteria'],exhibition_template=row['project'],release='参展物料规范 · 官方品牌库合入版'))
