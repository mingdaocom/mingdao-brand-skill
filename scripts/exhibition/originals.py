"""Preserve the official product tri-fold master."""
import base64,hashlib,json,re,tempfile,zipfile
from pathlib import Path
from artwork import AS,BR,MM,check,pdf,Image,zxingcpp

def master(series):
    check(series=='product','公开版仅提供官方产品三折页原件')
    src=json.loads((AS/'sources.json').read_text('utf8'))['product']
    data=(AS/'originals'/src['name']).read_bytes()
    check(hashlib.sha256(data).hexdigest()==src['sha256'],'原稿发生变化，须重新核准')
    return src,data

def verify(data):
    with pdf.open(stream=data,filetype='pdf') as doc:
        check(len(doc)==2,'折页页数错误')
        oi=int(doc.xref_get_key(doc.pdf_catalog(),'OutputIntents')[1][1:].split()[0])
        profile=int(doc.xref_get_key(oi,'DestOutputProfile')[1].split()[0])
        check(doc.xref_get_key(oi,'OutputConditionIdentifier')[1]=='FOGRA39' and doc.xref_get_key(profile,'N')[1]=='4','须使用原件的 FOGRA39 四色输出条件')
        check(doc.xref_stream(profile)[16:20]==b'CMYK','原件须嵌入 CMYK 输出配置')
        for p in doc:
            check(abs(p.trimbox.width/MM-297)<.02 and abs(p.trimbox.height/MM-210)<.02,'原件成品尺寸错误')
            check(all(abs(abs(a-b)/MM-3)<.02 for a,b in zip(p.trimbox,p.bleedbox)),'原件出血错误')
            check(not re.search(rb'\s(?:rg|RG)\b',p.read_contents()) and not p.get_images() and not p.get_xobjects(),'不接受替换图像或 RGB 绘图')
            check(all(doc.extract_font(f[0])[-1] for f in p.get_fonts()),'原件未嵌入字体')


def instructions(src):
    return (src['source_file']+'\n使用 HAP 13 官方印刷原件，按 FOGRA39 CMYK 四色输出，原比例 100%，禁用自动适纸。\n'
            '以 TrimBox 为准，展开净尺寸 297 × 210 mm，四边出血各 3 mm。保留原有裁切标记和嵌入字体或转曲。\n'
            '第 1 页为外面，第 2 页为内面。交印前确认纸张、试折方向、打样及封底官网码。\n')

def export_fold(raw,c,binding,out):
    src,data=master(c['series']);verify(data)
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        temp=Path(td)
        (temp/src['source_file']).write_bytes(data)
        text=instructions(src)
        (temp/'色彩与交付说明.txt').write_text('PNG、HTML 为 RGB 审阅图，确认后仅交印核验过的 CMYK PDF。\n'+text,encoding='utf8')
        html=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:3% auto;width:92%;max-width:1000px;font:16px/1.8 sans-serif;color:#082C5E;overflow-wrap:anywhere}img{width:100%}h1{font-size:23px}a{color:inherit}</style>',f'<title>{src["source_file"]}</title><h1>{src["source_file"]}</h1><a href="{src["source_file"]}">打开官方 CMYK 印刷原件</a><p>下图为 RGB 成品预览。保留原文件，不重排。</p><p>'+text.replace('\n','<br>')+'</p>']
        html[1]=html[1].replace('下图为 RGB 成品预览。保留原文件，不重排。','CMYK 印刷模拟 · FOGRA39 · 屏幕显示为 RGB。')
        pages=[];audits=[]
        with pdf.open(stream=data,filetype='pdf') as doc:
            for j,p in enumerate(doc,1):
                pix=p.get_pixmap(matrix=pdf.Matrix(2.7,2.7),clip=p.trimbox)
                hits=[v.text for v in zxingcpp.read_barcodes(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))]
                check(hits==(['https://www.mingdao.com'] if j==1 else []),'官方封底码读取不符')
                png=pix.tobytes('png');(temp/f'{j}.png').write_bytes(png)
                name='外面' if j==1 else '内面'
                fonts='保留嵌入字体' if p.get_fonts() else '原件已转曲'
                entry=dict(face=name,font=fonts,origins=[dict(text=name+'整页原件',source=src['source_file'])])
                if hits:entry.update(decoded=hits[0])
                pages.append(entry)
                audits.append(dict(内容=name+'逐字节保留',元素='沿用核准 PDF 全部图文',配色='FOGRA39 四色印刷原件',网格='展开 297 × 210 mm，出血 3 mm',字体=fonts,标志='原件不改',图标='原件不改'))
                html.append(f'<h2>{name} · {fonts}</h2><img alt="{name}" src="data:image/png;base64,'+base64.b64encode(png).decode()+'">')
        meta=dict(binding,version=BR['version'],kind='fold',series=c['series'],source=src,trim_mm=[297,210],bleed_mm=3,
            pages=pages,method='官方印刷原件原样复用',output_intent='FOGRA39',screen_output=dict(color_space='RGB'),
            pdf_output=dict(file=src['source_file'],scale='1:1',enlarge_percent=100,trim_mm=[297,210],bleed_mm=3,color_space='FOGRA39 CMYK 输出条件',sha256=src['sha256']),
            preflight=dict(pages=audits,status='原件指纹、成品框、出血、字体、输出条件及二维码已核对'),pending=['按供应商模板试折、打样、实扫'])
        for f,obj in [('brief',raw),('audit',meta)]:
            (temp/(f+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
        (temp/'预览.html').write_text(''.join(html)+'<p>SHA-256　'+src['sha256']+'</p></html>',encoding='utf8')
        temp.rename(out)
    print('fold →',out)

def package_original(folder,out,meta):
    src,data=master(meta['series'])
    check((folder/src['source_file']).read_bytes()==data and meta['pdf_output']['sha256']==src['sha256'],'原件不一致，停止交印')
    check(out.suffix.lower()=='.zip','请选择新的 ZIP 路径')
    verify(data)
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr(src['source_file'],data)
        z.writestr('印刷制作说明.txt',instructions(src))
