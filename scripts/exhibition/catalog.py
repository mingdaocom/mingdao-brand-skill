"""A02 single-page journal advertisement."""
from grid import Sheet,snap,headline,N,W,K
from artwork import BR

def center(p,text,y,size,bold=False,color=K):
    p.T(text,p.px/2,y,size,color,bold,'center',p.space)

def advert(c):
    p=Sheet(c)
    partner=c['series']=='partner'
    dark=c['background']==N
    if dark:p.R(0,0,p.px,p.py,N,'base')
    p.L((p.px-p.g['logo_px'])/2,snap(.20*p.py),dark)
    color=W if dark else K
    title_y=snap(.34*p.py)
    center(p,'交付更快，也交付得更远' if partner else 'AI 时代的超级应用平台',title_y,82,True,color)
    sub=BR['partner']['sub'] if partner else ['让 AI 写的软件，跑在安全可靠的底座上。']
    for i,s in enumerate(sub):center(p,s,title_y+82+48+54*i,38,color=color)
    y=snap(.808*p.py)
    if not dark:p.R(0,y,p.px,p.py-y,N,'ad-footer')
    mid=snap((p.py+y)/2)
    p.T('www.mingdao.com',p.m,mid-56 if partner else mid-19,38,W,True)
    if partner:p.T('明道云伙伴计划',p.m,mid+8,26,W)
    p.qr((p.px-p.m-160)*p.u,(mid-80)*p.u,160*p.u)
    return [p]
