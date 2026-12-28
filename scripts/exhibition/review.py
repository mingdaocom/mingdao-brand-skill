"""Check the exported page against its declared elements and record traceable choices."""
from html import escape
import json,xml.etree.ElementTree as ET
from artwork import AS,check,rgb,N,W,K,BR
from grid import headline

def editorial(c,i,page,pages):
    k=c['kind'];partner=c.get('series')=='partner'
    text=[x['text'] for x in page['origins']]
    a=BR['partner'] if partner else BR
    merged=''.join(a['sub'])
    rows=[]
    for item in page['origins']:
        t=item['text']
        combine=t==merged and k in ('board','backdrop')
        rows.append(dict(原文=' / '.join(a['sub']) if combine else t,处理='合并同句断行' if combine else '保留',画面=t,依据=item['source']))
    refs=json.loads((AS/'provenance.json').read_text())
    selections=[]
    if k in ('board','rollup','backdrop'):
        selections=[(a['cta'],'主墙及易拉宝按已确认的无码版执行'),('行业示例','通用产品宣传不加入行业内容')]
    elif k=='advert':
        # Compare the selected face with all other approved panels, including omissions.
        pool=refs['approved'].get('fold-'+c['series'],{})
        alltext=[''.join(x['text'] for x in p['origins']) for p in pages]
        def norm(s):return ''.join(ch for ch in s if ch.isalnum())
        for t,src in pool.items():
            if norm(t) in norm(alltext[i-1]):continue
            if any(norm(t) in norm(face) for face in alltext):action='移至另一面'
            else:action='未选入'
            rows.append(dict(原文=t,处理=action,画面='—',依据=refs['refs'][src]['title']))
        if k=='advert':
            selections=[('活动联名标志、活动专属联系信息','批准的参考文件仅用于版式')]
    elif k=='interaction':selections=[('产品介绍码和官网码','与活动登记用途不同，不混用')]
    elif not page['qr_mm']:selections=[('扫码入口','按原件仅保留现场识别信息')]
    else:selections=[('活动登记入口','本页为展示入口')]
    rows.extend(dict(原文=t,处理='删除',画面='—',依据=why) for t,why in selections)
    rows.append(dict(原文='尺寸、出血、输出比例及安装条件',处理='移出画布',画面='—',依据='单独列在制作说明和校样参数中'))
    check([r['画面'] for r in rows if r['处理'] in ('保留','合并同句断行')]==text,'原文取舍与页面不符')
    return rows

def title_rule(c,i,r):
    k=c['kind'];w=r['canvas_px'][0];g=r['grid'];cols=r['title_columns']
    z=max(t['size'] for t in r['typography'])
    leaders=[t for t in r['typography'] if t['size']==z]
    if k in ('board','backdrop','rollup','advert'):
        pad=0
        if k in ('board','backdrop','rollup'):
            pad=8 if w<800 or cols<g['columns'] else 16
        available=cols*(g['column_px']+8)-8-2*pad
        lines=[t['text'] for t in leaders]
        target=headline(lines,w,available)
        check(z>=w*.06 and abs(z-target)<=.10*target+.001,'主标题未达到品牌字号要求，须调整断行或版心')
        check(all(t['box_px'][2]<=available+.01 for t in leaders),'标题超出实测可用宽度')
        return dict(类型='主视觉',标题=lines,版心列数=cols,净宽px=available,下限px=round(w*.06,2),公式起点px=target,实排px=z,实测最宽px=round(max(t['box_px'][2] for t in leaders),2),调整百分比=round(100*(z/target-1),2))
    body=min(t['size'] for t in r['typography'])
    return dict(类型='展台功能信息',正文基准px=body,最大px=z)

