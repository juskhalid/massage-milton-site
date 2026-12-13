import pathlib,sys
root=pathlib.Path(__file__).parent.parent
idx=(root/'index.html').read_text()
must=['647-628-4019','$30','$40','$60','$80','$65','Milton','Mississauga','Oakville','Burlington','Georgetown','Acton','Brampton','Etobicoke','Hamilton','women','cash or e-Transfer after your session']
missing=[m for m in must if m not in idx]
bad=[w for w in ['RMT','physiotherapist','$45'] if w in idx]
for f in ['index.html','book.html','faq.html','heavenly.html','contact.html']:
    assert 'cash or e-Transfer after your session' in (root/f).read_text() or f in ('heavenly.html','contact.html'), f+' payment wording'
    assert (root/f).exists(), f
print('FAIL missing',missing,'bad',bad) if missing or bad else print('PASS paired-surface facts: phone/prices/areas/women-only, no RMT/$45')
sys.exit(1 if missing or bad else 0)
