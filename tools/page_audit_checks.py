#!/usr/bin/env python3
"""Additional read-only evidence. Candidates are not automatically defects."""
import json
import re
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit, parse_qs

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.ids=set()
        self.links=[]
        self.title=[]
        self.description=""
        self.in_title=False
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag=="a" and a.get("name"): self.ids.add(a["name"])
        if tag=="a" and "href" in a: self.links.append(a["href"])
        if tag=="title": self.in_title=True
        if tag=="meta" and a.get("name","").lower()=="description": self.description=a.get("content","")
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.title.append(data)

def classify_link(root, source, href):
    """Only paths inside checkout; no HTTP requests to external hosts."""
    try:
        u=urlsplit(urljoin("http://audit.invalid/"+source,href))
    except ValueError:
        return {"href":href,"status":"invalid_url"}
    if u.scheme in ("mailto","tel","data","blob"):
        return {"href":href,"status":"non_http"}
    if u.scheme not in ("http","https"):
        return {"href":href,"status":"review_scheme"}
    if u.netloc!="audit.invalid":
        return {"href":href,"status":"external_not_checked"}
    path=unquote(u.path).lstrip("/")
    try:
        dest=(root/path).resolve()
        dest.relative_to(root.resolve())
    except (ValueError,OSError):
        return {"href":href,"status":"outside_checkout"}
    if dest.is_dir(): dest=dest/"index.html"
    rel=dest.relative_to(root.resolve()).as_posix()
    return {"href":href,"target":rel,"fragment":unquote(u.fragment),"status":"exists" if dest.is_file() else "missing_file"}

def static_inventory(root, selected):
    docs={p.name:Document(p.read_text(encoding="utf-8-sig")) for p in sorted(root.glob("*.html"))}
    target=docs[selected]
    inbound=[]
    for name,d in docs.items():
        if name==selected: continue
        for href in d.links:
            row=classify_link(root,name,href)
            if row.get("target")==selected: inbound.append({"source":name,**row})
    outgoing=[]
    for href in target.links:
        row=classify_link(root,selected,href)
        dest=row.get("target")
        if row.get("fragment") and dest in docs and row["status"]=="exists":
            row["anchor_static"]="found" if row["fragment"] in docs[dest].ids else "needs_render"
        outgoing.append(row)
    title="".join(target.title).strip()
    return {"root_html_count":len(docs),"title":title,"description":target.description,
            "duplicate_title":[n for n,d in docs.items() if n!=selected and title and "".join(d.title).strip()==title],
            "duplicate_description":[n for n,d in docs.items() if n!=selected and target.description and d.description==target.description],
            "inbound":inbound,"outgoing":outgoing}

def rendered_links(root, selected, browser, base, context, page, entries):
    """Validate visible and hidden rendered routes without clicking external links.
    Only cross-page anchors needing JS are navigated, through same restricted context."""
    rows=[]
    cache={}
    probe=None
    current_ids=set(page.locator("[id],a[name]").evaluate_all("(els)=>els.flatMap(e=>[e.id,e.getAttribute('name')]).filter(Boolean)"))
    try:
        for href in sorted({e["href"] for e in entries}):
            row=classify_link(root,selected,href)
            dest=row.get("target")
            frag=row.get("fragment")
            if row["status"]=="exists" and dest and dest.endswith(".html") and frag:
                if dest==selected:
                    row["anchor"]="found_rendered" if frag in current_ids else "missing_rendered"
                else:
                    if dest not in cache:
                        d=Document((root/dest).read_text(encoding="utf-8-sig"))
                        cache[dest]={"static":d.ids}
                    if frag in cache[dest]["static"]:
                        row["anchor"]="found_static"
                    else:
                        try:
                            if "rendered" not in cache[dest]:
                                if probe is None: probe=context.new_page()
                                # No query or arbitrary host from the page is used.
                                response=probe.goto(base+"/"+dest,wait_until="domcontentloaded",timeout=12000)
                                if not response or response.status!=200: raise RuntimeError("local target not HTTP 200")
                                cache[dest]["rendered"]=set(probe.locator("[id],a[name]").evaluate_all("(els)=>els.flatMap(e=>[e.id,e.getAttribute('name')]).filter(Boolean)"))
                            row["anchor"]="found_rendered" if frag in cache[dest]["rendered"] else "missing_rendered"
                        except Exception as exc:
                            row["anchor"]="probe_incomplete"
                            row["reason"]=str(exc)[:300]
            rows.append(row)
    finally:
        if probe: probe.close()
    return rows

