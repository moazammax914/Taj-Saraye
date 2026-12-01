"""Find the page of every heading in a PDF render and write toc.json (used for the contents page).
Usage: python tocgen.py report.pdf   (run in the folder that holds content.js's results.json)"""
import json
import os
import subprocess
import sys

import pymupdf

pdf = sys.argv[1]
tools = os.path.dirname(os.path.abspath(__file__))
js = ("const {REPORT}=require(String.raw`" + os.path.join(tools, "content.js") + "`);"
      "console.log(JSON.stringify(REPORT.filter(b=>b.t==='h1'||b.t==='h2').map(b=>b.text).concat(['References'])))")
heads = json.loads(subprocess.check_output(["node", "-e", js]))
doc = pymupdf.open(pdf)
toc = {}
for h in heads:
    for i in range(2, len(doc)):  # skip title page and contents page
        if h in [l.strip() for l in doc[i].get_text().splitlines()]:
            toc[h] = i + 1
            break
    else:
        print("NOT FOUND:", h)
json.dump(toc, open("toc.json", "w"), indent=1)
print(len(doc), "pages;", len(toc), "headings located")
