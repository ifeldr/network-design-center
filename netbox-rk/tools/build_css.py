"""Ricava rk.css dal foglio di stile del simulatore: regole dell'armadio, degli apparati, delle marche e della vista 3D,
con ogni selettore limitato al contenitore .ndc (così non tocca lo stile di NetBox)."""
import re, sys
src = open(sys.argv[1], encoding='utf8').read().split('\n')
extra = open(sys.argv[2], encoding='utf8').read()
L = lambda a, b: '\n'.join(src[a - 1:b])
start3d = next(i for i, l in enumerate(src, 1) if l.startswith('/* vista 3D */'))
end3d = next(i for i in range(start3d, len(src) + 1) if src[i - 1].startswith('@media (prefers-reduced-motion:reduce){.r3-cam'))
blocks = [L(162, 182), L(196, 243), L(251, 251), L(254, 269), L(start3d, end3d)]
skip = re.compile(r'^\.(preview|dragghost|barra-flott|zoom|scala|chips|chip|sotto-t|card)\b|^\.it\.drag')


def scope(css):
    out, i = [], 0
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    while i < len(css):
        j = css.find('{', i)
        if j < 0:
            break
        sel = css[i:j].strip()
        if sel.startswith('@media'):
            depth, k = 1, j + 1
            while depth:
                depth += {'{': 1, '}': -1}.get(css[k], 0); k += 1
            out.append(sel + '{' + scope(css[j + 1:k - 1]) + '}'); i = k; continue
        k = css.find('}', j)
        body = css[j + 1:k]
        sels = [s.strip() for s in sel.split(',') if s.strip() and not skip.match(s.strip())]
        if sels:
            out.append(','.join('.ndc ' + s for s in sels) + '{' + body + '}')
        i = k + 1
    return '\n'.join(out)


print('/* Generato da tools/build_css.py a partire da assets/rack-designer/rack-designer.css del Network Design Center. */')
print(scope('\n'.join(blocks)))
print(extra)
