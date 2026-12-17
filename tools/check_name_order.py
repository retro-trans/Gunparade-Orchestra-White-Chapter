"""Find reversed two-word names in English exports, including caption breaks."""
import re
from build import WORK, TR, load


def main():
    glossary = WORK/'glossary'
    terms = load(glossary/'terms.json')
    names = [c['en'] for file in ('characters', 'guests')
             for c in load(glossary/(file+'.json'))['characters']]
    for key in ('locations', 'organizations'):
        names.extend(terms[key].values())
    pairs = {' '.join(reversed(n.split())).lower(): n
             for n in names if len(n.split()) == 2}
    pattern = re.compile(r'\b(?:'+'|'.join(map(re.escape, sorted(pairs)))+r')\b', re.I)
    assert pairs['fortress kumamoto'] == 'Kumamoto Fortress'
    assert pattern.search('to Fortress Kumamoto.')
    count = hits = 0
    for folder in (TR, TR/'scripts'):
        for path in sorted(folder.glob('*.en.json')):
            for key, line in load(path).items():
                count += 1
                normalized = ' '.join(line.replace('/n',' ').replace('\\n',' ').split())
                for m in pattern.finditer(normalized):
                    print(key, m[0], 'expected', pairs[m[0].lower()])
                    hits += 1
    print(len(pairs), 'two-word terms,', count, 'rows,', hits, 'candidates')


if __name__ == '__main__':
    main()
