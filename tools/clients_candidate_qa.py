#!/usr/bin/env python3
"""Separated client catalogue and all original letter galleries."""
import hashlib,json,threading,functools,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"qa-artifacts/clients-qa";OUT.mkdir(parents=True,exist_ok=True)
base=ROOT/"docs/page-audits/clients"
cards=json.loads((base/"source-manifest.json").read_text())["cards"]
sites=json.loads((base/"website-audit.json").read_text())["cards"]
logos=json.loads((base/"logo-audit.json").read_text())["cards"]
assert len(cards)==31 and [c["number"] for c in cards]==list(range(1,32))
revision_data=json.loads((base/"client-status-revision.json").read_text())
revision=revision_data["cards"]
assert len(revision)==len(sites)==len(logos)==64
assert [c["number"] for c in revision]==[c["number"] for c in sites]==[c["number"] for c in logos]==list(range(1,65))
public=[c for c in revision if c["public"]]
assert all(c["status"] in {"keep","current-brand-verified"} for c in public)
assert all(not c["public"] for c in revision if c["status"] in {"archive","merge","hold","rebrand"})
order=revision_data["catalogueOrder"]
assert len(order)==len(public)==56 and set(order)=={c["number"] for c in public}
assert order[:10]==[32,11,34,44,35,43,33,49,36,46]
groups=revision_data["catalogueGroups"]
assert [g["id"] for g in groups]==["federal","industry","regional","rosseti-branches","historical"]
assert [len(g["clients"]) for g in groups]==[11,18,8,16,3]
assert [n for g in groups for n in g["clients"]]==order
assert set(groups[3]["clients"])=={9,10,39,40,51,52,53,54,55,56,57,58,59,60,62,63}
assert not any("Россети" in revision[n-1].get("displayName",revision[n-1]["currentName"]) for n in groups[2]["clients"])
assert groups[4]["clients"]==[17,18,61]
assert revision[63]["successorOf"]==61 and revision[60]["successorDisplayId"]==55
assert not revision[63]["public"] and revision[63]["status"]=="archive" and revision[63]["representedBy"]==55
assert revision[54]["public"] and revision[54]["displayName"]=="Россети Юг"
assert logos[63]["display"]!=logos[60]["display"] and logos[63]["brandScope"]=="parent-company"
assert all(" – " in revision[n-1]["displayName"] and "(" not in revision[n-1]["displayName"] for n in groups[4]["clients"])
assert groups[3]["title"]=="Группа компаний «Россети»"
assert {n:revision[n-1]["displayName"] for n in (14,17,18,42,61)}=={14:"SBER CIB",17:"ФСК ЕЭС – Россети",18:"Тройка Диалог – SBER CIB",42:"Центр управления полётами",61:"Россети Кубань – Россети Юг"}
public_ids=[f'client-{n:02d}' for n in order]
public_set={c["number"] for c in public}
assert 48 not in public_set and revision[47]["status"]=="archive"
assert all(not c.get("logoPending") and not c.get("previewOnly") for c in public)
assert all(sites[n-1]["website"] and logos[n-1]["display"] for n in public_set)
# Owner decision: separate original client records must not be collapsed by group or INN.
assert {9,10,11,14,17,18} <= public_set
assert all(revision[n-1]["status"]!="merge" and "mergedInto" not in revision[n-1] for n in (9,10,17,18))
assert len({revision[n-1]["currentName"] for n in (9,10,11,14,17,18)})==6
assert sum(len(c["documents"]) for c in cards)==42
aliases=json.loads((base/"review-duplicates.json").read_text())["aliases"]
review_titles=json.loads((base/"review-sender-register.json").read_text())["cards"]
# Display captions may omit legal forms; source sender titles and evidence are retained.
review_titles=[{**c,"title":c.get("displayTitle",c["title"])} for c in review_titles]
assert len(review_titles)==42 and len({c["id"] for c in review_titles})==42 and len({c["path"] for c in review_titles})==42
assert len(aliases)==6
scan_clean=json.loads((base/"review-scan-cleanup.json").read_text())["cards"]
assert len(scan_clean)==42 and sum(c["decision"]=="cleaned" for c in scan_clean)==20
trim_cards=json.loads((base/"review-gallery-trim.json").read_text())["cards"]
trim={c["id"]:c for c in trim_cards}
assert len(trim)==len(trim_cards)==7
for c in trim_cards:
    assert hashlib.sha256((ROOT/c["gallery"]).read_bytes()).hexdigest()==c["gallery_sha256"]
    assert hashlib.sha256((ROOT/c["source_display"]).read_bytes()).hexdigest()==c["source_sha256"]
    assert all(v==0 for v in c["suspicious_pixel_fraction"])
    assert c["source_size"][0]==c["gallery_size"][0]
    assert c["source_size"][1]-c["gallery_size"][1]==sum(hi-lo for lo,hi in c["removed_rows"])
