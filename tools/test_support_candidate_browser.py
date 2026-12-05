"""Candidate-only interaction checks, no external requests or mail sent."""
import json, hashlib, subprocess, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from urllib.parse import urlsplit, parse_qs, unquote
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-support-search"; OUT.mkdir(exist_ok=True)
data=json.loads((ROOT/"assets/support/search-index.json").read_text(encoding="utf-8"))["items"]
subprocess.run(["node","tools/build_support_search_index.mjs","--check"],cwd=ROOT,check=True)
docs=[d for d in data if d["kind"]=="document"]
manifests=[d for name in ("pdf","word","legacy-media") for d in json.loads((ROOT/f"assets/support/{name}-manifest.json").read_text(encoding="utf-8"))]
assert len(manifests)==44
for d in manifests:
    p=ROOT/(d.get("path") or d["target"])
    assert p.stat().st_size==d["bytes"] and hashlib.sha256(p.read_bytes()).hexdigest()==d["sha256"], str(p)
print("VERIFIED 44 local binaries byte size and SHA256")
assert {d["href"] for d in docs if not d["href"].startswith("https:")}=={d.get("path") or d["target"] for d in manifests}
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
report={"checkout":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),"cases":[],"file_hashes":44}
queries=[
("5.5.2",3),("Фантом 2.3",18),("Phantom 4.10",9),("VoIP",2),
("Location Manager",1),("zzzzzzzzzzz",0),("5.5.20",0),
("<script>alert(1)</script>",0),("PHANTOM CROSS",4)]
with sync_playwright() as pw:
 for engine in ("chromium","firefox","webkit"):
  browser=getattr(pw,engine).launch()
  for width,height in ((375,812),(1440,900)):
   for theme in ("light","dark"):
    row={"engine":engine,"width":width,"theme":theme,"status":"FAIL"}
    report["cases"].append(row)
    ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
    ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base+"/") and route.request.method=="GET" else route.abort())
    ctx.add_init_script(f"localStorage.setItem('mdis-theme',{json.dumps(theme)})")
    page=ctx.new_page();page.set_default_timeout(10000);page.set_default_navigation_timeout(10000)
    errors=[]; page.on("pageerror",lambda e: errors.append(str(e)))
    try:
     page.goto(base+"/support.html"); form=page.locator("#support-search-form")
     form.wait_for(state="visible",timeout=8000)
     assert page.locator("html").get_attribute("data-theme")==theme
     assert page.locator(".support-product").count()==6
     assert page.locator("#support-search-results").is_hidden()
     row["hero_height"]=page.locator(".support-hero").bounding_box()["height"]
     row["first_product_bottom"]=page.locator(".support-product").first.bounding_box()["y"]+page.locator(".support-product").first.bounding_box()["height"]
     row["page_height"]=page.locator("body").bounding_box()["height"]
     assert page.evaluate("document.documentElement.scrollWidth")<=width
     assert not page.locator(".support-hero").evaluate("(e)=>e.scrollHeight>e.clientHeight+1")
     results=[]
     for query,count in queries:
      row["step"]="search "+query
      field=page.locator("#support-search-query")
      field.fill(query);field.press("Enter")
      page.locator("#support-search-results").wait_for(state="visible")
      assert page.locator(".support-result-item").count()==count, f"{query}: {page.locator('.support-result-item').count()} expected {count}"
      assert page.locator("#support-results-heading").evaluate("(e)=>document.activeElement===e")
      assert page.evaluate("document.documentElement.scrollWidth")<=width
      if query=="5.5.2":
       actual=page.locator(".support-result-link").evaluate_all("(a)=>a.map(x=>x.getAttribute('href'))")
       assert set(actual)=={x["href"] for x in docs if "5.5.2" in x.get("detail","")}
       if engine=="chromium": page.screenshot(path=str(OUT/f"search-{width}-{theme}.png"),full_page=False)
       if engine=="chromium":
        row["step"]="PDF response from actual click"
        target=base+"/"+page.locator(".support-result-link").first.get_attribute("href")
        with ctx.expect_event("response",predicate=lambda response:response.url==target,timeout=10000) as event:
         page.locator(".support-result-link").first.click()
        response=event.value
        assert response.status in (200,206) and "application/pdf" in response.headers.get("content-type",""), f"PDF response {response.status}"
        row["pdf_http"]=response.status
        for other in ctx.pages:
         if other!=page: other.close()
      results.append([query,count])
      page.locator("#support-search-clear").click()
      assert page.locator("#support-search-results").is_hidden()
      assert field.input_value()=="" and field.evaluate("(e)=>document.activeElement===e")
     field=page.locator("#support-search-query");field.fill("обновление");field.press("Enter");assert page.locator(".support-result-item").count()>0
     page.locator("#support-search-clear").click()
     row["queries"]=results
     # Verify all 6 real catalogue links and rendered FAQ links with actual clicks.
     for index in range(6):
      row["step"]=f"catalogue {index}"
      link=page.locator(".support-product").nth(index)
      target=link.get_attribute("href");link.click();page.wait_for_url(base+"/"+target)
      assert page.locator("h1").count()==1
      page.go_back();page.locator("#support-search-form").wait_for(state="visible")
     for index in range(4):
      row["step"]=f"FAQ {index}"
      link=page.locator(".support-faq-link").nth(index)
      target=link.get_attribute("href");link.click();page.wait_for_url(base+"/"+target)
      assert page.locator("#"+target.split("#")[1]).count()==1
      page.go_back();page.locator("#support-search-form").wait_for(state="visible")
     row["step"]="contact"
     page.locator(".support-hero-actions a").click();page.wait_for_url("**/support.html#contact")
     mail=page.locator("#contact a[href^='mailto:support@mdis.ru?']").get_attribute("href")
     body=parse_qs(urlsplit(mail).query)["body"][0]
     fields=["Версия Phantom:","Операционная система:","Модель регистратора:","Типы линий:","Тип / модель платы:","АТС / версия:","Описание проблемы:","Когда появилась:","Что изменилось перед появлением:"]
     assert body.splitlines()[-9:]==fields
     assert urlsplit(mail).path=="support@mdis.ru"
     assert page.locator("#contact a[href='tel:+74957833379']").count()==1
     assert not errors,errors
     row["status"]="PASS";row["step"]="complete"
    except Exception as e:
     row["error"]=repr(e);page.screenshot(path=str(OUT/f"fail-{engine}-{width}-{theme}.png"))
    finally:ctx.close()
    print("SUPPORT_CASE "+json.dumps(row,ensure_ascii=False),flush=True)
  browser.close()
 # explicit fallback, network unavailable and no-JS
 browser=pw.chromium.launch()
 for nojs in (False,True):
  ctx=browser.new_context(java_script_enabled=not nojs,viewport={"width":375,"height":812})
  ctx.route("**/*",lambda route:route.abort() if "search-index.json" in route.request.url or not route.request.url.startswith(base+"/") else route.continue_())
  page=ctx.new_page();page.goto(base+"/support.html")
  if not nojs:page.locator("#support-search-unavailable").wait_for(state="visible")
  assert page.locator("#support-search-form").is_hidden()
  assert page.locator(".support-product").count()==6 and page.locator(".support-product").first.is_visible()
  page.locator(".support-product").first.click();page.wait_for_url("**/support-phantom-cross.html")
  ctx.close()
 report["fallback"]="PASS"
 browser.close()
server.shutdown()
(OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
n=sum(r["status"]=="PASS" for r in report["cases"])
print("SUPPORT_SUMMARY "+json.dumps({"passed":n,"total":len(report["cases"]),"sha256":hashlib.sha256((OUT/"report.json").read_bytes()).hexdigest()}),flush=True)
assert n==len(report["cases"])
