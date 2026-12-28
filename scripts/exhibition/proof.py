"""Preflight every generated page, then write a self-contained internal proof."""
from artwork import *
from grid import layout_grid
from press import swatch
import sys
_SCRIPTS_DIR=str(ROOT/'scripts')
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0,_SCRIPTS_DIR)
from common import material_symbols as ms
from html import escape
from base64 import b64encode
from review import page_review,review_html
import re
def proof(temp,meta,c):
    k=c['kind']
    allowed={'4E535C','082C5E','1677FF','E0E5EC','151A21','FFFFFF','000000'}
    title=meta['category']+' · '+('伙伴计划' if c.get('series')=='partner' else '产品介绍' if 'series' in c else '展会配套')
    if k=='advert':title=title.replace(meta['category'],'单面会刊广告')+(' · 墨蓝底' if c['background']=='navy' else ' · 白底')
    out=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title>',
    '<style>body{background:#EBF0F6;color:#151A21;font:16px/1.6 "PingFang SC","Noto Sans CJK SC","Source Han Sans CN",sans-serif;margin:32px auto;width:90%;max-width:1280px}h1{color:#082C5E;font-size:28px;font-weight:600}img{display:block;max-height:78vh;max-width:100%;margin:16px auto}figcaption{text-align:center}figure{margin:32px 0}summary{cursor:pointer;color:#004DBA;padding:6px 0}body{overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;table-layout:fixed}td,th{padding:8px;border-bottom:1px solid #E0E5EC;vertical-align:top;text-align:left}th{color:#082C5E}details{margin:8px 0}details[open]{background:#fff;padding:12px}details[open] h3{margin:18px 0 4px}figure{margin:20px 0}@media(max-width:640px){table{font-size:13px}td,th{padding:5px 3px}details[open]{padding:8px}body{width:94%}}</style>',
    '<h1>'+title+'</h1>',f'<p>成品 {c["size"][0]} × {c["size"][1]} mm　单边出血 {c["bleed"]} mm　印刷参考 {c["dpi"]} dpi</p>']
    out.append('<p><b>RGB 屏幕审阅</b>　HTML、SVG、PNG 和印刷模拟图仅供核对，禁止送印。<br><b>CMYK 印刷</b>　审核后只用转曲矢量 PDF。文件 '+meta['pdf_output']['file']+'。</p>')
    if 'logo_basis' in layout_grid(c):
        out.append('<p>组合标实宽 '+str(meta['logo_width_mm'])+' mm（按当前参展版面模板固化，保留原始比例及安全区，不作为跨物料通用标准）。</p>')
    decisions={
        'board':'保留主副标题与单枚反白标。竖版只做产品宣传。去掉扫码、未确认的署名和行业示例。',
        'backdrop':'沿用所属主题的主墙文字。未加伙伴署名或二维码。按喷绘工艺出血。',
        'rollup':'产品取展览规范，伙伴取 03 折页并将计划名移至右上。均不放二维码和扫码文案。',
        'advert':'按香港场刊 A02 居中排列组合标、主张和说明，底栏放官网与一个入口。',
        'interaction':'仅保留官方贴面中的扫码提示与组合标。没有确认链接时单独留白，不套用展示码。',
        'table':'只展示当前主题对应的介绍或官网入口，活动登记另设桌牌。',
        'counter':'采用对应主题。咨询台只留组合标与主张，横竖贴面按展示方向安排扫码信息。',
        'fascia':'只保留组合标与展位号。'
    }
    meta['content_review']=dict(品牌='明道云 HAP',主题=title,取舍=decisions[k],移出画布='安装、出血、尺寸与联系方式核验提示',主视觉已选颜色=c.get('background','依对应原件'),行动='扫码进入对应入口' if any(r['qr_mm'] for r in meta['pages']) else '现场阅读或咨询')
    out.append('<details><summary>内容取舍与制作说明</summary><p>'+escape(decisions[k])+' 出血、尺寸和安装说明置于画布外。</p></details>')
    from origins import provenance,details
    provenance(c,meta)
    out.append(details(meta))
    checks=[]
    for i,r in enumerate(meta['pages'],1):
        s=(temp/f'{i}.svg').read_text()
        g=layout_grid(c);z=r['typography'];texts=[v['text'] for v in z];colors=set(x.upper() for x in re.findall('#([0-9A-Fa-f]{6})',s))
        check(colors<=allowed,'出现色表以外的颜色')
        check(g==r['grid'] and g['column_px']%8==0 and g['margin_px']>=32,'网格不符合规则')
        check(not re.search(r'<(?:image|filter|linearGradient|radialGradient|script|foreignObject)\b',s),'禁止装饰特效与外部资源')
        if k in ('board','backdrop','rollup'):
            a=BR['partner'] if c.get('series')=='partner' else BR
            check(texts==([a['label']] if 'label' in a else [])+a['headline']+a['sub'] and not r['qr_mm'],'主视觉主题或扫码入口不符')
            check(len(r['logos'])==1 and r['logos'][0]['dark'] and c['background']=='navy','缺反白标或墨蓝确认')
        if k=='interaction':check(bool(c['url'])==bool(r['qr_mm']),'互动码与输入不符')
        check(len({v['size'] for v in z})<=4 and all(v['size']%2==0 for v in z),'字号错误')
        check(all(v['weight'] in ([400,600] if r['font']=='PingFang SC' else [400,700]) for v in z),'字重错误')
        check(all(l['width_px']==g['logo_px'] and l['width_mm']>=20 for l in r['logos']),'组合标尺寸不符')
        if k in ('advert','interaction'):
            check(len(r['logos'])==1,'仅使用一枚组合标')
            l=r['logos'][0]
            check(l['width_mm']==(68 if k=='interaction' else 48) and l['dark']==(k=='interaction' or c.get('background')=='navy') and abs(2*l['x_px']+l['width_px']-r['canvas_px'][0])<.01,'顶部标志宽度、版本或居中位置不符')
        if k=='counter' and c['size']==[800,900]:
            mark,=r['logos']
            check(mark['dark'] and mark['width_px']==272 and abs(2*mark['x_px']+272-r['canvas_px'][0])<.01 and mark['y_px']==192,'竖版贴面顶部应为居中反白组合标，宽约 201.5 mm')
        if k=='table':
            check(len(r['logos'])==1 and len(r['qr_mm'])==1,'桌牌须保留一个组合标和一枚二维码')
            mark=r['logos'][0];w=r['canvas_px'][0]
            check(abs(2*mark['x_px']+mark['width_px']-w)<.01 and mark['dark'],'桌牌须在顶部居中使用反白组合标')
            check(abs(mark['width_px']-.6*r['qr_mm'][0][2]*w/c['size'][0])<=4.001,'桌牌组合标与码宽比例异常')
        for x,y,l,body in r['qr_mm']:
            check(body+.01>=c['distance']/8 and abs(body*12/182-r['white_margin_mm'])<.01,'码体或单边静区不符')
        with Image.open(temp/f'{i}.png') as im:
            if k in ('board','backdrop','rollup','interaction','table','counter'):
                check(im.getpixel((im.width-4,4))[:3]==(8,44,94),'实渲墨蓝不符')
            if k=='advert':
                bg=(8,44,94) if c['background']=='navy' else (255,255,255)
                check(im.getpixel((4,4))[:3]==bg and im.getpixel((4,im.height-4))[:3]==(8,44,94),'会刊实渲背景错误')
            hits=zxingcpp.read_barcodes(im)
            check([h.text for h in hits]==([r['decoded']] if r.get('decoded') else []),'设计稿二维码回读不符')
        w,h=r['canvas_px']
        (temp/f'{i}-canvas.svg').write_text(re.sub('width="[^"]+" height="[^"]+"',f'width="{w}" height="{h}"',s,count=1),encoding='utf8')
        caption='正面'
        out.append('<p>'+caption+' · PDF 实测 CMYK（%）　'+'，'.join(swatch(v) for v in r['cmyk_percent'])+'</p>')
        for mode,label in [('-press','CMYK 印刷模拟 · FOGRA39 · 屏幕显示为 RGB'),('','RGB 设计预览'),('-guide','安装或折线示意 · CMYK 模拟')]:
            f=temp/f'{i}{mode}.png'
            if not f.exists():continue
            desc=caption+' · '+label
            pic=f'<figure><figcaption>{desc}</figcaption><img alt="{desc}" src="data:image/png;base64,'+b64encode(f.read_bytes()).decode()+'"></figure>'
            out.append(pic if not mode else '<details><summary>'+desc+'</summary>'+pic+'</details>')
        changes,elements,heading=page_review(c,i,meta,s)
        checks.append({'内容':dict(主题=title,版面文字=texts,取舍对照=changes),
          '元素':elements,'配色':dict(RGB设计色=['#'+v for v in sorted(colors)],CMYK印刷色=[swatch(v) for v in r['cmyk_percent']],主导='墨蓝' if any(v['role']=='base' for v in r['panels']) else '白底',用途='逐块核对文字与底色，标志使用对应版本'),
          '网格':dict(g,折位mm=r['folds_mm'],遮挡mm=r['obstacles']),
          '字体':dict(字面=r['font'],字号=sorted(set(v['size'] for v in z)),标题核算=heading),
          '标志':r['logos'],'图标':'实际 0 个通用图标，调用官方检查器复核预览'})
        out.append(review_html(i,checks[-1]))
    if meta.get('registration'):out.append('<p>'+escape(meta['registration'])+'</p>')
    out.append('<p>'+escape(' '.join(meta['pending']))+'</p></html>')
    page=temp/'预览.html';page.write_text(''.join(out),encoding='utf8')
    errors,count=ms.validate_targets([str(page)],ms.load_codepoints(),False)
    check(not errors and count==0,'官方图标检查失败 '+str(errors))
    meta['preflight']=dict(pages=checks,status='文件检查通过，展示前须逐页完成七项视觉复核',icons='官方检查器通过，无通用图标')
    (temp/'audit.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
