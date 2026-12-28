"""Generate a proof package from a brief. No network or publishing."""
import argparse, re, sys, tempfile
from urllib.parse import urlsplit,unquote
import posixpath
from artwork import *
import layouts, brand, press
# size, sample bleed, proof DPI, scanning distance in mm
D={
 'board':([2000,2400],0,300,1000),
 'backdrop':([2000,2400],30,72,1000),
 'rollup':([800,2000],0,150,1000),
 'advert':([210,297],3,300,200),
 'fold':([297,210],3,300,200),
 'counter':([1200,1000],0,150,1000),
 'interaction':([210,297],3,300,1000),
 'table':([148,210],3,300,450),
 'fascia':([3000,300],0,100,1000)}
from proof import proof
def destination(url):
    """Compare only normalized routes. Leave the actual data and signed query intact."""
    check(isinstance(url,str) and all(ch.isprintable() and not ch.isspace() for ch in url)
          and chr(92) not in url,'请使用已确认的 HTTPS 活动登记地址')
    u=urlsplit(url)
    check(u.scheme=='https' and u.hostname and '@' not in u.netloc and '%' not in u.netloc
          and u.port!=0,'请核对活动地址的协议、主机和端口')
    host=u.hostname.encode('idna').decode('ascii').casefold().rstrip('.')
    check(host and '..' not in host,'活动地址主机名有误')
    path=unquote(u.path,errors='strict')
    path=posixpath.normpath('/'+path.lstrip('/')).rstrip('/').casefold()
    return host.removeprefix('www.'),path

def normalize(raw,base):
    k=raw['kind'];check(k in D,'仅支持竖版产品展板或背景板、易拉宝、单面会刊广告、官方产品三折页和配套小物料')
    size,bleed,dpi,dist=D[k]
    opts={'interaction':'registration_url','board':'obstruction','backdrop':'obstruction','rollup':'clamp adapted_from','fascia':'booth'}
    allowed=set(('kind size bleed '+opts.get(k,'')).split())
    if k in ('board','backdrop','rollup','counter','table','advert','fold'):allowed.add('series')
    if k in ('board','backdrop','rollup'):
        allowed.add('background')
        check(raw.get('background')=='navy','请确认墨蓝样板。其他已确认颜色走主库相应模板')
    if k=='advert':
        allowed.add('background')
    if k=='rollup':
        allowed.add('show_qr')
        check(raw.get('show_qr',False) is False,'易拉宝统一不放二维码，需要扫码时选用桌牌或贴面')
    allowed.add('source_han')
    if k not in ('fold','advert'):allowed.update(['dpi','avoid','source_han'])
    if k in ('counter','table','interaction'): allowed.add('distance')
    check(not set(raw)-allowed,'原稿没有这些字段，请回到核准物料：'+str(sorted(set(raw)-allowed)))
    c=dict(size=size,bleed=bleed,dpi=dpi,distance=dist,url=BR['url'])
    c.update(raw)
    if 'series' in allowed:
        check(c.setdefault('series','product') in ('product','partner'),'请选择 product 或 partner')
        if c['series']=='partner': c['url']=BR['partner']['url']
    w,h=c['size']
    limit=4800
    check(50<=w<=limit and 50<=h<=limit and 0<=c['bleed']<=100 and 50<=c['dpi']<=2400 and c['distance']>0,'尺寸、出血、距离或精度超限')
    if k in ('board','backdrop'):
        check(c['series']=='product','国内展板只做面向直客的产品主题')
        check(w==2000 and h in (2300,2400,3000),'国内展板仅支持 2000 × 2300、2400 或 3000 mm 竖版')
    if k=='fold':
        check(c['series']=='product','公开版仅提供官方产品三折页原件')
        check(c['size']==size and c['bleed']==3,'直接使用官方产品三折页，净尺寸与出血不可修改')
    if k=='advert':
        check(c.setdefault('background','navy') in ('white','navy'),'会刊广告只接受白底或品牌墨蓝')
        check(c['size'] in ([210,297],[210,285]),'会刊限竖版 A4 或 210×285 mm')
        check(c['bleed'] in (0,3),'需要印厂确认的 0 或 3 mm 出血')
    if k=='rollup' and c['size']!=[800,2000]:
        check(c.get('adapted_from')==[800,2000] and 700<=w<=950 and 1800<=h<=2200,'请先用 800×2000 mm 标准样板，特殊尺寸另存后再适配')
    if k in ('board','backdrop'):check('size' in raw,'缺少实际尺寸')
    if k=='backdrop':check(c['dpi']==72 and c['bleed']==30,'背景墙要求 72 dpi、四边出血 30 mm')
    if k=='board':check(c['dpi']==300 and (c['bleed']==0 or 3<=c['bleed']<=5),'展板 300 dpi，默认零出血，裱框 3–5 mm')
    if k=='fold':c['url']='https://www.mingdao.com'
    if k in ('board','backdrop'):check(0<=c.get('obstruction',0)<h,'遮挡高度超出成品')
    check('source_han' not in raw or isinstance(raw['source_han'],bool),'请传入布尔值')
    if k=='fascia':check(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 .-]{0,16}',c.get('booth','')),'缺展位号')
    if k=='counter':check(c['size'] in ([800,900],[980,700],[1200,1000]),'请按 A、B1、B2 选择贴面')
    if k=='interaction':
        check(c['size']==size,'互动桌牌为 A4 竖版')
        c['url']=raw.get('registration_url')
        if 'registration_url' in raw:
            u=c['url']
            check(destination(u) not in {destination(BR['url']),destination(BR['partner']['url'])},
                  '官网首页和产品介绍页不能用作活动登记页，含参数或片段的地址也不例外')
        else:
            check(c['distance']<=1000,'此贴码位按 1 米设计，请核对距离')
    if k=='interaction':check(c['dpi']==300,'互动桌牌为 300 dpi')
    if k=='table':check(.55<=w/h<=.86,'桌牌按竖向可见面制作')
    for x,y,a,b in c.get('avoid',[]):
        check(0<=x<x+a<=w and 0<=y<y+b<=h,'检查遮挡区坐标')
    c['denominator']=1
    return c

