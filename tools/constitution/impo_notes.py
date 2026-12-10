"""IMPO's notes on the articles of the Constitution -> constitucion/notes.json.

    python -X utf8 tools/constitution/impo_notes.py SRC_HTML OUT_JSON [--download]

--download fetches https://www.impo.com.uy/bases/constitucion/1967-1967 (the Constitution as IMPO, the official
publisher, presents it) into SRC_HTML. The script reads each article's "Notas:" block (the wording source, e.g. "La
redacción de este artículo fue dada por la Reforma Constitucional, aprobada por plebiscito de fecha 8 de diciembre
de 1996.", the laws that regulate or interpret it, and cross references), joins it into one line, and writes
{"status": [...], "notes": [{"provision": "Artículo N", "note": "...", "source": URL}, ...]} in article order; the
"status" entries (transitional provisions B and R, spent by their own fixed dates) are kept from OUT_JSON if present. It checks
that every article from 1 to 332 was read once and prints how many carry a note.
"""
import html, json, re, sys, urllib.request

URL = 'https://www.impo.com.uy/bases/constitucion/1967-1967'


def main(src, out):
    if '--download' in sys.argv:
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
        open(src, 'wb').write(urllib.request.urlopen(req, timeout=60).read())
    s = open(src, 'rb').read().decode('cp1252')
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s))
    lines = [l.strip() for l in t.split('\n')]
    seen, notes, cur, buf, on = [], [], None, [], False

    def flush():
        if cur is not None and buf:
            note = re.sub(r'\s+([.,;)])', r'\1', ' '.join(buf))
            note = re.sub(r'\(\s+', '(', ' '.join(note.split()))
            notes.append({'provision': f'Artículo {cur}', 'note': note, 'source': URL})
    for l in lines:
        m = re.fullmatch(r'Artículo (\d+)', l)
        if m or l.startswith('DISPOSICIONES TRANSITORIAS') or l.startswith('Referencias al artículo'):
            flush(); buf, on = [], False
            if m:
                cur = int(m.group(1)); seen.append(cur)
            elif l.startswith('DISPOSICIONES TRANSITORIAS'):
                cur = None
            continue
        if l == 'Notas:':
            on = True; continue
        if on and l and l != '(*)':
            buf.append(l)
    flush()
    assert seen == list(range(1, 333)), (len(seen), seen[:5])
    import os
    status = json.load(open(out, encoding='utf-8')).get('status', []) if os.path.exists(out) else []
    json.dump({'status': status, 'notes': notes}, open(out, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=2)
    print(f'332/332 articles read; {len(notes)} carry a note')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