assert all(trim[c["id"]]["source_display"]==c["display"] for c in scan_clean if c["id"] in trim)
gallery_sources=[trim[c["id"]]["gallery"] if c["id"] in trim else c["display"] for c in scan_clean]
viewer_sources=[c["display"] for c in scan_clean]
for c, title in zip(scan_clean, review_titles):
    assert c["id"]==title["id"] and c["original"]==title["path"]
    assert hashlib.sha256((ROOT/c["original"]).read_bytes()).hexdigest()==c["original_sha256"]
    assert hashlib.sha256((ROOT/c["display"]).read_bytes()).hexdigest()==c["display_sha256"]
for pair in aliases:
    assert (ROOT/pair["display"]).is_file()
    assert hashlib.sha256((ROOT/pair["duplicate"]).read_bytes()).hexdigest()==pair["sourceSha256"]
for c in cards:
    for asset in [c["logo"],*c["documents"]]:
        data=(ROOT/asset["path"]).read_bytes();assert len(data)==asset["bytes"] and hashlib.sha256(data).hexdigest()==asset["sha256"]
for logo in logos:
    if logo["display"] is None:
        assert logo["status"] in {"pending-official-logo-review","hold"}
        continue
    assert (ROOT/logo["display"]).is_file()
    if "sha256" in logo:assert hashlib.sha256((ROOT/logo["display"]).read_bytes()).hexdigest()==logo["sha256"]
