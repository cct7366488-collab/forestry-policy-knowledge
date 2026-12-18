"""由單一版本登錄表同步更新日期、更新頁與素材範圍說明。"""
import json,re,html
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def esc(s):return html.escape(str(s),quote=True)
def main():
    d=json.loads((R/'assets/data/site-updates.json').read_text(encoding='utf-8'))
    date=d['contentUpdated'];version=d['version'];start='<!-- site-update:start -->';end='<!-- site-update:end -->'
    notice=f'''{start}<aside class="update-notice" aria-label="教材更新資訊"><strong>教材校訂 v{esc(version)} · <time datetime="{date}">{date}</time></strong><span>本輪：單元2、5、6與相關公開題目。<a href="updates.html">查看更新內容與素材版本</a></span></aside>{end}'''
    footer=f'林業政策與法規知識網 · 初版 {d["initialDate"]} · 教材校訂 {date} · <a href="updates.html">更新紀錄</a>'
    files=[R/'index.html',R/'reader.html',R/'case-analysis.html',*sorted(R.glob('unit-??.html'))]
    for file in files:
        s=file.read_text(encoding='utf-8')
        pattern=re.escape(start)+'.*?'+re.escape(end)
        if start in s:s=re.sub(pattern,lambda m:notice,s,flags=re.S)
        else:s,n=re.subn(r'(<main\b[^>]*>)',lambda m:m[0]+'\n'+notice,s,count=1);assert n==1,file
        s=s.replace('林業政策與法規知識網 · v1.0 · 2026-04-11',footer)
        s=re.sub(r'林業政策與法規知識網 · 初版 [^<]+ · 教材校訂 [^<]+ · <a href="updates.html">更新紀錄</a>',lambda m:footer,s)
        s=re.sub(r'assets/css/main\.css\?v=[^"\s]+','assets/css/main.css?v=20261218b',s)
        s=re.sub(r'assets/js/unit-firebase\.js\?v=[^"\s]+','assets/js/unit-firebase.js?v=20261218b',s)
        s=re.sub(r'assets/js/reader\.js\?v=[^"\s]+','assets/js/reader.js?v=20261218b',s)
        if file.name=='unit-05.html':s=s.replace('114 年 8 月 20 日起施行','辦法114年8月18日施行')
        if file.name.startswith('unit-'):
            i=int(file.stem[-2:]);unitstart='<!-- media-version:start -->';unitend='<!-- media-version:end -->'
            s=re.sub(re.escape(unitstart)+'.*?'+re.escape(unitend),'',s,flags=re.S)
            for tab in ['slide','video']:
                revised=i==3 and tab=='slide'
                message='本PDF為2026-12-18的11頁法規校訂版。' if revised else '本素材仍為原版，尚未依2026-12-18教材校訂重製；請搭配已校訂的講義、課本閱讀。'
                block=unitstart+f'<p class="media-version">{message} <a href="updates.html#materials">素材版本說明</a></p>'+unitend
                s,n=re.subn(r'(<div id="tab-content-'+tab+r'"[^>]*>)',lambda m:m[0]+block,s,count=1);assert n==1,(file,tab)
        file.write_text(s,encoding='utf-8')
    sections=[]
    for release in d['releases']:
        sections.append(f'<section class="update-card"><h2>v{esc(release["version"])} · <time datetime="{esc(release["date"])}">{esc(release["date"])}</time> · {esc(release["title"])}</h2><p>{esc(release["scope"])}</p><ol>'+''.join('<li>'+esc(x)+'</li>' for x in release['items'])+'</ol><p><strong>素材範圍：</strong>'+esc(release['media'])+'</p></section>')
    doc='''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>更新紀錄與素材版本 | 林業政策與法規知識網</title><link rel="stylesheet" href="assets/css/main.css?v=20261218b"></head><body><header class="topbar"><h1 class="site-title"><a href="index.html">🌲 林業政策與法規知識網</a></h1><a class="home-btn" href="index.html">返回首頁</a></header><main class="updates-main"><h1>更新紀錄與素材版本</h1><p>網站初版為2026-04-11。教材會持續校訂；請依下列範圍辨識各次更新，不能以單一日期推定所有法規或素材均已更新。</p>'''+''.join(sections)+'''
<section id="materials" class="update-card"><h2>日期與素材如何閱讀</h2><div class="update-table-wrap"><table><thead><tr><th>標示</th><th>代表的範圍</th></tr></thead><tbody>
<tr><td>初版2026-04-11</td><td>網站與原始教材的初版日期，保留歷史，不代表最後校訂日。</td></tr>
<tr><td>教材校訂日期</td><td>講義、課本、案例或題目的編修日期；具體變更見各版紀錄，不等於全部教材已完成覆核。</td></tr>
<tr><td>官方法規修正／施行日期</td><td>由主管機關公告決定，教材更新不會改變法規日期；發布、修正、施行與另件公告須分開。</td></tr>
<tr><td>NotebookLM素材</td><td>本站文字校訂不會自動更新NotebookLM筆記本、簡報或影片。本輪未操作筆記本；未重製素材維持原版標示，不將其產製日期改成今天。</td></tr>
<tr><td>PDF與影片</td><td>單元3 PDF為2026-12-18校訂版，其餘PDF與全部原版影片未依這兩輪文字校訂重製；素材來源日期尚未逐項核定。</td></tr>
</tbody></table></div></section>
<section class="update-card"><h2>核對依據與後續</h2><p>本輪官方依據：<a href="https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=M0040043">獎勵輔導造林辦法</a>、<a href="https://law.moa.gov.tw/LawContent.aspx?id=GL002033">樹種株數基準表</a>、<a href="https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=M0040004">獎勵經營林業辦法</a>、<a href="https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=M0040001">森林法</a>、<a href="https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0030022">技師法</a>、<a href="https://www.forest.gov.tw/0000061/0000744">林下經濟要點</a>及<a href="https://www.forest.gov.tw/file/202229">技術規範附件</a>。</p><p>目前12題公開練習題套用已確認校訂；教師完整題庫及參考要點尚待同步。部分法源、題目及媒體仍待釐清，未完成項目不視為已核定；正式引用仍應查官方最新公布內容。</p><p><a href="index.html">返回首頁</a> · <a href="unit-02.html">單元2</a> · <a href="unit-05.html">單元5</a> · <a href="unit-06.html">單元6</a></p></section></main><footer class="footer"><p>'''+footer+'</p></footer></body></html>'
    doc=doc.replace('<header class="topbar">','<header class="topbar updates-topbar">')
    (R/'updates.html').write_text(doc,encoding='utf-8')
if __name__=='__main__':main()
