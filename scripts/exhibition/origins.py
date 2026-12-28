"""Fail closed when artwork text has no reviewed source for this audience."""
import hashlib,json
from html import escape
from artwork import AS,BR,check
def provenance(c,meta):
    refs=json.loads((AS/'provenance.json').read_text())
    files=json.loads((AS/'sources.json').read_text())
    for key,src in files.items():
        check(hashlib.sha256((AS/'originals'/src['name']).read_bytes()).hexdigest()==src['sha256'],'需重新核对原件 '+key)
    k=c['kind'];key=k+'-'+c.get('series','common')
    rule=refs['approved'].get(key,{})
    origin='香港科技创新界国庆晚宴 · A02 · 8 月 31 日交稿、9 月 18 日第 84 页。白底居中，底栏左文右码。' if k=='advert' else '01 展览展示规范 · 按对应物料和物理约束适配'
    if k=='advert':
        origin+=' 此次缩短主副标题间距。'
        if c['series']=='product':origin+=' 短说明取自官网首页首屏和 02 产品三折页封面，底部只放官网网址与产品介绍二维码。'
        if c['background']=='navy':origin+=' 会刊广告采用确认的满版墨蓝和反白标。'
    if k in ('board','backdrop','rollup','fascia'):origin+='。左上组合标按物料、观看距离和可见宽度复核，具体尺寸按当前参展版面模板固化，不作为跨物料通用标准。'
    if k in ('board','backdrop','rollup') and c.get('series')=='product':
        origin+=' 01 展览展示规范第 01 节「主视觉」固定副标题，沿用竖向双行断句。该规范未单列易拉宝，产品易拉宝按主视觉沿用。'
    if k=='rollup' and c['series']=='partner':origin+=' 明道云伙伴计划核准主张与说明，计划名在右上角，居中断行去掉逗号。'
    if k=='table':origin+='。桌牌按审阅反馈等比放大顶部反白组合标，码位和静区沿用原版。'
    if k=='advert':origin+=' 按紧凑标题组重排，标志和标题分别从约 20%、34% 高度开始，保留 48 mm 标宽与底部入口。'
    if k=='interaction':origin+='。顶部组合标按审阅意见等比放大，沿用原来的上边距和水平中心。'
    visual='官方反白或标准组合标。墨蓝 RGB #082C5E，印刷 C91 M53 Y0 K63。'
    meta['provenance']=dict(layout=origin,design=visual,files=refs['layouts'] if k=='advert' else [],task=refs['task'],sources=files)
    for i,page in enumerate(meta['pages']):
        rows=[]
        for r in page['typography']:
            s=r['text']
            if k=='fascia' and s==c.get('booth'):
                rows.append(dict(text=s,source='展位号 · 按输入参数，例稿为占位'));continue
            check(s in rule,'该主题缺少核准文案出处：'+s)
            item=refs['refs'][rule[s]]
            title=item['title']
            if 'positions' in item:
                ln=item['positions'][s]
                if 'landing' in item['url']:title+=' · '+('封面' if ln<13 else '两层架构' if ln<=64 else '应用底座')
                else:title+=' · '+('企业级能力' if ln>=77 else '两层架构' if 56<=ln<=76 else '产品导航' if ln==7 else '首屏')
            rows.append(dict(text=s,source=title,url=item.get('url',''),master=item.get('file','')))
        page['origins']=rows
        if page.get('decoded'):
            target=page['decoded']
            link='活动负责人提供的地址，须单独核准' if k=='interaction' else '官方产品介绍' if target=='https://www.mingdao.com/landing/intro/' else '明道云官网' if target=='https://www.mingdao.com' else None
            check(link,'缺少落地页来源')
            page['qr_source']=link
        if k=='advert':
            expect='https://www.mingdao.com' if c['series']=='partner' else 'https://www.mingdao.com/landing/intro/'
            check(page.get('decoded')==expect,'入口不符')
            check(len(page['logos'])==1 and page['logos'][0]['dark']==(c.get('background')=='navy'),'组合标版本错误')
def details(meta):
    p=meta['provenance']
    data=['<details><summary>查看版式、色彩与逐项文案出处</summary><p>'+escape(p['layout'])+'</p><p>'+escape(p['design'])+'</p>']
    for n,page in enumerate(meta['pages'],1):
        data.append(f'<h3>第 {n} 面</h3><table>')
        for item in page['origins']:
            label=escape(item['source'])
            if item.get('url'):label='<a href="'+escape(item['url'])+'">'+label+'</a>'
            data.append('<tr><td>'+escape(item['text'])+'</td><td>'+label+'</td></tr>')
        data.append('</table>')
        if 'decoded' in page:data.append('<p>'+escape(page['qr_source']+' · '+page['decoded'])+'</p>')
    return ''.join(data)+'</details>'
