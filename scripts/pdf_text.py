"""確認用：PDFの文字を data/raw/links/{name}.txt に書き出す。 pdf_text <name> <url...>"""
import sys, urllib.request, fitz, os
os.makedirs("data/raw/links", exist_ok=True)
name, urls = sys.argv[1], sys.argv[2:]
with open(f"data/raw/links/{name}.txt", "w") as f:
    for u in urls:
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            doc = fitz.open(stream=b, filetype="pdf")
            f.write(f"=== {u}\n" + "\n".join(f"--- p{i}\n" + p.get_text() for i, p in enumerate(doc)) + "\n")
        except Exception as e:
            f.write(f"=== {u}\nNG {e}\n")
