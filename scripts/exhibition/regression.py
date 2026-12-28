"""Regression tests for the exhibition supplements. No external requests."""
import argparse,hashlib,json,tempfile
from copy import deepcopy
from pathlib import Path
from make import build,normalize,pdf,MM
from review import page_review,title_rule
from origins import provenance
from artwork import check,pingfang_path
from press import read_inks,package
import zipfile

def reject(fn,label,substr=None):
    try:fn()
    except ValueError as e:
        if substr is not None:check(substr in str(e),f'{label} 错误提示不符：{e}')
        return
    raise RuntimeError('未拦截 '+label)

def run(out,source_han=False):
    expect_font='Noto Sans CJK SC' if (source_han or pingfang_path()[1] is None) else 'PingFang SC'
    def b(raw,base,target):
        spec=dict(raw)
        if source_han:spec['source_han']=True
        return build(spec,base,target)
    for bad in (b'0 0 0 rg f',b'0 G',b'0 0 0 1 K',b'/P cs',b'1 0 0 1 k f',b'q 0 0 0 1 k Q f',b'f'):
        reject(lambda:read_inks(bad),'非授权颜色或无分色')
    blocked=['https://www.mingdao.com/landing/intro/?utm_source=event',
             'https://www.mingdao.com/landing/intro#start',
             'https://MINGDAO.com./landing/intro///?from=hall',
             'https://www.mingdao.com:443/landing/%69ntro/',
             'https://www.mingdao.com/landing/../landing/intro',
             'https://www.mingdao.com?ref=expo',
             'https://mingdao.com/#signup',
             'https://www.mingdao.com/landing/intro/?x=1#signup',
             'https://www.mingdao.com/landing//intro/',
             'https://WWW.MINGDAO.COM/','https://www.mingdao.com/landing/INTRO',
             'https://www.mingdao.com:99999/signup']
    for link in blocked:
        reject(lambda:b(dict(kind='interaction',registration_url=link),out,out/'denied'),link)
        check(not (out/'denied').exists(),'存在错误输出')
    # A test destination is encoded and decoded locally only. It is never delivered.
    valid='https://example.org/register?campaign=expo&ref=A%2B1#join'
    b(dict(kind='interaction',registration_url=valid),out,out/'ticket')
    check(json.loads((out/'ticket/audit.json').read_text())['pages'][0]['decoded']==valid,'链接未完整保留')
    b(dict(kind='interaction'),out,out/'blank')
    for folder in ('ticket','blank'):
        a=json.loads((out/folder/'audit.json').read_text())
        check(a['logo_width_mm']==68 and a['sticker_mm']==[34.25,88,141.5,141.5],'互动桌牌标志宽度或码位变化')
        check(a['pages'][0]['font']==expect_font,'互动桌牌字体不符：'+a['pages'][0]['font'])
    wall=dict(kind='backdrop',size=[2000,2400],background='navy')
    errors=[dict(wall,size=sz) for sz in ([6000,3000],[3000,2500],[2400,1800],[2000,2350])]
    errors += [dict(wall,series='partner',kind=k) for k in ('board','backdrop')]
    errors += [dict(kind=k) for k in ('handout','flyer','architecture','demo')]
    errors += [dict(kind=k,duplex=True) for k in ('fold','advert')]
    errors += [dict(kind='advert',background='blue')]
    errors += [dict(kind='advert',size=[210,290]),dict(kind='rollup',background='navy',show_qr=True),
               dict(kind='rollup',background='navy',size=[850,2000]),dict(kind='fold',bleed=0),
               dict(kind='fold',series='product',extra_option='relaxed'),
               dict(kind='fold',series='partner'),dict(kind='card',demo=True)]
    for item in errors:reject(lambda:normalize(item,out),'停用或错误参数')
    for k in ('board','backdrop'):
        for h in (2300,2400,3000):
            folder=out/(k+str(h))
            b(dict(wall,kind=k,size=[2000,h],obstruction=1000),out,folder)
            m=json.loads((folder/'audit.json').read_text())
            check(abs(m['logo_width_mm']-(88 if h==3000 else 80)*2000/375)<.001 and m['series']=='product','竖版展板主题或标志错误')
            check(m['pages'][0]['font']==expect_font,'展板/背景板字体不符')
    for i,series in enumerate(('product','partner')):
        panel=out/(series+'-vertical')
        b(dict(kind='counter',series=series,size=[800,900]),out,panel)
        p=json.loads((panel/'audit.json').read_text())['pages'][0]
        mark,=p['logos']
        check(mark['width_mm']==201.481 and mark['x_px']==404 and mark['y_px']==192 and mark['dark'],'竖版贴面标志比例或位置有误')
        check(len(p['qr_mm'])==1 and p['qr_mm'][0][2]==141.5 and p['decoded']==('https://www.mingdao.com' if i else 'https://www.mingdao.com/landing/intro/'),'竖版贴面二维码异常')
        check(p['font']==expect_font,'竖版贴面字体不符')
        r=dict(kind='rollup',series=series,background='navy')
        for w in (800,850):
            d=out/(series+str(w))
            b(dict(r,size=[w,2000],adapted_from=[800,2000],clamp=120),out,d)
            m=json.loads((d/'audit.json').read_text());p=m['pages'][0]
            check(w*.24<=m['logo_width_mm']<=w*.26 and not p['qr_mm'],'易拉宝标志或入口错误')
            check(all(not t['text'].endswith('，') for t in p['typography']),'断行逗号')
            check(p['spacing_px']['body_gap']==16,'易拉宝说明行距异常')
            check(p['font']==expect_font,'易拉宝字体不符')
            if i:check(p['typography'][0]['align']=='right','计划名未右对齐')
            bad=deepcopy(m);bad['pages'][0]['typography'][-1]['text']+='未经核准'
            reject(lambda:provenance(r,bad),'篡改文案')
        sign=out/(series+'-table')
        b(dict(kind='table',series=series),out,sign)
        sign_meta=json.loads((sign/'audit.json').read_text())
        face=sign_meta['pages'][0]
        check(sign_meta['logo_width_mm']==48 and face['qr_mm']==[[34.04,66.0,79.92,70.61]],'A5 桌牌组合标尺寸或二维码位置变化')
        check(face['decoded']==('https://www.mingdao.com' if i else 'https://www.mingdao.com/landing/intro/'),'桌牌入口有误')
        check(face['font']==expect_font,'桌牌字体不符')
        if series=='product':
            d=out/'productfold'
            b(dict(kind='fold',series='product'),out,d)
            fm=json.loads((d/'audit.json').read_text())
            s=fm['source']
            check(not s.get('adjusted'),'产品三折页应为官方原件')
            check(fm['pdf_output']['sha256'].startswith('5665c26f'),'产品三折页原件指纹不符')
            archive=out/'product.zip';package(d,archive)
            with zipfile.ZipFile(archive) as z:
                payload=z.read(s['source_file'])
                check(payload==(d/s['source_file']).read_bytes(),'折页原件变化')
                check(hashlib.sha256(payload).hexdigest().startswith('5665c26f'),'打包原件指纹不符')
            (d/s['source_file']).write_bytes(b'modified')
            reject(lambda:package(d,out/'wrong.zip'),'产品三折页被替换')
        for height in (285,297):
            d=out/(series+'ad'+str(height));b(dict(kind='advert',series=series,size=[210,height]),out,d)
            check(json.loads((d/'audit.json').read_text())['logo_width_mm']==48,'会刊广告组合标实宽应为 48 mm')
            page=json.loads((d/'audit.json').read_text())['pages'][0]
            lines=[x['text'] for x in page['typography']]
            if series=='partner':check(page['spacing_px']['body_gap']==16,'伙伴广告行距异常')
            check(page['font']==expect_font,'会刊广告字体不符')
            check(page['logos'][0]['dark'] and page['panels'][0]['role']=='base','广告默认墨蓝底反白标')
            check(lines[1+ (1 if series=='product' else 2):]==(['www.mingdao.com'] if series=='product' else ['www.mingdao.com','明道云伙伴计划']),'广告底部文案错误')
            with pdf.open(d/'proof-CMYK.pdf') as doc:check(len(doc)==1,'广告只能单面')
    reject(lambda:b(dict(kind='card',demo=True),out,out/'bad-card'),'未开放物料类型 card')
    reject(lambda:b(dict(kind='fold',series='partner'),out,out/'bad-pfold'),'未开放非产品折页')
    print(f'专项检查通过（字体：{expect_font}）。已验证展板范围、易拉宝适配、两款展示桌牌、官方产品三折页原件、单面广告、分色与登记码。')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source-han',action='store_true',help='强制使用主库 NotoSansSC-VF.ttf 动态实例化 400/700 备用字体')
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as temp:run(Path(temp),source_han=args.source_han)