def build(raw,base,out):
    check(not out.exists(),'请为新版本指定未使用的输出目录')
    c=normalize(raw,base);kind=c['kind'];binding=brand.bind(c)
    if kind=='fold':
        from originals import export_fold
        return export_fold(raw,c,binding,out)
    pages=getattr(layouts,kind,layouts.small)(c)
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp);doc=pdf.open()
        rpt=[p.write(temp,j,doc) for j,p in enumerate(pages,1)]
        factor=c['denominator']
        target=temp/'proof-CMYK.pdf'
        if kind=='advert':
            with pdf.open(AS/'originals'/json.loads((AS/'sources.json').read_text())['product']['name']) as original:
                cat=original.pdf_catalog()
                oi=int(original.xref_get_key(cat,'OutputIntents')[1][1:].split()[0])
                pf=int(original.xref_get_key(oi,'DestOutputProfile')[1].split()[0])
                x=doc.get_new_xref();doc.update_object(x,'<< /N 4 >>');doc.update_stream(x,original.xref_stream(pf))
                y=doc.get_new_xref();doc.update_object(y,f'<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (FOGRA39) /DestOutputProfile {x} 0 R >>')
                doc.xref_set_key(doc.pdf_catalog(),'OutputIntents',f'[{y} 0 R]')
        doc.save(str(target),garbage=4,deflate=True)
        doc.close()
        with pdf.open(target) as actual:
            for i,p in enumerate(actual):
                a=pages[i];b=a.b
                check(not p.get_fonts() and not p.get_text().strip(),'未转曲')
                for frame,extra in [(p.trimbox,0),(p.bleedbox,b),(p.mediabox,b)]:
                    check(max(abs(frame.width*factor/MM-a.w-2*extra),abs(frame.height*factor/MM-a.h-2*extra))<.02,'按输出比例还原后成品或出血框不符')
                check(all(abs(abs(v-u)*factor/MM-b)<.02 for v,u in zip(p.trimbox,p.bleedbox)),'四边出血不符')
                rpt[i]['cmyk_percent']=press.inspect_page(p)
                expected=sorted({tuple(PAL[col][1:]) for col,op in a.ops})
                check(rpt[i]['cmyk_percent']==[list(v) for v in expected],'实测分色与画面记录不符')
                for x,y,l,_ in a.qrs:
                    clip=pdf.Rect(*[v*MM for v in [x+b,y+b,x+b+l,y+b+l]])
                    s=770/l/MM
                    pix=p.get_pixmap(matrix=pdf.Matrix(s,s),clip=clip)
                    hit=zxingcpp.read_barcode(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
                    check(hit and hit.text==c['url'],'二维码回读不符')
                    rpt[i]['decoded']=hit.text
                    rpt[i]['white_margin_mm']=round(12*l/206,3)
                z=1800*factor/max(a.w,a.h)/MM
                from simulation import render
                pix=render(actual,i,z)
                pix.save(str(temp/f'{i+1}-press.png'))
        notes=['尺寸与出血需搭建商或印厂确认。CMYK 为参考分色，须打样核色。']
        if any(a.qrs for a in pages): notes+=['二维码仅做文件回读，需核对落地页并按实际距离扫码。']
        if kind in ('board','backdrop','rollup'):notes+=['核实立柱、遮挡、夹持与安装模板。']
        meta=dict(version=BR['version'],kind=kind,trim_mm=c['size'],bleed_mm=c['bleed'],dpi=c['dpi'],avoid=c.get('avoid',[]),pages=rpt,checks='成品框、出血框、转曲、CMYK、内容边界及有码页解码通过',pending=notes)
        meta.update(binding)
        meta['pdf_output']=dict(file=target.name,scale=f'1:{factor}',enlarge_percent=100*factor,
            trim_mm=[v/factor for v in c['size']],bleed_mm=c['bleed']/factor,output_dpi=c['dpi'],
            raster_dpi_at_pdf_size=c['dpi']*factor)
        if kind=='advert':meta.update(output_intent='FOGRA39',background=rgb(c['background']))
        if kind=='interaction':
            meta['registration']='已按输入生成并回读' if c['url'] else '预留贴码位，未提供活动地址'
            meta['sticker_mm']=[34.25,88,141.5,141.5]
            if not c['url']:notes.append('无活动码，使用前须贴码并实扫。')
        if rpt[0]['logos']:meta['logo_width_mm']=rpt[0]['logos'][0]['width_mm']
        if 'series' in c:
            meta['series']=c['series']
        if kind in ('rollup','board','backdrop'):
            meta['source']=json.loads((AS/'sources.json').read_text('utf8'))['exhibition']
            meta['method']='共用展览主视觉，满版墨蓝、左上反白组合标、第二行反转'
            meta['background']='#'+BR['palette']['navy'][0]
        if kind=='rollup':
            meta['template_mm']=[800,2000]
            meta['show_qr']=False
            meta['method']+='，不放二维码及引导语'+('，右上计划名' if c['series']=='partner' else '')
        for file,data in [('brief',raw),('audit',meta)]:
            (temp/(file+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
        if any(a.blocks or a.folds for a in pages):
            from PIL import ImageDraw
            for i,a in enumerate(pages,1):
                im=Image.open(temp/f'{i}-press.png').convert('RGBA')
                draw=ImageDraw.Draw(im)
                sx,sy=im.width/a.w,im.height/a.h
                for x,y,w,h in a.blocks:
                    draw.rectangle((x*sx,y*sy,(x+w)*sx,min((y+h)*sy,im.height-1)),fill='#4E535C',outline='#C1C7CF',width=5)
                for x in a.folds:
                    for y in range(0,im.height,25):
                        draw.line((x*sx,y,x*sx,y+15),fill='#1677FF',width=3)
                im.save(temp/f'{i}-guide.png')
        press.record(temp,meta,target)
        proof(temp,meta,c)
        temp.rename(out)
    print(kind,'→',out)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('brief',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--source-han',action='store_true',help='强制使用主库 NotoSansSC-VF.ttf 动态实例化 400/700 备用字体')
    args=cli.parse_args()
    try:
        raw=json.loads(args.brief.read_text('utf-8-sig'))
        if args.source_han:raw['source_han']=True
        build(raw,args.brief.parent,args.out)
    except (ValueError,KeyError,TypeError,OSError) as e:sys.exit('未交付，请核对输入：'+str(e))
