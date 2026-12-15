#!/usr/bin/env python3
"""Deterministic zero-credit checks, run daily by GitHub Actions.
Facts + internal links + eBay liveness + prayer API. Agent wakes only on failure."""
import pathlib, sys, re, json, urllib.request
root = pathlib.Path(__file__).parent.parent
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok: fails.append(name)

idx = (root/'index.html').read_text()
must = ['647-628-4019','$30','$40','$60','$80','$65','Milton','Mississauga','Oakville',
        'Burlington','Georgetown','Acton','Brampton','Etobicoke','Hamilton','women',
        'cash or e-Transfer after your session']
check('paired-surface facts', all(m in idx for m in must), str([m for m in must if m not in idx]))
# RMT/physiotherapy only inside explicit negated disclaimer is approved wording
scrubbed=idx.replace('not registered physiotherapy or RMT treatment','').replace('does not provide registered physiotherapy or RMT treatment','')
check('no banned claims', not any(w in scrubbed for w in ['RMT','physiotherapist','$45']))
for f in ['index.html','book.html','faq.html','heavenly.html','contact.html','waitlist.html','feedback.html']:
    check('exists '+f, (root/f).exists())
    if f not in ('heavenly.html','contact.html','waitlist.html','feedback.html'):
        check('payment wording '+f, 'cash or e-Transfer after your session' in (root/f).read_text())

# internal links resolve to files in repo
links = set()
for p in root.glob('*.html'):
    links |= set(re.findall(r'href="([a-z0-9\-]+\.html)"', p.read_text()))
missing = [l for l in sorted(links) if not (root/l).exists()]
check('internal links', not missing, str(missing))

# eBay listings present on product pages + live (network fail-soft: warn only)
listings = {'product-shower-caddy.html':'198864780626','product-resistance-bands.html':'198864781031',
            'product-trunk-organizer.html':'198865488586'}
prices={'product-shower-caddy.html':'C$34.99','product-resistance-bands.html':'C$39.19','product-trunk-organizer.html':'C$30.79'}
for f, item in listings.items():
    check('listing id '+f, item in (root/f).read_text())
    check('price '+f, prices[f] in (root/f).read_text(), prices[f])
    try:
        req = urllib.request.Request(f'https://www.ebay.ca/itm/{item}', headers={'User-Agent':'Mozilla/5.0'})
        code = urllib.request.urlopen(req, timeout=15).status
        check('ebay live '+item, code == 200, str(code))
    except Exception as e:
        print('WARN ebay live', item, type(e).__name__, e)  # bot-block != dead listing

# prayer API snapshot (Milton ISNA Hanafi) printed to Actions log
try:
    url = 'https://api.aladhan.com/v1/timingsByCity?city=Milton&country=Canada&method=2&school=1'
    resp = json.load(urllib.request.urlopen(url, timeout=15))['data']
    data = resp['timings']
    five = {k: data[k] for k in ['Fajr','Dhuhr','Asr','Maghrib','Isha']}
    check('prayer api', all(five.values()), json.dumps(five))
    dd, mm, yyyy = resp['date']['gregorian']['date'].split('-')
    (root/'prayer.json').write_text(json.dumps({'date':f'{yyyy}-{mm}-{dd}','city':'Milton','method':'ISNA','asr':'Hanafi','timings':five},indent=2)+'\n')
    print('prayer.json snapshot written')
except Exception as e:
    print('WARN prayer api', type(e).__name__, e)

# SEO guard (2026-12-14): canonical+description every page; no false free-shipping
for pth in sorted(root.glob('*.html')):
    t=pth.read_text()
    check('canonical '+pth.name, 'rel="canonical"' in t)
    check('meta description '+pth.name, 'name="description"' in t)
    if pth.name in ('heavenly.html','product-shower-caddy.html','product-trunk-organizer.html'):
        check('no false free-shipping '+pth.name, not re.search(r'free (US )?shipping|free delivery', t, re.I))

print('RESULT', 'FAIL '+str(fails) if fails else 'PASS all deterministic checks')
sys.exit(1 if fails else 0)
