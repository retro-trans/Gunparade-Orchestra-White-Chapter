"""Compare a PCSX2 state's resident GPOPACK1 index with the current disc."""
import argparse
from pathlib import Path
from zipfile import ZipFile
from build import OUT, TABLE, archive, readat


def compare(state, iso):
    with iso.open('rb') as f:
        entries = archive(f)
        table = readat(f, TABLE, 474256)
    with ZipFile(state) as z:
        ram = z.read('eeMemory.bin')
    start = ram.find(table[:32])
    if start < 0 or ram.find(table[:32], start+1) >= 0:
        raise ValueError('No unique resident archive index')
    saved = ram[start:start+len(table)]
    if saved == table:
        print(state.name, 'archive index matches', iso.name, '(resident scripts not checked)')
        return True
    for entry in entries:
        p = entry.toc
        if saved[p:p+20] != table[p:p+20]:
            length = int.from_bytes(saved[p+12:p+16], 'little')
            print(entry.id, entry.name, 'length in state', length, 'on disc', entry.length)
    print(state.name, 'archive index differs. Use a clean boot for testing.')
    return False


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('state', type=Path)
    parser.add_argument('--iso', type=Path, default=OUT)
    args = parser.parse_args()
    raise SystemExit(0 if compare(args.state, args.iso) else 1)
