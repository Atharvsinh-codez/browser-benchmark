from pathlib import Path
import json, html, re
from urllib.request import urlopen

base = Path("fixtures")
base.mkdir(exist_ok=True)
for i in range(1, 6):
    path = base / f"{i}.src"
    data = path.read_bytes() if path.exists() else urlopen(f"https://books.toscrape.com/catalogue/page-{i}.html", timeout=20).read()
    text = data.decode()
    items = re.findall(r'<article class="product_pod">.*?</article>', text, re.S)
    assert len(items) == 20
    expected = [[html.unescape(re.search(r'<h3><a [^>]+title="([^"]+)"', item)[1]),
                 re.search(r'class="price_color">([^<]+)', item)[1]] for item in items]
    text = re.sub(r'<script\b.*?</script>|<(?:img|link)\b[^>]*>', '', text, flags=re.S|re.I)
    assert not re.search(r'\bsrc=|<script|<iframe',text,re.I)
    (base / f"{i}.html").write_text(text)
    (base / f"{i}.json").write_text(json.dumps(expected,ensure_ascii=False))
