"""Millimetres, top-left origin. Share one geometry between editable SVG and outlined PDF."""
from pathlib import Path
import xml.etree.ElementTree as ET
from html import escape
from functools import lru_cache
import hashlib, json, os, tempfile
import pymupdf as pdf
from fontTools.ttLib import TTFont, TTCollection
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from PIL import Image
import qrcode, zxingcpp

ROOT=Path(__file__).resolve().parents[2]
AS=ROOT/'assets'/'exhibition'
COMMON_ASSETS=ROOT/'assets'/'common'
LOGOS_DIR=COMMON_ASSETS/'logos'
SUBPRODUCT_LOGOS_DIR=LOGOS_DIR/'子产品 logo'
NOTO_SC_VF=COMMON_ASSETS/'fonts'/'nocoly'/'NotoSansSC-VF.ttf'
BR=json.loads((AS/'hap13.json').read_text('utf8'))
PAL=BR['palette']
N,W,K,G='navy','white','ink','gray'
MM=72/25.4
def check(test,msg):
    if not test: raise ValueError(msg)
def fmt(x):
    return ('%.6f'%x).rstrip('0').rstrip('.') or '0'
def nums(*args): return ' '.join(map(fmt,args))
def rgb(c): return '#'+PAL[c][0]
def overlap(a,b):
    return min(a[2],b[2])-max(a[0],b[0])>.01 and min(a[3],b[3])-max(a[1],b[1])>.01

class Pen(BasePen):
    def __init__(self,gs=None):
        super().__init__(gs)
        self.ops=[]
    def _moveTo(self,p): self.ops.append(nums(*p)+' m')
    def _lineTo(self,p): self.ops.append(nums(*p)+' l')
    def _curveToOne(self,a,b,c): self.ops.append(nums(*a,*b,*c)+' c')
    def _closePath(self): self.ops.append('h')

class Face:
    def __init__(self,font):
        self.font=font
        self.cm=font.getBestCmap()
        self.gs=font.getGlyphSet()
        self.em=font['head'].unitsPerEm
    @lru_cache(None)
    def glyph(self,ch):
        check(ord(ch) in self.cm,'缺字，请替换或提供可用字体：'+ch)
        g=self.gs[self.cm[ord(ch)]]
        pen=Pen(self.gs)
        g.draw(pen)
        return g.width,' '.join(pen.ops)
    def width(self,s): return sum(self.glyph(c)[0] for c in s)/self.em

def pingfang_path():
    cands=[
        Path('/System/Library/Fonts/PingFang.ttc'),
        Path('/System/Library/Fonts/Supplemental/PingFang.ttc'),
    ]
    assets_v2=Path('/System/Library/AssetsV2')
    if assets_v2.is_dir():
        cands.extend(sorted(assets_v2.glob('com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc'),reverse=True))
    for path in cands:
        if not path.is_file(): continue
        try: fs={f['name'].getDebugName(6):f for f in TTCollection(path,lazy=True).fonts}
        except Exception: continue
        if all('PingFangSC-'+s in fs for s in ['Regular','Semibold']):
            return path,fs
    return None,None

