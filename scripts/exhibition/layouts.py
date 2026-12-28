from grid import *
def content(p):
    return BR['partner'] if p.c.get('series')=='partner' else BR
def stage(c,roll=False):
    p=Sheet(c);w,h,u=p.px,p.py,p.u
    p.R(0,0,w,h,N,'base')
    if roll:
        floor=c.get('clamp',100)
        check(100<=floor<=.085*p.h,'底部至少保留 100 mm 收卷区')
    else:floor=c.get('obstruction',0 if p.blocks else min(1000,.415*p.h))
    if floor:p.blocks=[*p.blocks,[0,p.h-floor,p.w,floor]]
    # A local obstacle is checked against each printed object in Page.box.
    # Only a full-width obstacle can reduce the entire usable height.
    bottom=min([h]+[r[1]/u for r in p.blocks if r[2]>=p.w-.01])
    top=128 if roll else max(32,snap(min(p.m,h*.08)))
    logo_h=p.L(p.m,top)
    a=content(p);lines=a['headline'];partner='label' in a
    if partner:
        check(roll,'展板只做产品主题')
        label=snap(w*.035,2)
        p.T(a['label'],w-p.m,top+snap((logo_h-label)/2,2),label,W,False,'right',p.space-p.g['logo_px']-32)
    pad=8 if w<800 else 16
    z=headline(lines,w,p.space)
    body=snap(z*(.42 if partner else .46),2)
    while any(p.faces[0].width(s)*body>p.space for s in a['sub']):body-=2
    check(body>=.7*z*.5,'副标题需精简')
    gap=32 if partner else max(8,snap(z*.22))
    after=max(16,snap(z*.38))
    linegap=16 if roll else 8  # Two grid units on the 800 px roll-up canvas.
    total=2*z+gap+2*pad+after+2*body+linegap
    start=top+logo_h
    y=snap(h*.36-total/2) if roll else max(up(start+8),snap((bottom+start-total)/2))
    check(y>=start+8-.01 and y+total<=bottom-.01,'请核实现场可见高度与遮挡')
    p.T(lines[0],w/2,y,z,W,True,'center',p.space)
    y+=z+gap
    box=up(p.faces[1].width(lines[1])*z*1.08+pad*2)
    check(box<=p.space,'反转标题超过可用宽度')
    p.R((w-box)/2,y,box,z+2*pad,W,'reverse')
    p.T(lines[1],w/2,y+pad,z,N,True,'center')
    y+=z+2*pad+after
    for j,s in enumerate(a['sub']):p.T(s,w/2,y+j*(body+linegap),body,W,False,'center',p.space)
    check(z*u*72/25.4>=50,'标题低于 50 pt')
    return [p]
board=backdrop=stage
def rollup(c):return stage(c,True)

def small(c):
    p=Sheet(c);w,h=p.px,p.py;k=c['kind'];u=p.u
    if k=='fascia':
        check(6<=w/h<=14,'楣板比例需重新核对')
        p.L(p.m,snap((h-p.g["logo_px"]*86/499.99)/2),False)
        p.T(c['booth'],w-p.m,snap((h-32)/2),32,N,True,'right',392)
        return [p]
    p.R(0,0,w,h,N,'base')
    if k=='counter' and p.w==980:
        p.centered_logo(240)
        p.T(content(p).get('label','AI 时代的超级应用平台'),w/2,320,56,W,True,'center',p.space)
    elif k=='counter' and w>=h:
        p.centered_logo(176)
        partner=c.get('series')=='partner'
        line='明道云官网' if partner else 'HAP 13.0 产品介绍'
        x=(w-141.5/u-32-p.faces[0].width(line)*40)/2
        p.qr(x*u,392*u)
        for i,s in enumerate(['扫码访问' if partner else '扫码查看',line]):p.T(s,x+141.5/u+32,400+64*i,40,W)
    else:
        p.centered_logo(snap(h*.16))
        side=141.5 if k=='counter' else p.w*.54
        y=snap((h-side/u)/2)
        p.qr((p.w-side)/2,y*u,side)
        p.T(content(p)['cta'],w/2,y+side/u+48,40 if k=='counter' else 32,W,False,'center',p.space)
    return [p]

def interaction(c):
    p=Sheet(c);p.R(0,0,p.px,p.py,N,'base')
    p.centered_logo(96)
    p.T('扫码',420,208,72,W,True,'center')
    if c['url']:p.qr(34.25,88,141.5)
    else:
        p.box(34.25,88,141.5,141.5,'预留贴码位')
        p.qr_background(34.25,88,141.5)

    return [p]

from catalog import advert