TYPO = r"""() => {
 const result={blocks:0,candidates:[],hiddenBrJoins:[],expandedDetails:0};
 const sel='h1,h2,h3,h4,h5,h6,p,li,summary,a,button,label,figcaption,td,th';
 const locate=e=>({tag:e.tagName,id:e.id||e.closest('[id]')?.id||'',cls:typeof e.className==='string'?e.className:'',text:e.innerText?.trim().slice(0,200)||''});
 const states=[...document.querySelectorAll('main details')].map(e=>[e,e.open]);
 try {
  for(const [e] of states)e.open=true;
  result.expandedDetails=states.length;
  for(const e of document.querySelectorAll(sel)){
   if(!e.getClientRects().length||getComputedStyle(e).visibility==='hidden'||e.closest('[hidden],[inert]'))continue;
   if(e.querySelector(sel))continue; // avoid duplicate nested text
   result.blocks++;
   const raw=e.textContent||'',visible=e.innerText||'';
   const rules=[
    ['long_dash',/—/g],
    ['short_word_space',/(?:^|[\s(«])(?:в|с|к|о|у|а|и|на|по|за|из|от|до|об|для|при|под|над|без|про|вне) (?=[А-Яа-яЁёA-Za-z0-9«])/gmi],
    ['number_unit_space',/\d (?=(?:год(?:а|у|ов)?|г\.?|лет|канал(?:а|ов)?|лини(?:я|и|й|ю)|мс|ГБ|МБ|кГц|МГц|px)(?![\p{L}\p{N}]))/giu]
   ];
   for(const [rule,re] of rules){const matches=[...raw.matchAll(re)];if(matches.length)result.candidates.push({...locate(e),rule,count:matches.length,samples:matches.slice(0,8).map(m=>raw.slice(Math.max(0,m.index-15),m.index+35))});}
   if(/^H[1-6]$|^BUTTON$/.test(e.tagName)&&/\.$/.test(visible.trim()))result.candidates.push({...locate(e),rule:'terminal_dot_review',count:1});
  }
  for(const br of document.querySelectorAll('main br')){
   if(getComputedStyle(br).display!=='none')continue;
   const a=br.previousSibling?.textContent||'',b=br.nextSibling?.textContent||'';
   if(/[А-Яа-яЁёA-Za-z0-9]$/.test(a)&&/^[А-Яа-яЁёA-Za-z0-9]/.test(b)){
    result.hiddenBrJoins.push({...locate(br.parentElement),before:a.slice(-35),after:b.slice(0,35)});
   }
  }
 }finally{for(const [e,open] of states)e.open=open;}
 return result;
}"""

FOCUS = r"""() => {
 const e=document.activeElement;if(!e||e===document.body)return {body:true};
 const r=e.getBoundingClientRect(),s=getComputedStyle(e);
 const x=Math.min(innerWidth-1,Math.max(0,r.left+r.width/2)),y=Math.min(innerHeight-1,Math.max(0,r.top+r.height/2));
 const hit=document.elementFromPoint(x,y);
 return {tag:e.tagName,id:e.id,cls:typeof e.className==='string'?e.className:'',text:(e.innerText||e.getAttribute('aria-label')||e.name||'').trim().slice(0,100),href:e.getAttribute('href'),rect:[r.x,r.y,r.width,r.height],focusVisible:e.matches(':focus-visible'),outline:s.outlineStyle+' '+s.outlineWidth,boxShadow:s.boxShadow,centerHit:!!hit&&(hit===e||e.contains(hit)),offscreen:r.bottom<=0||r.top>=innerHeight||r.right<=0||r.left>=innerWidth};
}"""

def keyboard_trace(page, limit=180):
    # A finite trace is evidence, not proof of no keyboard trap in all states.
    page.evaluate("document.activeElement?.blur();window.scrollTo(0,0)")
    visited=[]
    first=None
    cycle=False
    for _ in range(limit):
        page.keyboard.press("Tab")
        focus=page.evaluate(FOCUS)
        if focus.get("body"):
            if visited: cycle=True;break
            continue
        key=(focus.get("tag"),focus.get("id"),focus.get("text"),focus.get("href"))
        if first is None: first=key
        elif key==first: cycle=True;break
        visited.append(focus)
    page.keyboard.press("Shift+Tab")
    backward=page.evaluate(FOCUS)
    space=None
    detail=page.locator("main article details").first
    if detail.count():
        s=detail.locator("summary")
        was=detail.get_attribute("open") is not None
        s.focus()
        s.press("Space")
        changed=(detail.get_attribute("open") is not None)!=was
        s.press("Space")
        space=changed and (detail.get_attribute("open") is not None)==was
    return {"visited":visited,"cycle_or_browser_boundary":cycle,"limit":limit,"reverse":backward,"details_space":space,
            "review_center_hit":[v for v in visited if not v.get("centerHit") or v.get("offscreen")]}

