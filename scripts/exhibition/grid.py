"""Official design pixels; convert once to the trim box in millimetres."""
from math import floor,ceil
from artwork import Page,check,N,W,K,BR
def snap(x,n=8):return floor(x/n+.5)*n
def up(x):return ceil(x/8)*8
def grid(px):
    columns=12 if px>=800 else 6
    m=max(snap(px*.06),up(max(32,px*.04)))
    cw=floor((px-2*m-(columns-1)*8)/columns/8)*8
    space=(cw+8)*columns-8
    ratio=1/6 if space<1080 else (1/6-(space-1080)/10080 if space<=1920 else 1/8)
    return dict(columns=columns,column_px=cw,margin_px=(px-space)/2,available_px=space,logo_px=snap(space*ratio))
def canvas(c):
    w,h=c['size'];k=c['kind']
    if k=='advert':return 1120
    if k=='table':return round(w*4)
    if k=='interaction':return 840
    if k=='rollup' and w==800 and h==2000:return 800
    if k=='rollup':return w
    if k=='counter':return 1080
    return 375 if w<h else 1080
def headline(lines,width,available):
    def em(s):return sum(1 if '\u4e00'<=ch<='\u9fff' else .6 if ch.isalnum() else .5 for ch in s)
    fit=available/(max(map(em,lines))*1.08)
    check(fit>=.06*width,'标题过长，须拆行或核准精简内容')
    return snap(min(fit,.105*width),2)
def layout_grid(c):
    # Exhibition template-specific logo sizes (not cross-material rules).
    # Do not change references/common/logo.md's shared formula.
    w=canvas(c);g=grid(w)
    g['standard_logo_px']=g['logo_px']
    if c['kind'] in ('board','backdrop','rollup','fascia'):
        g['logo_px']=snap(w*.25) if c['kind']=='rollup' else 208 if c['kind']=='fascia' else (88 if c['size'][1]==3000 else 80)
        g['logo_basis']='按对应参展版面模板固化（不作为跨物料通用标准，不改动 references/common/logo.md）：2.3 / 2.4 米高展板约 21.3%（426.7 mm）、3 米高展板约 23.5%（469.3 mm）、易拉宝约 25%（200 mm）、3 m 楣板约 19%（577.8 mm）。'
    elif c['kind']=='counter' and c['size']==[800,900]:
        g['logo_px']=snap(w*.25)
        g['logo_basis']='按 800 × 900 mm 竖版贴面模板固化（不作为跨物料通用标准，不改动 references/common/logo.md）：反白标按版宽 25% 就近对齐 8 px 网格，实际约 201.5 mm。'
    elif c['kind']=='table':
        # Display signs only. QR including quiet zone occupies 54% of width.
        g['logo_px']=snap(w*.54*.60)
        g['logo_basis']='按 A5 产品与伙伴展示桌牌模板固化（不作为跨物料通用标准，不改动 references/common/logo.md）：顶部组合标约为含静区码宽的 60%，按 8 px 取整，A5 实宽 48 mm。'
    elif c['kind']=='interaction':
        # Match the A5 display signs' logo-to-page ratio on the wider A4.
        g['logo_px']=272
        g['logo_basis']='按 A4 扫码登记桌牌模板固化（不作为跨物料通用标准，不改动 references/common/logo.md）：反白组合标宽 68 mm，与 A5 展示桌牌同为牌宽约 32.4%。'
    elif c['kind']=='advert':
        g['logo_px']=256
        g['logo_basis']='按单面会刊广告模板固化（不作为跨物料通用标准，不改动 references/common/logo.md）：两种净尺寸均宽 210 mm，组合标随背景切换并居中，实宽 48 mm。'
    return g

class Sheet(Page):
    def __init__(self,c):
        super().__init__(c)
        self.px=canvas(c);self.u=self.w/self.px;self.py=self.h/self.u
        self.g=layout_grid(c);self.m=self.g['margin_px'];self.space=self.g['available_px']
        self.logos=[];self.records=[];self.panels=[];self.title_columns=self.g["columns"]
    def R(self,x,y,w,h,color,role):
        check(w>0 and h>0 and min(x,y)>=-.01 and x+w<=self.px+.01 and y+h<=self.py+.01,'色块越界')
        self.panels.append(dict(role=role,box_px=[x,y,w,h],color=color))
        self.rect(x*self.u,y*self.u,w*self.u,h*self.u,color)
    def T(self,s,x,y,z,col=K,strong=False,align='left',width=None):
        check(z>0 and z%2==0,'字号须为 2px 整数倍')
        length=self.faces[int(strong)].width(s)*z
        check(width is None or length<=width+.01,'文字溢出 '+s+' '+str((length,width)))
        self.text(s,x*self.u,y*self.u,z*self.u,col,strong,align=align)
        self.records.append(dict(text=s,box_px=[x-length/2 if align=="center" else x-length if align=="right" else x,y,length,z],size=z,weight=(600 if self.family=='PingFang SC' else 700) if strong else 400,color=col,align=align))
        return length
    def L(self,x,y,dark=True):
        z=self.g['logo_px']
        self.logos.append(dict(x_px=x,y_px=y,width_px=z,width_mm=round(z*self.u,3),dark=dark))
        height=self.logo(x*self.u,y*self.u,z*self.u,dark)/self.u
        self.logos[-1]['height_px']=height
        return height
    def centered_logo(self,y):
        return self.L((self.px-self.g['logo_px'])/2,y)
    def write(self,folder,i,doc):
        r=super().write(folder,i,doc)
        r.update(panels=self.panels,title_columns=self.title_columns,obstacles=self.blocks,grid=self.g,canvas_px=[self.px,round(self.py)],logos=self.logos,typography=self.records)
        return r
