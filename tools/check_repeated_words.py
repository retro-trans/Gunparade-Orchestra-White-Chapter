"""Flag adjacent repeated English words in stripped exports, including line breaks."""
import re
from build import TR, load

WORD = re.compile(r"(?<![A-Za-z0-9'-])([A-Za-z]+(?:'[a-z]+)*)(?:\s|\\n|/n)+\1(?![A-Za-z0-9'-])", re.I)
SOUNDS = set("hee heh ha ho quack mew gwak kee hyo la nyah wa".split())
EXPECTED = {
    "10052:00f6c7": "paku", "10124:00f821": "paku", "10199:002b0e": "pari",
    "04227:0018c2": "aye", "04281:056f20": "aye", "10137:025f6b": "meow",
}


def warnings(key, line):
    for m in WORD.finditer(line):
        word = m[1].lower()
        if word not in SOUNDS and word != EXPECTED.get(key):
            yield word


def main():
    assert list(warnings('', "King's Game game!")) == ['game']
    assert list(warnings('', r"the\nthe")) == ['the']
    assert list(warnings('', "It is/nIS cold.")) == ['is']
    assert not list(warnings('', "%081A a hand. Heh heh. You you're"))
    seen = count = 0
    for folder in (TR, TR/'scripts'):
        for path in sorted(folder.glob('*.en.json')):
            for key, line in load(path).items():
                seen += 1
                for word in warnings(key, line):
                    print(path.name, key, word)
                    count += 1
    print(seen, 'export rows checked,', count, 'repetitions to review')


if __name__ == '__main__':
    main()
