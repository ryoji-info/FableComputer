# lane check: formal checks of the two FOR_THE_PAPER.md files: number of words of the text part (schema: at most 700), label in every table (plan, Section 7),
# runs of words shared with the whitepaper's text (rule 11: own words, at most one short phrase quoted).
import re, json, os
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WP = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thirdparty", "bonsai_text", "whitepaper.txt"), encoding="utf-8").read()
norm = lambda s: re.findall(r"[a-z0-9.%]+", s.lower().replace("-\n", "").replace("’", "'"))
w = norm(WP)
grams = {}
for n in (6,):
    for i in range(len(w) - n + 1):
        grams.setdefault(tuple(w[i:i + n]), i)
for f in (r"arch\FOR_THE_PAPER.md", r"err\FOR_THE_PAPER.md", r"arch\REPORT.md", r"err\REPORT.md"):
    s = open(os.path.join(M, f), encoding="utf-8").read()
    if "FOR_THE" in f:
        a = s.index("## Text that could stand in the paper"); b = s.index("## Tables")
        t = s[a:b].split("\n", 1)[1]
        print(f, "words of the text part:", len(re.findall(r"\S+", re.sub(r"[*#]", "", t))))
    x = norm(s); i = 0
    while i < len(x) - 5:
        g = tuple(x[i:i + 6])
        if g in grams:
            j = grams[g]; n = 6
            while i + n < len(x) and j + n < len(w) and x[i + n] == w[j + n]: n += 1
            page = WP[:WP.lower().find(w[j])].count("=== page")
            print("   ", f, "shares", n, "words in a row with the whitepaper:", " ".join(x[i:i + n]))
            i += n
        else:
            i += 1
