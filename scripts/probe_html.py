"""ページのHTMLの一部をログに出す（Actions）。引数: URL 正規表現"""
import re, sys, urllib.request
b = urllib.request.urlopen(urllib.request.Request(sys.argv[1], headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "replace")
for m in re.finditer(sys.argv[2], b):
    print("----", b[max(0, m.start() - 400): m.end() + 400].replace("\n", " "))
