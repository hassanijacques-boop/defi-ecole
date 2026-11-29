# -*- coding: utf-8 -*-
"""Reconstruit index.html de Defi Ecole avec tous les defis."""
import json, re, sys
sys.path.insert(0, '/workspace/defi')
import defis, defis2, defis3, defis4, defis5, defis6, defis7, defis8, defis9, defis10

D = defis.D + defis2.D2 + defis3.D3 + defis4.D4 + defis5.D5 + defis6.D6 + defis7.D7 + defis8.D8 + defis9.D9 + defis10.D10
BADGES = defis.BADGES + defis3.BADGES3

# verifications
ids = [x["id"] for x in D]
assert len(ids) == len(set(ids)), "ids en double : " + str([i for i in ids if ids.count(i) > 1])
for x in D:
    for q in x["qs"]:
        if not isinstance(q[2], int):
            q[2] = int(q[2])
import hashlib

def shuffle_det(choix, bonne, seed):
    """Melange les choix de facon deterministe (stable pour une meme question)."""
    n = int(hashlib.md5(seed.encode("utf-8")).hexdigest()[:8], 16)
    idx = list(range(len(choix)))
    for i in range(len(idx)-1, 0, -1):
        n = (n * 1103515245 + 12345) & 0x7FFFFFFF
        j = n % (i+1)
        idx[i], idx[j] = idx[j], idx[i]
    nouveaux = [choix[i] for i in idx]
    return nouveaux, idx.index(bonne)

for x in D:
    for q in x["qs"]:
        bonne = int(q[2])
        choix, nb = shuffle_det(list(q[1]), bonne, x["id"] + "|" + str(q[0]))
        q[1] = choix
        q[2] = nb

    assert len(x["qs"]) >= 3, x["id"]
    for q in x["qs"]:
        assert len(q) == 4, (x["id"], q[0])
        assert len(q[1]) == 3, (x["id"], q[0])
        assert 0 <= q[2] <= 2, (x["id"], q[0])

tpl = open('/workspace/defi/template.html', encoding='utf-8').read()
html = tpl.replace("__DEFIS__", json.dumps(D, ensure_ascii=False, separators=(",", ":")))
html = html.replace("__NIVEAUX__", json.dumps(defis.NIVEAUX, ensure_ascii=False, separators=(",", ":")))
html = html.replace("__BADGES__", json.dumps(BADGES, ensure_ascii=False, separators=(",", ":")))

if 'class="tubebar"' not in html:
    old = open('/workspace/defi/index.html', encoding='utf-8').read()
    m = re.search(r'(<style>\n\.tubebar.*?</nav>)', old, re.S)
    if m:
        html = html.replace("<body>", "<body>\n" + m.group(1), 1)
if "serviceWorker" not in html:
    old = open('/workspace/defi/index.html', encoding='utf-8').read()
    m = re.search(r'(<link rel="manifest".*?</script>)', old, re.S)
    if m:
        html = html.replace("</head>", m.group(1) + "</head>", 1)

open('/workspace/defi/index.html', 'w', encoding='utf-8').write(html)
print("défis:", len(D), "| questions:", sum(len(x["qs"]) for x in D), "| badges:", len(BADGES))
import collections
print(collections.Counter(x["nv"] for x in D))
print("matières:", len(set(x["m"] for x in D)))
print("taille:", len(html))
