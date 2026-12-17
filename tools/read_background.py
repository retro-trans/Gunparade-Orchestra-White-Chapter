"""Extract a GPO-BUFF indexed background to a local RGB preview."""
import argparse
import struct
from PIL import Image
from build import SRC, slot


def event_tiles(data):
    """Read the two tiled UFF screen layouts found in the ending scenes."""
    layouts = {363732: (2532, 640, 448), 498568: (3208, 768, 512)}
    if (len(data) not in layouts or data[:8] != b'UFF File'
            or b'UFF_TEXTURE\0' not in data[:756]):
        raise ValueError('Unsupported UFF screen')
    start, width, height = layouts[len(data)]
    count = width * height // 4096
    out = bytearray(struct.pack('<8sHHI48x', b'GPO-BUFF', width, height, count))
    for index in range(count):
        offset = start + index * 5160
        row, col = divmod(index, width // 64)
        header = struct.unpack_from('<9I', data, offset)
        if (header != (25+index, 0, 0, 25+index, 64, 64, col*64, row*64, 1024)
                or struct.unpack_from('<I', data, offset+4132)[0] != 256):
            raise ValueError(f'Unexpected UFF tile {index}')
        out.extend(data[offset+36:offset+4132])
        out.extend(data[offset+4136:offset+5160])
    return out


def decode(data):
    if data[:8] == b'UFF File':
        data = event_tiles(data)
    magic, width, height, count = struct.unpack_from('<8sHHI', data)
    # 2B14A declares 447 lines but stores only six complete tile rows.
    # Preview only the supplied pixels. Do not pad or edit the source.
    if (width, height, count) == (640, 447, 60):
        height = 384
    if (magic != b'GPO-BUFF' or not count or width % 64 or height % 64
            or width * height != count * 4096 or len(data) != 64 + count * 5120):
        raise ValueError('Expected a tiled indexed GPO-BUFF member')
    rgb = bytearray(width * height * 3)
    columns = width // 64
    # PS2 CSM1 swaps palette address bits 3 and 4.
    order = [(i & 231) | ((i & 8) << 1) | ((i & 16) >> 1) for i in range(256)]
    for tile in range(count):
        p = 64 + tile * 5120
        clut = data[p+4096:p+5120]
        colors = [clut[4*i:4*i+3] for i in order]
        ty, tx = divmod(tile, columns)
        for y in range(64):
            start = 3 * ((64*ty+y)*width+64*tx)
            rgb[start:start+192] = b''.join(colors[b] for b in data[p+64*y:p+64*y+64])
    return Image.frombytes('RGB', (width,height), bytes(rgb))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('members', type=int, nargs='+')
    args = parser.parse_args()
    for member in args.members:
        image = decode(slot(member))
        path = SRC / f'bg-{member}.png'
        image.save(path)
        print(member, image.size, path)
