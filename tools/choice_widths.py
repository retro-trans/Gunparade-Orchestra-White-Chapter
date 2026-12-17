"""Rank long English answers for cursor-off checks. Widths are not clipping verdicts."""
import argparse
from collections import Counter
from itertools import combinations
from os.path import commonprefix
import re
from build import WORK, TR, VERSION, load, dump, measured, slot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    metrics = load(WORK/'ui'/f'build-{VERSION}.json')['metrics']
    widths = {}
    groups = Counter()
    ranked = []
    for path in sorted(TR.rglob('*choices.en.json')):
        for key, value in load(path).items():
            if '%' in value or not value.isascii():
                continue
            width = measured(value, *metrics)[1]
            widths[key] = width
            if width > 200 or len(value) > 20:
                groups[path.name] += 1
                ranked.append(dict(id=key, text=value, width=width, file=path.name,
                                   characters=len(value), over_20=len(value)>20))
    answers = load(TR/'scripts/event-choices.en.json')
    prompts = load(TR/'scripts/event-prompts.en.json')
    pairs = []
    for member in sorted({int(k[:5]) for k in prompts}):
        data = re.sub(rb'#[^\r\n]*', lambda m: b' '*len(m[0]), slot(member))
        def positions(values):
            return {int(k[6:], 16): k for k in values if int(k[:5]) == member}
        options = positions(answers)
        for pos, prompt in positions(prompts).items():
            start = data.rfind(b'\n', 0, pos)+1
            if not data[start:pos].lstrip().startswith(b'select2('):
                continue
            end = start + re.search(rb'\)\s*;', data[start:start+1024]).end()
            keys = [k for p, k in sorted(options.items()) if start <= p < end]
            for a, b in combinations(keys, 2):
                prefix = commonprefix([answers[a], answers[b]])
                pairs.append(dict(prompt=prompt, ids=[a,b], shared=measured(prefix,*metrics)[1]))
    pairs.sort(key=lambda p: -p['shared'])
    ranked.sort(key=lambda x: -x['width'])
    report = dict(metrics_version=VERSION, note='Working exports. Ueda menu abbreviates ASCII answers over 20 characters. Width over 200 pixels is a separate visual review flag.',
                  over_20=sum(p['over_20'] for p in ranked),
                  measured=len(widths), by_file=dict(groups), candidates=ranked,
                  literal_event_pairs=len(pairs), shared_prefixes=[p for p in pairs if p['shared']])
    print(len(widths), len(ranked), len(pairs), pairs[:2])
    if args.write:
        dump(WORK/'ui'/'choice-widths-working.json', report)


if __name__ == '__main__':
    main()
