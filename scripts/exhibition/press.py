"""Check the vector writer's actual PDF instructions and isolate the approved print file."""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
from artwork import PAL,check,pdf,MM

COLORS={tuple(v[1:]) for v in PAL.values()}
def read_inks(stream):
    # Only our vector writer's path operators are supported. Track save/restore
    # so the PDF default (DeviceGray) can never silently paint the page.
    stack=[];current=None;used=set();args=[]
    counts={b'q':0,b'Q':0,b'cm':6,b'k':4,b'm':2,b'l':2,b'c':6,b'h':0,b're':4,b'f':0}
    for token in stream.split():
        if token not in counts:
            check(re.fullmatch(rb'-?(?:\d+\.?\d*|\.\d+)',token),'出现非 CMYK 色彩或非模板绘制指令，禁止交付')
            args.append(token)
            continue
        check(len(args)==counts[token],'PDF 绘制参数有误')
        if token==b'k':
            raw=[float(a)*100 for a in args]
            current=tuple(round(a) for a in raw)
            check(current in COLORS and all(abs(a-b)<1e-6 for a,b in zip(raw,current)),'PDF 分色不在官方色表内')
        elif token==b'q':stack.append(current)
        elif token==b'Q':
            check(stack,'PDF 图形状态不完整')
            current=stack.pop()
        elif token==b'f':
            check(current is not None,'绘图时未指定 CMYK')
            used.add(current)
        args=[]
    check(used and not stack and not args,'PDF 为空或绘图状态未闭合')
    return [list(v) for v in sorted(used)]

def inspect_page(p):
    check(not p.get_images() and not p.get_xobjects() and not p.get_fonts() and not p.first_annot and not p.first_widget,'只接受本模板的 CMYK 转曲矢量页')
    return read_inks(p.read_contents())

def swatch(v):
    return ' '.join(f'{key}{n}' for key,n in zip('CMYK',v))

def record(temp,meta,target):
    spec=meta['pdf_output']
    spec.update(color_space='DeviceCMYK',sha256=hashlib.sha256(target.read_bytes()).hexdigest())
    meta['screen_output']=dict(color_space='RGB',formats=['HTML','SVG','PNG'],press_png='CMYK PDF 的 RGB 模拟，禁止送印')
    instructions=['内部审阅用 RGB。HTML、SVG、PNG 和印刷模拟图均不可交付印刷。',
                  '审核通过后仅交付经复检的 CMYK 矢量 PDF 及制作说明。',
                  '文件　'+target.name,production(meta)]
    (temp/'色彩与交付说明.txt').write_text('\n'.join(instructions)+'\n',encoding='utf8')

def production(meta):
    s=meta['pdf_output'];w,h=meta['trim_mm']
    rows=[f"成品　{w} × {h} mm，单边出血 {meta['bleed_mm']} mm，成品 {meta['dpi']} dpi。",
          f"PDF　CMYK 转曲矢量，比例 {s['scale']}，按 {s['enlarge_percent']}% 输出，禁用自动适纸。",
          f"文件净尺寸　{s['trim_mm'][0]} × {s['trim_mm'][1]} mm，文件单边出血 {s['bleed_mm']} mm。如需在文件尺寸光栅化，使用 {s['raster_dpi_at_pdf_size']} dpi。",
          '印刷条件　'+meta.get('output_intent','按实际材料及设备与供应商核对')+'。保留四色数值，批量印制前须打样核色。']
    for i,r in enumerate(meta['pages'],1):
        rows.append(f"第 {i} 面　"+'，'.join(swatch(v) for v in r['cmyk_percent']))
    return '\n'.join(rows)

def package(folder,out):
    meta=json.loads((folder/'audit.json').read_text('utf8'));spec=meta['pdf_output']
    if meta['kind']=='fold':
        from originals import package_original
        return package_original(folder,out,meta)
    check(spec.get('color_space')=='DeviceCMYK','交印文件必须声明并实测为 CMYK')
    scale=spec['enlarge_percent']/100
    check(scale==1 and spec['scale']=='1:1' and spec['file']=='proof-CMYK.pdf','当前模板仅交付原比例文件')
    data=(folder/spec['file']).read_bytes()
    check(hashlib.sha256(data).hexdigest()==spec['sha256'],'PDF 已变更，须重新生成并复核')
    with pdf.open(stream=data,filetype='pdf') as doc:
        check(len(doc)==len(meta['pages'])>0,'页数不符')
        for x in range(1,doc.xref_length()):
            obj=doc.xref_object(x)
            check(not re.search(r'/(?:DeviceRGB|CalRGB|DefaultCMYK|DefaultRGB|ICCBased)\b',obj),'印刷文件含 RGB 或非模板色彩空间')
        if meta['kind']=='advert':
            oi=int(doc.xref_get_key(doc.pdf_catalog(),'OutputIntents')[1][1:].split()[0])
            pf=int(doc.xref_get_key(oi,'DestOutputProfile')[1].split()[0])
            check(doc.xref_get_key(oi,'OutputConditionIdentifier')[1]=='FOGRA39' and doc.xref_get_key(pf,'N')[1]=='4' and doc.xref_stream(pf)[16:20]==b'CMYK','会刊须保留 FOGRA39 四色输出条件')
        for p,r in zip(doc,meta['pages']):
            check(inspect_page(p)==r['cmyk_percent'],'页面分色与校样不同')
            for rect,extra in [(p.trimbox,0),(p.bleedbox,meta['bleed_mm']),(p.mediabox,meta['bleed_mm'])]:
                check(all(abs(a*scale/MM-b-2*extra)<.02 for a,b in zip((rect.width,rect.height),meta['trim_mm'])),'尺寸或缩尺错误')
            check(all(abs(abs(x-y)*scale/MM-meta['bleed_mm'])<.02 for x,y in zip(p.trimbox,p.bleedbox)),'出血不符')
    name=meta['content_review']['主题']+'-'+ '×'.join(map(str,meta['trim_mm']))+'mm-CMYK-'+str(spec['enlarge_percent'])+'%.pdf'
    check(out.suffix.lower()=='.zip','请选择新的 ZIP 路径')
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr(name,data)
        z.writestr('印刷制作说明.txt',name+'\n'+production(meta)+'\n')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='仅为已经审定且核实生产条件的单件生成印刷包，不发送文件')
    ap.add_argument('folder',type=Path);ap.add_argument('output',type=Path)
    a=ap.parse_args();package(a.folder,a.output)