def edge_modes(browser, base, selected, restrict, out):
    cases=[]
    for theme in ("light","dark"):
        for name,width,height,zoom in [("320",320,812,False),("720-equivalent-200pct",720,450,False),("css-text-200pct",1440,900,True)]:
            label=f"edge-{name}-{theme}"
            case={"id":label,"theme":theme,"width":width,"height":height,"kind":"CSS root font size surrogate, not browser zoom" if zoom else ("half-size CSS viewport equivalent, not actual browser zoom" if name.startswith("720") else "320 CSS px reflow")}
            context=browser.new_context(viewport={"width":width,"height":height},color_scheme=theme,reduced_motion="reduce",service_workers="block")
            context.route("**/*",restrict)
            page=context.new_page()
            try:
                page.goto(base+"/"+selected,wait_until="load",timeout=25000)
                if zoom:
                    page.add_style_tag(content="html{font-size:200% !important}") # rem-based text only
                page.evaluate("document.fonts.ready")
                case["geometry"]=page.evaluate("""() => ({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,rootFont:getComputedStyle(document.documentElement).fontSize,overflow:[...document.querySelectorAll('main *')].filter(e=>e.getClientRects().length&&(e.getBoundingClientRect().right>innerWidth+2||e.getBoundingClientRect().left< -2)).slice(0,30).map(e=>({tag:e.tagName,id:e.id,cls:typeof e.className==='string'?e.className:'',text:e.innerText?.trim().slice(0,90)}))})""")
                case["typography"]=page.evaluate(TYPO)
                fn=label+".png"
                page.screenshot(path=str(out/fn),animations="disabled",timeout=15000)
                case["screenshot"]=fn
            except Exception as exc: case["error"]=str(exc)[:500]
            finally: context.close()
            cases.append(case)
    return cases

def form_probe(browser, base, selected, restrict):
    """Synthetic draft capture only. Instrument exact mailto assignment in-memory;
    no external client, no real mail, no POST, no filesystem mutation."""
    context=browser.new_context(viewport={"width":1440,"height":900},service_workers="block")
    context.route("**/*",restrict)
    captured={"instrumented":False,"status":"NOT_RUN"}
    def intercept(route):
        if urlsplit(route.request.url).scheme!="http" or urlsplit(route.request.url).netloc!=urlsplit(base).netloc or route.request.method!="GET":
            route.abort();return
        response=route.fetch(max_redirects=0)
        source=response.text()
        needle="window.location.href = 'mailto:"
        if source.count(needle)!=1:
            captured["reason"]="canonical mailto assignment changed"
            # Never run the uninstrumented submission handler in this probe.
            route.fulfill(status=200,content_type="application/javascript",body="/* unsupported audit probe */")
            return
        captured["instrumented"]=True
        route.fulfill(response=response,body=source.replace(needle,"window.__auditMailto = 'mailto:",1))
    context.route("**/assets/site-consultation.js*",intercept)
    page=context.new_page()
    try:
        page.goto(base+"/"+selected,wait_until="load",timeout=25000)
        form=page.locator("#site-consultation-form")
        if not form.count() or not captured["instrumented"]:
            captured["reason"]=captured.get("reason","canonical consultation form not present; different form requires separate adapter")
            return captured
        captured["initial_invalid"]=not form.evaluate("(f)=>f.checkValidity()")
        form.locator('[name="email"]').fill("invalid-email")
        form.locator('[name="task"]').fill("Синтетическая проверка & тест")
        captured["bad_email_rejected"]=not form.evaluate("(f)=>f.checkValidity()")
        form.locator('[name="email"]').fill("audit@example.invalid")
        form.locator('[name="company"]').fill("Audit fixture")
        form.locator('[name="name"]').fill("Synthetic tester")
        captured["valid"]=form.evaluate("(f)=>f.checkValidity()")
        # Programmatic requestSubmit invokes the actual instrumented handler, not a network request.
        form.evaluate("(f)=>f.requestSubmit()")
        draft=page.evaluate("window.__auditMailto || null")
        if draft:
            u=urlsplit(draft);q=parse_qs(u.query)
            body=q.get("body",[""])[0]
            captured["draft"]={"scheme":u.scheme,"recipient":u.path,"subject":q.get("subject",[""])[0],"body_contains_all":all(s in body for s in ("audit@example.invalid","Audit fixture","Synthetic tester","Синтетическая проверка & тест"))}
            captured["status"]="PASS" if all(captured[k] for k in ("initial_invalid","bad_email_rejected","valid")) and u.scheme=="mailto" and u.path=="sales@mdis.ru" and captured["draft"]["body_contains_all"] else "FAIL"
        else: captured["status"]="FAIL";captured["reason"]="no captured draft"
    except Exception as exc: captured["status"]="BLOCKED";captured["reason"]=str(exc)[:500]
    finally: context.close()
    return captured

def extra_summary(result):
    inv=result.get("inventory",{})
    rows=result.get("rendered_links",[])
    return {"root_html_count":inv.get("root_html_count"),"duplicate_title":inv.get("duplicate_title"),"duplicate_description":inv.get("duplicate_description"),"inbound_count":len(inv.get("inbound",[])),"inbound_pages":len({r["source"] for r in inv.get("inbound",[])}),"rendered_links_count":len(rows),"link_statuses":dict(Counter(r["status"] for r in rows)),"link_issues":[r for r in rows if r["status"] in ("missing_file","outside_checkout","invalid_url","review_scheme") or r.get("anchor") in ("missing_rendered","probe_incomplete")],"edge_modes":[{"id":e["id"],"geometry":e.get("geometry"),"hidden_br":len(e.get("typography",{}).get("hiddenBrJoins",[])),"error":e.get("error")} for e in result.get("edge_modes",[])],"form":result.get("form_probe")}
