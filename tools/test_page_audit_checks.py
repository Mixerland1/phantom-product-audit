import tempfile
import unittest
from pathlib import Path
from page_audit_checks import classify_link, static_inventory, Document, TYPO

class AuditChecksTest(unittest.TestCase):
    def test_inventory_and_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"news.html").write_text('<title>News</title><meta name="description" content="D"><a href="other.html#ok">one</a><a href="other.html#js">two</a><a href="missing.html">bad</a>',encoding="utf-8")
            (root/"other.html").write_text('<title>News</title><meta name="description" content="D"><p id="ok">text</p><a href="news.html#x">n</a>',encoding="utf-8")
            result=static_inventory(root,"news.html")
            self.assertEqual(result["duplicate_title"],["other.html"])
            self.assertEqual(result["duplicate_description"],["other.html"])
            self.assertEqual(len(result["inbound"]),1)
            self.assertEqual([x.get("anchor_static") for x in result["outgoing"]],["found","needs_render",None])
            self.assertEqual(result["outgoing"][-1]["status"],"missing_file")
            self.assertEqual(classify_link(root,"news.html","https://example.org/a")["status"],"external_not_checked")
            self.assertEqual(classify_link(root,"news.html","mailto:a@example.invalid")["status"],"non_http")
            self.assertEqual(classify_link(root,"news.html","/%2e%2e/secret")["status"],"outside_checkout")
            self.assertEqual(Document('<a name="legacy"></a>').ids,{"legacy"})

    def test_typography_in_browser(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            try:
                page=browser.new_page(viewport={"width":320,"height":800})
                page.set_content("""<main><h3 id="broken">Переговоры теперь<br style="display:none">можно читать</h3>
                <p id="unit">2025 году, 64 канала, 10 МБ, 5&nbsp;МБ, 1 годовой</p>
                <p id="dash">Текст — пример</p><p id="space">В статье</p></main>""")
                result=page.evaluate(TYPO)
                self.assertEqual(len(result["hiddenBrJoins"]),1)
                units=[c for c in result["candidates"] if c["rule"]=="number_unit_space" and c["id"]=="unit"]
                self.assertEqual(len(units),1)
                self.assertEqual(units[0]["count"],3)
                self.assertTrue(any(c["rule"]=="long_dash" and c["id"]=="dash" for c in result["candidates"]))
                self.assertTrue(any(c["rule"]=="short_word_space" and c["id"]=="space" for c in result["candidates"]))
            finally:
                browser.close()

if __name__=="__main__":
    unittest.main()