def page_review(c,i,meta,svg):
    r=meta['pages'][i-1];k=c['kind'];partner=c.get('series')=='partner'
    w,h=r['canvas_px'];u=c['size'][0]/w
    node=ET.fromstring(svg)
    tags=[e.tag.split('}')[-1] for e in node]
    rects=[e for e in node if e.tag.endswith('}rect')]
    check(set(tags)<={'rect','text','g','path'},'有未登记的图形')
    shapes=rects
    check(tags.count('g')==len(r['logos']) and tags.count('path')==2*len(r['qr_mm'])+int(k=='interaction' and not r['qr_mm']),'存在未登记的标志或图形路径')
    check(len(shapes)==1+len(r['panels']) and rects[0].get('fill').upper()=='#FFFFFF','色块数量或底纸不符')
    texts=[e for e in node if e.tag.endswith('}text')]
    check([e.text for e in texts]==[x['text'] for x in r['origins']],'SVG 与出处不一致')
    panels=r['panels'];roles=[p['role'] for p in panels]
    expected={'board':['base','reverse'],'backdrop':['base','reverse'],'rollup':['base','reverse'],
              'interaction':['base'],'table':['base'],'counter':['base'],'advert':['base'] if c.get('background')==N else ['ad-footer'],
              }.get(k,[])
    check(roles==expected,'版面有多余或缺失的结构元素')
    def covers(box,x,y):
        left,top,bw,bh=box
        return left<=x<=left+bw and top<=y<=top+bh
    def background(x,y):
        return next((p['color'] for p in reversed(panels) if covers(p['box_px'],x,y)),W)
    elements=[]
    def note(name,why):elements.append(dict(元素=name,移除影响=why))
    if partner and k=='rollup':
        label=r['typography'][0];logo=r['logos'][0]
        x,y,bw,bh=label['box_px']
        check(label['align']=='right' and abs(x+bw-w+r['grid']['margin_px'])<.01 and abs(y+bh/2-logo['y_px']-logo['height_px']/2)<=1.1,'计划名必须位于右上角')
    if k in ('board','backdrop','rollup','advert'):
        check(all(not t['text'].endswith(('，',',')) for t in r['typography'] if t['align']=='center'),'居中断行不能留逗号')
    if k in ('board','backdrop','rollup','fascia'):
        mark=r['logos'][0]
        share=mark['width_px']/w
        low,high=(.24,.26) if k=='rollup' else (.18,.21) if k=='fascia' else (.23,.24) if c['size'][1]==3000 else (.21,.22)
        check(low<=share<=high and abs(mark['x_px']-r['grid']['margin_px'])<.01,'左侧标志与版宽失衡或未对齐')
    if k in ('board','backdrop','rollup','advert'):
        centered=[t for t in r['typography'] if t['align']=='center']
        def space(a,b):return round(b['box_px'][1]-a['box_px'][1]-a['size'],3)
        if k=='advert':
            title,*sub=centered
            gap=space(title,sub[0])
            check(gap==48,'会刊广告主副标题间距不符')
        else:
            _,title,*sub=centered
            gap=round(sub[0]['box_px'][1]-sum(panels[-1]['box_px'][1::2]),3)
            check(16<=gap<=40 and gap%8==0,'主张与说明距离不符')
        leading=16 if k in ('rollup','advert') else 8
        check(sub and all(space(a,b)==leading for a,b in zip(sub,sub[1:])),f'副文行间空隙应为 {leading} px')
        r['spacing_px']=dict(after_title=gap,body_gap=leading if len(sub)>1 else None,body_step=sub[0]['size']+leading if len(sub)>1 else None)
    if 'base' not in roles:note('白底 · '+r['origins'][0]['text'],'保留文字和组合标的对比度')
    for s,t in zip(texts,r['typography']):
        x,y,bw,bh=t['box_px'];bg=background(x+bw/2,y+bh/2)
        check(s.get('fill').upper()==rgb(t['color']).upper() and abs(float(s.get('font-size'))/u-t['size'])<.01,'文字实测色值或字号不符')
        check((bg==N and t['color'] in (W,'gray')) or (bg==W and t['color'] in (N,K,'secondary','blue')),'文字与背景对比不合格')
    for shape,p in zip(shapes[1:],panels):
        x,y,bw,bh=p['box_px'];role=p['role']
        check(shape.get('fill').upper()==rgb(p['color']).upper() and (all(abs(float(shape.get(key))/u-v)<.01 for key,v in zip(['x','y','width','height'],p['box_px']))),'结构色块位置或颜色不符')
        inside=[t['text'] for t in r['typography'] if covers(p['box_px'],t['box_px'][0]+t['box_px'][2]/2,t['box_px'][1]+t['size']/2)]
        check(inside,'无内容对应的色块')
        name,why={
          'base':('满版墨蓝','移除后反白组合标和白字与底纸同色'),
          'reverse':('主张第二行反白区','移除后墨蓝标题落在同色底上'),
          'ad-footer':('A02 底栏','网址及入口说明使用白字，移除底栏会使其不可读'),
        }[role]
        note(name+' · '+inside[0]+' · '+str(round(bw))+'×'+str(round(bh))+' px',why)
    for l in r['logos']:
        check((background(l['x_px']+l['width_px']/2,l['y_px']+1)==N)==l['dark'],'组合标版本与背景不符')
        note(('反白' if l['dark'] else '标准')+'组合标 · '+str(l['width_mm'])+' mm','保留明道云与 HAP 归属，四周按标高四分之一避让')
    if r['qr_mm']:note(r['qr_source']+'二维码 · 单边白区 '+str(r['white_margin_mm'])+' mm','保留可扫码入口及隔离区，避免邻近底色干扰识别')
    elif k=='interaction':note('141.5 mm 预留贴码区','未提供登记链接，保留实物贴码空间')
    if r['folds_mm']:note('折位 '+str(r['folds_mm'])+' mm · 仅示意','供试折复核，不进入印刷 PDF')
    if r['obstacles']:note('遮挡示意 · '+str(len(r['obstacles']))+' 处','用于核实可见区，单独输出，不进入印刷 PDF')
    return editorial(c,i,r,meta['pages']),elements,title_rule(c,i,r)

def review_html(i,row):
    def render(v):
        if isinstance(v,dict):return '　'.join(str(k)+' '+render(x) for k,x in v.items())
        if isinstance(v,list):return ' / '.join(render(x) for x in v) or '无'
        if isinstance(v,bool):return '是' if v else '否'
        return str(round(v,2)) if isinstance(v,float) else str(v)
    out=[f'<details><summary>第 {i} 面 · 内容取舍与七项检查</summary>']
    for key,d in row.items():
        out.append('<h3>'+escape(key)+'</h3>')
        if key=='内容':d=d['取舍对照']
        if isinstance(d,list) and d and isinstance(d[0],dict):
            out.append('<table><tr>'+''.join('<th>'+escape(t)+'</th>' for t in d[0])+'</tr>')
            for v in d:out.append('<tr>'+''.join('<td>'+escape(render(x))+'</td>' for x in v.values())+'</tr>')
            out.append('</table>')
        else:out.append('<p>'+escape(render(d) if d else '本面无组合标')+'</p>')
    return ''.join(out)+'</details>'
