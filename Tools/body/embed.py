"""Put the packed body model into App/index.html."""
import re
import sys
from pathlib import Path

page = Path(__file__).resolve().parents[2] / 'App/index.html'
data = Path(sys.argv[1]).read_text()
text = page.read_text()
block = '<!-- prettier-ignore -->\n    <script id="bodyData" type="application/json">' + data + '</script>'
text, found = re.subn(r'<!-- prettier-ignore -->\s*<script id="bodyData".*?</script>', lambda _: block, text, flags=re.S)
if not found:
    text = text.replace('    <script>\n', '    ' + block + '\n    <script>\n', 1)
page.write_text(text)