class H(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,theme in [(375,"light"),(375,"dark"),(768,"light"),(768,"dark"),(1024,"light"),(1024,"dark"),(1440,"light"),(1440,"dark")]:
            page=browser.new_page(viewport={"width":width,"height":900})
            page.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            page.goto(url+"/clients.html",wait_until="load")
            assert page.locator("html").get_attribute("data-theme")==theme
            assert page.locator(".client-card").evaluate_all("els=>els.map(e=>e.id)")==public_ids
            assert page.locator(".client-card .client-logo img").count()==56
            assert page.locator(".client-card a.client-tile").count()==56
            assert page.locator(".client-materials,.client-viewer,.site-consultation").count()==0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            assert page.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="requisites.html"
            assert page.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="reviews.html"
            assert page.locator(".client-group").count()==5
            assert "ныне" not in page.locator("main").inner_text().lower()
            columns=5 if width>1080 else 4 if width>650 else 2
            for group in groups:
                section=page.locator("#"+group["id"])
                heading=section.locator(":scope > h2.client-group-heading")
                assert heading.inner_text()==group["title"]
                style=heading.evaluate("""el=>{const s=getComputedStyle(el),a=getComputedStyle(el.querySelector('.mdis-heading-label')||el,'::after');return {size:parseFloat(s.fontSize),weight:s.fontWeight,align:s.textAlign,stroke:[a.width,a.height,a.marginTop],color:a.backgroundColor,red:getComputedStyle(document.documentElement).getPropertyValue('--red').trim()}}""")
                assert abs(style["size"]-(25 if width<=650 else min(39,max(25,width*.0315))))<.1,style
                assert style["weight"]=="750" and style["align"]=="center" and style["stroke"]==["44px","3px","14px"],style
                assert style["color"]=="rgb(227, 15, 45)",style
                assert section.locator(".client-card").evaluate_all("els=>els.map(e=>e.id)")==[f'client-{n:02d}' for n in group["clients"]]
                rows=section.locator(".client-card").evaluate_all("""els=>{const rows=[];for(const e of els){const y=e.getBoundingClientRect().top;let r=rows.find(r=>Math.abs(r.y-y)<2);if(!r){r={y,n:0};rows.push(r)}r.n++}return rows.map(r=>r.n)}""")
                count=len(group["clients"])
                expected_rows=[columns]*(count//columns)+([count%columns] if count%columns else [])
                if width>1080 and group["id"] in {"federal","rosseti-branches"}:
                    expected_rows=[4,4,3] if group["id"]=="federal" else [4,4,4,4]
                    assert section.locator(".client-card").evaluate_all("""els=>{const width=els[0].parentElement.getBoundingClientRect().width;return els.every(e=>Math.abs(e.getBoundingClientRect().width-(width-48)/5)<1)}"""),(width,group["id"],"card width changed")
                    assert section.locator(".client-card").evaluate_all("""els=>{const grid=els[0].parentElement.getBoundingClientRect();const rows=[];for(const e of els){const r=e.getBoundingClientRect();let row=rows.find(x=>Math.abs(x.y-r.top)<2);if(!row){row={y:r.top,left:r.left,right:r.right};rows.push(row)}else{row.left=Math.min(row.left,r.left);row.right=Math.max(row.right,r.right)}}return rows.every(row=>Math.abs((row.left+row.right)/2-(grid.left+grid.right)/2)<2)}"""),(width,group["id"],"row not centered")
                assert rows==expected_rows,(width,group["id"],rows)
                assert section.locator(".client-card").evaluate_all("""els=>{const grid=els[0].parentElement.getBoundingClientRect();const lastY=els.at(-1).getBoundingClientRect().top;const last=els.map(e=>e.getBoundingClientRect()).filter(r=>Math.abs(r.top-lastY)<2);return Math.abs((last[0].left+last.at(-1).right)/2-(grid.left+grid.right)/2)<2}"""),(width,group["id"],"last row not centered")
            for c,s,l in zip(revision,sites,logos):
                if c["number"] not in public_set:continue
                card=page.locator(f'#client-{c["number"]:02d}');logo=card.locator("img")
                logo.scroll_into_view_if_needed();logo.evaluate("el=>el.decode()")
                assert logo.evaluate("el=>el.naturalWidth>0") and logo.get_attribute("src")==l["display"]
                assert card.locator(".client-logo + h3").count()==1
                assert card.locator("h3").text_content().replace("\u00a0"," ")==revision[c["number"]-1].get("displayName",revision[c["number"]-1]["currentName"]).replace("\u00a0"," ")
                assert card.locator(".client-logo").evaluate("el=>getComputedStyle(el).backgroundColor==='rgb(255, 255, 255)'")
                tile=card.locator(".client-tile")
                if s["website"]:
                    assert tile.get_attribute("href")==s["website"] and tile.get_attribute("target")=="_blank"
                    assert card.locator("a").count()==1 and tile.locator("h3").count()==1 and tile.locator("img").count()==1
                else:assert card.locator("a").count()==0
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT/f"clients-{width}-{theme}.png"),full_page=True)
            page.goto(url+"/reviews.html",wait_until="load")
            assert page.locator(".review-card").count()==42
            assert page.locator(".review-letter").count()==42
            assert page.locator(".client-materials,.client-document-links,.review-thumb,.site-consultation").count()==0
            assert not any("2024" in x for x in page.locator(".section-heading").all_text_contents())
            assert "Смотреть письмо" not in page.locator("main").inner_text()
            assert page.locator(".review-caption time").count()==0
            assert page.locator(".review-section-head > h2.section-heading").count()==2
            assert page.locator(".review-caption h3").count()==42
            visible_titles=page.locator('main h1,main h2,main h3').all_text_contents()
            assert all('—' not in t and 'имени П. С. Непорожнего' not in t for t in visible_titles)
            assert not any(re.search(r'(?iu)(?:^|[\s«„(])(?:и|в|с|к|о|у|а|об|во|со|ко|на|по|за|из|от|до|без|для|при|под|над|про|вне) ',t) for t in visible_titles),visible_titles
            assert all(not t.endswith('.') for t in visible_titles)
            actual_titles=page.locator(".review-card").evaluate_all("""es=>es.map(e=>({id:e.id,title:e.querySelector("h3").textContent,path:e.querySelector("a").getAttribute("href"),label:e.querySelector("a").getAttribute("aria-label"),alt:e.querySelector("img").alt}))""")
            # The exact title words must match; a non-breaking space is typographic only.
            for item in actual_titles:item["title"]=item["title"].replace("\u00a0"," ")
            assert actual_titles==[{"id":c["id"],"title":c["title"].replace("\u00a0"," "),"path":c["path"],"label":"Открыть письмо – "+c["title"],"alt":"Письмо – "+c["title"]} for c in review_titles]
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            viewer=page.locator(".client-viewer")
            assert viewer.locator("img").count()==0
            expected={d["path"] for c in cards for d in c["documents"]}-{p["duplicate"] for p in aliases}
            assert set(page.locator('.review-letter[href^="assets/reviews/"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))"))=={p["display"] for p in aliases}
            actual=set(page.locator('.review-letter[href^="assets/clients/"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))"))
            assert expected==actual
            assert len(set(page.locator(".review-card").evaluate_all("es=>es.map(e=>e.dataset.reviewGroup)")))==35
            letters=page.locator(".review-letter")
            assert letters.evaluate_all("es=>es.map(e=>e.querySelector('img').getAttribute('src'))")==gallery_sources
            assert letters.evaluate_all("es=>es.map(e=>e.dataset.viewerSrc||e.querySelector('img').getAttribute('src'))")==viewer_sources
            for letter in letters.all():
                letter.scroll_into_view_if_needed()
                img=letter.locator("img")
                img.evaluate("el=>el.decode()")
                assert img.evaluate("el=>el.naturalWidth>0")
                geometry=letter.evaluate("""e=>{const r=e.getBoundingClientRect(),im=e.querySelector('img'),i=im.getBoundingClientRect(),s=getComputedStyle(e);return {w:r.width,h:r.height,iw:i.width,ih:i.height,ratio:im.naturalWidth/im.naturalHeight,pad:[s.paddingLeft,s.paddingRight],bg:s.backgroundColor}}""")
                assert abs(geometry["w"]-geometry["iw"])<1 and abs(geometry["h"]-geometry["ih"])<1,geometry
                assert abs(geometry["iw"]/geometry["ih"]-geometry["ratio"])<0.03,geometry
                assert geometry["pad"]==["0px","0px"] and geometry["bg"]=="rgba(0, 0, 0, 0)"
            heights=letters.evaluate_all('es=>es.map(e=>e.getBoundingClientRect().height)')
            assert max(heights)-min(heights)<1,heights
            assert page.locator('.review-grid').evaluate_all('es=>es.every(e=>{const s=getComputedStyle(e);return parseFloat(s.rowGap)<=2*parseFloat(s.columnGap)||innerWidth<=650})')
            grid=page.locator("#letters .review-card")
            pos=grid.evaluate_all("es=>es.map(e=>({x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y}))")
            columns=3 if width>1080 else 2 if width>650 else 1
            assert sum(abs(p["y"]-pos[0]["y"])<2 for p in pos)==columns,pos
            assert all(pos[i+1]["x"]>pos[i]["x"] for i in range(columns-1)),pos
            assert len(pos)==6
            assert all(abs(pos[i]["y"]-pos[i//columns*columns]["y"])<2 for i in range(len(pos))),pos
            assert all(pos[i]["y"]>pos[i-columns]["y"] for i in range(columns,len(pos))),pos
            # Hover every position in the first row; only that row changes.
            def letter_boxes(locators):
                return [l.bounding_box() for l in locators]
            def row_layout():
                return page.locator(".review-card").evaluate_all("es=>es.map(e=>[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight])")
            for active_index in range(columns):
                page.mouse.move(0,0)
                page.wait_for_timeout(330)
                active_letter=letters.nth(active_index)
                active_letter.scroll_into_view_if_needed()
                page.wait_for_timeout(120)
                row_letters=[letters.nth(i) for i in range(columns)]
                base_boxes=letter_boxes(row_letters)
                layout=row_layout()
                active_letter.hover()
                page.wait_for_timeout(360)
                boxes=letter_boxes(row_letters)
                if columns>1:
                    scale=boxes[active_index]["width"]/base_boxes[active_index]["width"]
                    previous={768:[1.298,1.315],1024:[1.218,1.234],1440:[1.277,1.294,1.331]}[width][active_index]
                    assert 1+1.3*(previous-1)-0.005<=scale<=1.473,(width,active_index,scale,previous)
                    assert page.locator('.review-card[data-review-hover="active"]').count()==1
                    assert page.locator('.review-card[data-review-hover="neighbor"]').count()==columns-1
                    for i,b in enumerate(boxes):
                        if i!=active_index:assert b["width"]<base_boxes[i]["width"],(width,i,b,base_boxes[i])
                        assert b["x"]>=0 and b["x"]+b["width"]<=width+1
                    for i in range(columns-1):
                        assert boxes[i+1]["x"]-boxes[i]["x"]-boxes[i]["width"]>=12,(width,active_index,boxes)
                    center=lambda b:b["x"]+b["width"]/2
                    if active_index==0:assert center(boxes[0])>center(base_boxes[0])+1
                    if active_index==columns-1:assert center(boxes[-1])<center(base_boxes[-1])-1
                    following=page.locator("#letters .review-card").nth(columns).bounding_box()
                    assert max(b["y"]+b["height"] for b in boxes)<=following["y"]-17
                    during=row_layout()
                    assert all(a[:3]==b[:3] for a,b in zip(during[:columns],layout[:columns])),"Active row must stay anchored"
                    assert all(a[0]==b[0] and a[2]==b[2] for a,b in zip(during,layout)),"Column layout must not change"
                    assert active_letter.evaluate("el=>getComputedStyle(el).outlineStyle==='none'")
                    assert active_letter.evaluate("el=>getComputedStyle(el).cursor==='zoom-in'")
                    if width==1440:page.screenshot(path=str(OUT/f"reviews-hover-{active_index+1}-{width}-{theme}.png"))
                    print(f"ROW_ZOOM_PASS {width} {theme} position={active_index+1} scale={scale:.3f}",flush=True)
                    active_letter.click()
                    assert viewer.is_visible() and viewer.locator("img").get_attribute("src")==viewer_sources[active_index]
                    page.keyboard.press("Escape")
                    assert not viewer.is_visible() and page.locator(".review-card[data-review-hover]").count()==0
                    assert active_letter.evaluate("el=>el===document.activeElement")
                else:
                    assert active_letter.evaluate("el=>getComputedStyle(el).transform==='none'")
                    assert page.locator(".review-card[data-review-hover]").count()==0
                page.mouse.move(0,0)
                page.wait_for_timeout(330)
                assert page.locator(".review-card[data-review-hover]").count()==0
                assert abs(active_letter.bounding_box()["width"]-base_boxes[active_index]["width"])<1
                assert row_layout()==layout,"Grid must return to the compact baseline"
            first=letters.first
            page.emulate_media(reduced_motion="reduce")
            first.hover()
            page.wait_for_timeout(100)
            assert first.evaluate("el=>getComputedStyle(el).transform==='none'")
            assert page.locator(".review-card[data-review-hover]").count()==0
            page.mouse.move(0,0)
            page.emulate_media(reduced_motion="no-preference")
            # Open each actual letter directly (not a group button), exact original, full viewport, return focus.
            page.emulate_media(reduced_motion="reduce")
            for i,trigger in enumerate(letters.all()):
                trigger.scroll_into_view_if_needed()
                doc=trigger.get_attribute("href")
                trigger.click();assert viewer.is_visible()
                image=viewer.locator("img");image.evaluate("el=>el.decode()")
                assert image.get_attribute("src")==viewer_sources[i] and image.evaluate("el=>el.naturalWidth>0")
                assert viewer.locator(".client-viewer-original").count()==0 and trigger.get_attribute("href")==doc
                assert viewer.locator("#client-viewer-title").text_content().replace("\u00a0"," ")==review_titles[i]["title"].replace("\u00a0"," ")
                assert viewer.locator(".client-viewer-counter").inner_text()==f'{i+1} / 42'
                assert viewer.locator(".client-viewer-prev").is_disabled()==(i==0)
                assert viewer.locator(".client-viewer-next").is_disabled()==(i==41)
                b=viewer.bounding_box()
                assert abs(b["x"])<2 and abs(b["y"])<2 and abs(b["width"]-width)<2 and abs(b["height"]-900)<2,b
                fit=image.evaluate("""e=>{const a=e.getBoundingClientRect(),b=e.closest('.client-viewer-frame').getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}""")
                assert fit,"Original must fit in viewport without cropping"
                if i==0:
                    page.keyboard.press("ArrowRight")
                    assert viewer.locator("img").get_attribute("src")==viewer_sources[1]
                    page.keyboard.press("ArrowLeft")
                    assert viewer.locator("img").get_attribute("src")==viewer_sources[i]
                    plus=viewer.locator(".client-viewer-plus");minus=viewer.locator(".client-viewer-minus")
                    image.evaluate("el=>el.decode()")
                    assert plus.inner_text()=="+" and minus.inner_text()=="−" and minus.is_disabled()
                    fit_width=image.bounding_box()["width"]
                    plus.click()
                    assert viewer.locator(".client-viewer-frame").evaluate("el=>el.classList.contains('is-zoomed')")
                    first_width=image.bounding_box()["width"]
                    assert first_width>fit_width
                    frame=viewer.locator(".client-viewer-frame")
                    geometry="""e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return {dx:a.left+a.width/2-b.left-f.clientLeft-f.clientWidth/2,dy:a.top+a.height/2-b.top-f.clientTop-f.clientHeight/2,w:a.width,h:a.height,cw:f.clientWidth,ch:f.clientHeight}}"""
                    def assert_centered():
                        g=image.evaluate(geometry)
                        assert abs(g["dx"])<2 and abs(g["dy"])<2, (width,theme,g)
                    assert_centered()
                    for step in range(2,9):
                        plus.click()
                        assert_centered()
                    assert plus.is_disabled()
                    frame.evaluate("f=>f.scrollTo({left:0,top:0,behavior:'instant'})")
                    assert image.evaluate("e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return a.left>=b.left-2&&a.top>=b.top-2}")
                    frame.evaluate("f=>f.scrollTo({left:f.scrollWidth,top:f.scrollHeight,behavior:'instant'})")
                    assert image.evaluate("e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return a.right<=b.left+f.clientLeft+f.clientWidth+2&&a.bottom<=b.top+f.clientTop+f.clientHeight+2}")
                    frame.evaluate("f=>f.scrollTo({left:(f.scrollWidth-f.clientWidth)/2,top:(f.scrollHeight-f.clientHeight)/2,behavior:'instant'})")
                    for step in range(7,-1,-1):
                        minus.click()
                        assert_centered()
                    assert minus.is_disabled() and not frame.evaluate("el=>el.classList.contains('is-zoomed')")
                    assert abs(image.bounding_box()["width"]-fit_width)<2
                    viewer.screenshot(path=str(OUT/f"viewer-{width}-{theme}.png"))
                if i%3==0:image.click()
                elif i%3==1:viewer.locator(".client-viewer-close").click()
                else:page.keyboard.press("Escape")
                assert not viewer.is_visible() and trigger.evaluate("el=>el===document.activeElement")
                assert viewer.locator("img").count()==0 and viewer.locator(".client-viewer-original").count()==0
                assert page.evaluate("document.body.style.overflow")!="hidden"
            page.mouse.move(0,0)
            page.emulate_media(reduced_motion="no-preference")
            # Capture viewport and actual responsive 3/2/1 gallery rows.
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT/f"reviews-{width}-{theme}.png"))
            page.locator("#letters").evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
            page.screenshot(path=str(OUT/f"reviews-gallery-{width}-{theme}.png"))
            if width in (375,1440):
                page.screenshot(path=str(OUT/f"reviews-full-{width}-{theme}.png"),full_page=True)
            print(f"COMPANY_CATALOG_PASS {width} {theme} {len(public)} logos, 42 direct letter images and fullscreen views",flush=True);page.close()
        page=browser.new_page(java_script_enabled=False);page.goto(url+"/reviews.html")
        assert page.locator(".review-letter").count()==42
        first=page.locator(".review-letter").first
        src=first.get_attribute("href")
        first.click()
        assert page.url.endswith(src)
        page.close();browser.close()
    print(f"COMPANY_CATALOG_QA PASS 8 modes, {len(public)*8} logo decodes, 336 distinct fullscreen document views, native fallback",flush=True)
finally:server.shutdown()
