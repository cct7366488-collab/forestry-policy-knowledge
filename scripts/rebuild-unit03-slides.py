"""重建單元3校訂PDF；需 reportlab、PyMuPDF、Pillow 及 Windows 微軟正黑體。"""
from pathlib import Path
import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
R=Path(__file__).resolve().parents[1]; P=R/'_local/slides-preview'; P.mkdir(parents=True,exist_ok=True);font='JhengHei';pdfmetrics.registerFont(TTFont(font,'C:/Windows/Fonts/msjh.ttc',subfontIndex=0))
pages=[
('保安林制度', ['以社會公益為目的的森林經營制度','依森林法第22至31條，區分編入、經營、解除與補償。','115年12月18日校訂：本版取代原單元3簡報。']),
('一、法源與條號', ['森林法第22條：保安林編入的法定事由。','第24條：不論所有權，以社會公益為目的經營。','第25條：無繼續存置必要時，依法解除一部或全部。','第30條：保安林內行為之許可或同意管制。','第31條：禁止砍伐竹木所生直接損害之補償。']),
('二、法定16類（1／2）', ['依保安林經營準則第3條：','1. 水害防備　2. 防風　3. 潮害防備　4. 鹽害','5. 煙害防止　6. 水源涵養　7. 土砂捍止　8. 飛砂防止','「國土保安」與「防火」不是該條的法定類型名稱。']),
('三、法定16類（2／2）', ['9. 墜石防止　10. 防雪　11. 國防　12. 衛生保健','13. 航行目標　14. 漁業　15. 風景　16. 自然保育','「氣候調節」不是該條的法定類型名稱。','類型、經營準則與各類施業方法須分別核對。']),
('四、解除限制與例外', ['保安林解除審核標準115年7月2日修正第3條：','坡度超過55%或極嚴重沖蝕、土石易崩塌流失地，原則不得解除。','但符合第2條第1項第2款，且環評通過、水保計畫或簡易申報書核定者，依第1款但書例外處理。','第2條第1項第2款須中央目的事業主管機關認定計畫必要，並經行政院同意。','其他依法公告不得開發地區，仍受第3條第2款限制。']),
('五、解除審議小組', ['依解除標準第5、6條，特定區位及解除面積大於5公頃者須經審議。','海岸臨海面150公尺範圍內、鐵路或重要公路至最近稜線，亦屬審議情形。','委員11人：中央2人、目的事業1人、地方1人、當地住民代表3人、學者專家4人。','當地住民代表不等於限定原住民代表。','須委員2／3以上出席、出席委員3／4以上同意。']),
('六、經營與溪流保護林帶', ['保安林經營準則與保安林施業方法，應按保安林類型適用。','水源涵養保安林：溪流兩岸保留50公尺以上寬保護林帶，其更新以擇伐為限。','不能以「準則第14條」作為上述50公尺規定法源。','保護林帶並非一律不得任何更新伐採；仍須依所屬類型及許可規定。']),
('七、違規責任', ['違反森林法第30條第1項，依第56-1條處6萬至30萬元罰鍰。','保安林內竊取或贓物行為具第52條要件者：一年至七年，併科100萬至2000萬元。','森林主產物為貴重木者，另核第52條第3項加重。','第51條第1項之罪於保安林犯之者，得加重其刑至二分之一。']),
('八、保安林補償', ['森林法第31條：禁止砍伐竹木之保安林，土地或竹木所有人得以直接損害為限請求補償。','依指定造林之費用視為損害；負擔方式依同條規定。','須核法定要件及損害，不能直接宣稱每年每公頃一律2萬元。']),
('九、不得混用的制度', ['具生產性私有林限制採伐補償要點，明文不包含私有保安林。','該要點每年每公頃2萬元，不是保安林第31條的統一補償標準。','獎勵輔導造林新制另為6年獎勵，受土地資格及查驗等條件限制。','沒有「保安林造林第7年自動轉領2萬元」的通用規則。']),
('十、案例核對與討論', ['先確認：土地是否編入保安林？屬何類型？行為受哪條管制？','解除：是否符合法定事由、例外條件及審議程序？','補償：請求的是第31條直接損害，或其他制度？對象是否符合？','法源：森林法第22至31條、保安林經營準則第3條、保安林施業方法。','解除標準採115年7月2日版；完整官方連結見網站校訂紀錄。'])]
target=P/'unit03_revised.pdf';c=canvas.Canvas(str(target),pagesize=(1376,768))
def wrap(s,maxwidth,size):
    line='';out=[]
    for ch in s.replace('\u3000',' '):
        if pdfmetrics.stringWidth(line+ch,font,size)>maxwidth:out.append(line);line=ch
        else:line+=ch
    return out+[line]
for idx,(title,lines) in enumerate(pages,1):
    c.setFillColorRGB(.965,.965,.93);c.rect(0,0,1376,768,fill=1,stroke=0)
    c.setFillColorRGB(.10,.27,.19);c.rect(0,650,1376,118,fill=1,stroke=0)
    c.setFillColorRGB(1,1,1);c.setFont(font,40);c.drawString(60,690,title)
    y=585;c.setFillColorRGB(.10,.20,.15);c.setFont(font,29)
    for line in lines:
        for part in wrap(line,1230,29):c.drawString(70,y,part);y-=43
        y-=22
    assert y>75,(idx,y)
    c.setFont(font,18);c.setFillColorRGB(.3,.4,.34);c.drawString(60,35,'林業政策與法規知識網 | 校訂版 2026-12-18');c.drawRightString(1310,35,f'{idx} / 11');c.showPage()
c.save()
(R/'assets/slides/unit-03.pdf').write_bytes(target.read_bytes())
doc=fitz.open(target)
from PIL import Image,ImageOps,ImageDraw
thumbs=[]
for i,p in enumerate(doc):
    pix=p.get_pixmap(matrix=fitz.Matrix(.5,.5));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);thumbs.append(im)
sheet=Image.new('RGB',(1376,384*6),'white')
for i,im in enumerate(thumbs):sheet.paste(im,((i%2)*688,(i//2)*384))
sheet.save(P/'unit03_revised_contact.png')
print('revised 11-page unit03 PDF; all text fit')