def _file_sha256_prefix(path, n=12):
    h=hashlib.sha256()
    with path.open('rb') as fp:
        for chunk in iter(lambda: fp.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()[:n]

def noto_sc_face(weight):
    check(NOTO_SC_VF.is_file(),'缺少主库备用字体：'+str(NOTO_SC_VF))
    tag=_file_sha256_prefix(NOTO_SC_VF,12)
    cache_dir=Path(tempfile.gettempdir())/'mingdao-exhibition-fonts'
    cache_dir.mkdir(parents=True,exist_ok=True)
    cached=cache_dir/f'NotoSansSC-{tag}-w{weight}.ttf'
    if not cached.is_file():
        vf=TTFont(NOTO_SC_VF)
        inst=instancer.instantiateVariableFont(vf,{'wght':weight},inplace=False)
        fd,tmp_name=tempfile.mkstemp(prefix=f'NotoSansSC-{tag}-w{weight}-',suffix='.ttf',dir=cache_dir)
        os.close(fd)
        tmp_path=Path(tmp_name)
        try:
            inst.save(str(tmp_path))
            os.replace(tmp_path,cached)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise
    return Face(TTFont(cached,lazy=True))

@lru_cache(None)
def faces(source):
    path,fs=pingfang_path()
    if not source and fs is not None:
        return 'PingFang SC',[Face(fs['PingFangSC-'+s]) for s in ['Regular','Semibold']]
    if source and fs is not None:print('复测指定使用主库备用字体 Noto Sans CJK SC（由 NotoSansSC-VF.ttf 动态实例化 400/700，与 Source Han Sans CN 同源）。')
    else:print('当前环境未安装“苹方 PingFang SC”，生成效果可能与品牌首选规范存在差异。本次将自动使用主库备用字体“Noto Sans CJK SC”（由 NotoSansSC-VF.ttf 动态实例化 400/700，与 Source Han Sans CN 同源），以保证字重、换行和版式稳定。')
    return 'Noto Sans CJK SC',[noto_sc_face(400),noto_sc_face(700)]

class Page:
    def __init__(self,c):
        self.c=c
        self.w,self.h=c['size']
        self.b=c['bleed']
        self.family,self.faces=faces(c.get('source_han',False))
        self.boxes=[]; self.svg=[]; self.ops=[]; self.qrs=[]; self.sizes=set()
        self.blocks=c.get('avoid',[])
        self.folds=[]
        self.rect(0,0,self.w,self.h,W)
    def box(self,x,y,w,h,tag):
        a=[x,y,x+w,y+h]
        check(min(x,y)>=-.01 and x+w<=self.w+.01 and y+h<=self.h+.01,'超出成品框：'+tag)
        for xx,yy,ww,hh in self.blocks:
            check(not overlap(a,[xx,yy,xx+ww,yy+hh]),'遮挡区冲突：'+tag+'，请调整留白或更换版式')
        for x0 in self.folds:
            check(not (x<x0+4 and x+w>x0-4),'折线安全距离不足：'+tag)
        for b,label in self.boxes:
            check(not overlap(a,b),'内容重叠：'+tag+' / '+label)
        self.boxes.append((a,tag))
    def rect(self,x,y,w,h,c):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{rgb(c)}"/>')
        b=self.b
        l=-b if x==0 else x
        t=-b if y==0 else y
        r=x+w+(b if abs(x+w-self.w)<.001 else 0)
        d=y+h+(b if abs(y+h-self.h)<.001 else 0)
        self.ops.append((c,nums(l,t,r-l,d-t)+' re f'))
    def text(self,s,x,y,size,col=K,bold=False,width=None,align='left',limit=.88):
        check(isinstance(s,str) and s.strip() and s.isprintable(),'文字为空或含控制字符')
        f=self.faces[int(bold)]
        length=f.width(s)
        z=min(size,width/length) if width else size
        check(z>=size*limit,f'文案过长，请缩短或分行：{s}')
        self.sizes.add(round(z,3))
        w=z*length
        x-={'left':0,'center':.5,'right':1}[align]*w
        self.box(x,y,w,z,s)
        base=y+z*.868
        weight=(600 if self.family=='PingFang SC' else 700) if bold else 400
        self.svg.append(f'<text x="{x}" y="{base}" font-family="{self.family}" font-weight="{weight}" font-size="{z}" fill="{rgb(col)}">{escape(s)}</text>')
        a=z/f.em
        paths=['q '+nums(a,0,0,-a,x,base)+' cm']
        for ch in s:
            adv,d=f.glyph(ch)
            if d: paths.append(d+' f')
            paths.append('1 0 0 1 '+fmt(adv)+' 0 cm')
        self.ops.append((col,'\n'.join(paths)+'\nQ'))
        return w
    def logo(self,x,y,w,dark=False,company=False):
        src=SUBPRODUCT_LOGOS_DIR/('明道云&HAP'+('_dark' if dark else '')+'.svg')
        if company:src=LOGOS_DIR/'mingdao.svg'
        tree=ET.parse(src)
        vw,vh=map(float,tree.getroot().get('viewBox').split()[2:])
        sc=w/vw; h=vh*sc
        check(w>=20,'组合 Logo 不能小于 20 mm')
        self.box(x-h/4,y-h/4,w+h/2,h*1.5,'Logo 安全区')
        self.svg.append(f'<g transform="translate({x} {y}) scale({sc})">')
        for e in tree.iter():
            kind=e.tag.split('}')[-1]
            if kind not in ['rect','path']: continue
            col=W if dark or e.get('class')=='cls-2' else ('blue' if e.get('class') else 'black')
            if company:col=N
            d=e.get('d')
            if kind=='rect':
                l,t,a,b,r=(float(e.get(k,0)) for k in ['x','y','width','height','rx'])
                d=f'M{l+r} {t}h{a-2*r}a{r} {r} 0 0 1 {r} {r}v{b-2*r}a{r} {r} 0 0 1 {-r} {r}h{2*r-a}a{r} {r} 0 0 1 {-r} {-r}v{2*r-b}a{r} {r} 0 0 1 {r} {-r}Z' if r else f'M{l} {t}h{a}v{b}h{-a}Z'
            self.svg.append(f'<path d="{d}" fill="{rgb(col)}"/>')
            pen=Pen();parse_path(d,pen)
            self.ops.append((col,'q '+nums(sc,0,0,sc,x,y)+' cm '+' '.join(pen.ops)+' f Q'))
        self.svg.append('</g>')
        return h
    def qr_background(self,x,y,side):
        r=4*self.u
        outline=f'M{x+r} {y}h{side-2*r}a{r} {r} 0 0 1 {r} {r}v{side-2*r}a{r} {r} 0 0 1 {-r} {r}h{2*r-side}a{r} {r} 0 0 1 {-r} {-r}v{2*r-side}a{r} {r} 0 0 1 {r} {-r}Z'
        pen=Pen();parse_path(outline,pen)
        self.svg.append(f'<path fill="#ffffff" d="{outline}"/>')
        self.ops.append((W,' '.join(pen.ops)+' f'))
    def qr(self,x,y,side=141.5):
        c=self.c
        q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=0)
        q.add_data(c['url']);q.make(fit=True)
        matrix=q.get_matrix();n=len(matrix);pad=12*side/206;unit=(side-2*pad)/n
        check(n*unit>=c['distance']/8 and unit*c['dpi']/25.4>=4,'二维码过小，请扩大版面或缩短扫码距离')
        self.box(x,y,side,side,'二维码与静区')
        self.qr_background(x,y,side)
        self.qrs.append((x,y,side,round(n*unit,2)))
        x+=pad;y+=pad
        # One compound path avoids hairline gaps between adjacent modules.
        outlines=[]; commands=[]
        for i,row in enumerate(matrix):
            j=0
            while j<n:
                if not row[j]: j+=1;continue
                k=j
                while j<n and row[j]: j+=1
                outlines.append(f'M{k} {i}h{j-k}v1h{k-j}Z')
                commands.append(f'{k} {i} {j-k} 1 re')
        self.svg.append(f'<path fill="{rgb(K)}" transform="translate({x} {y}) scale({unit})" d="{"".join(outlines)}"/>')
        self.ops.append((K,'q '+nums(unit,0,0,unit,x,y)+' cm '+' '.join(commands)+' f Q'))
    def write(self,folder,i,doc):
        check(len(self.sizes)<=4,'字号超过四档，请精简文字使字号一致')
        w,h,b=self.w,self.h,self.b
        unit=MM/self.c.get('denominator',1)
        mw,mh=(w+2*b)*unit,(h+2*b)*unit
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">'
        (folder/f'{i}.svg').write_text(svg+'\n'.join(self.svg)+'</svg>','utf8')
        for press in [False,True]:
            d=doc if press else pdf.open()
            p=d.new_page(width=mw,height=mh)
            d.xref_set_key(p.xref,"TrimBox","["+nums(b*unit,b*unit,p.mediabox.width-b*unit,p.mediabox.height-b*unit)+"]")
            d.xref_set_key(p.xref,"BleedBox",d.xref_get_key(p.xref,"MediaBox")[1])
            stream=['q '+nums(unit,0,0,-unit,b*unit,mh-b*unit)+' cm']
            for col,op in self.ops:
                if press: color=nums(*(v/100 for v in PAL[col][1:]))+' k'
                else:
                    # The renderer truncates to eight bits. Round normalized RGB upwards
                    # at the sixth decimal to keep each channel at the original integer.
                    color=nums(*(((v*1000000+254)//255)/1000000 for v in bytes.fromhex(PAL[col][0])))+' rg'
                stream.append(color+' '+op)
            stream.append('Q')
            ref=d.get_new_xref();d.update_object(ref,'<<>>')
            d.update_stream(ref,'\n'.join(stream).encode());p.set_contents(ref)
            if not press:
                scale=2100/max(w,h)/unit
                p.get_pixmap(matrix=pdf.Matrix(scale,scale),clip=p.trimbox).save(str(folder/f'{i}.png'))
                d.close()
        return dict(font=self.family,sizes_mm=sorted(self.sizes),folds_mm=self.folds,qr_mm=self.qrs,objects=len(self.boxes))
