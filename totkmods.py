#!/usr/bin/env python3
"""Picture mods for The Legend of Zelda: Tears of the Kingdom - Nintendo Switch 2 Edition 1.4.3, as code patches, a cheat file and changed game data.

    totkmods.py picture 3840x2160 --romfs <RomFS.img> --nxnative <checkout> --out <mods folder>
    totkmods.py code --out <mods folder>        every code-only mod, as .pchtxt and .ips patches and as one cheat file
    totkmods.py check <main image>              compare every patched address with the game's own code

`code` needs no game file. `picture` reads two data files from your own dump and writes changed copies; do not share those copies.
The addresses below are offsets in main of build 6FC84352F8FF2990 (1.4.3). Any other build is refused by its build ID.
"""
import argparse, struct, sys
from pathlib import Path

BUILD = '6fc84352f8ff29908d3e708f11be183a'
TITLE = 'Tears of the Kingdom Switch 2 Edition 1.4.3'

# New code goes into the zero padding between the end of .text and .rodata, one fixed range per mod, so that all of them can be used together
PAD, PAD_END = 0x2c9b3a0, 0x2c9c000
AT_DETAIL, AT_PICTURE, AT_LAYER, AT_GRASS, AT_SCALE, AT_SHARP = 0x2c9b3a0, 0x2c9b500, 0x2c9b6c0, 0x2c9b700, 0x2c9b960, 0x2c9b9a0
NOP = 0xd503201f


def bits(f): return struct.unpack('<I', struct.pack('<f', f))[0]
def rel(op, at, to): return op | (((to - at) >> 2) & 0x3ffffff)
def b(at, to): return rel(0x14000000, at, to)
def bl(at, to): return rel(0x94000000, at, to)
def movw(rd, v): return [0x52800000 | (v & 0xffff) << 5 | rd, 0x72a00000 | (v >> 16) << 5 | rd]   # mov + movk of a 32-bit value
def ldr_s(rt, rn, off): return 0xbd400000 | (off // 4) << 10 | rn << 5 | rt


class Patch:
    """The words one mod writes. `old` is what the game has there, None for padding"""
    def __init__(self, name, title, restart=False): self.name, self.title, self.restart, self.words = name, title, restart, []
    def put(self, at, new, old, note=''): self.words.append((at, new, old, note))
    def block(self, at, words, limit, note):
        assert at >= PAD and at + 4 * len(words) <= limit <= PAD_END, (self.name, hex(at))
        for i, w in enumerate(words): self.put(at + 4 * i, w, None, note if i == 0 else '')
        return at + 4 * len(words)

    def pchtxt(self):
        out = [f'// {TITLE}: {self.title}', f'@nsobid-{BUILD}', '@flag offset_shift 0x100', '@enabled']
        return '\n'.join(out + [f'{a:08X} {struct.pack("<I", n).hex().upper()}' + (f'  // {t}' if t else '') for a, n, _, t in self.words]) + '\n'

    def ips(self):
        """The same words as an IPS32 file, which Atmosphere reads itself: offsets count from the NSO header (0x100), one record per run of neighbouring words"""
        out, runs = b'IPS32', []
        for a, n, _, _ in sorted(self.words):
            if runs and runs[-1][0] + len(runs[-1][1]) == a: runs[-1][1] += struct.pack('<I', n)
            else: runs.append([a, bytearray(struct.pack('<I', n))])
        for a, d in runs: out += struct.pack('>IH', a + 0x100, len(d)) + bytes(d)
        return out + b'EEOF'

    def cheat(self):
        """An on / off pair. New code is written before the branches that lead to it; off puts the game's own words back and leaves the padding"""
        line = lambda a, w: f'04000000 {a:08X} {w:08X}'
        on = [line(a, n) for a, n, old, _ in self.words if old is None] + [line(a, n) for a, n, old, _ in self.words if old is not None]
        off = [line(a, old) for a, _, old, _ in self.words if old is not None]
        title = self.title + (' (restart the game)' if self.restart else '')   # the game reads these once at its start
        return '\n'.join([f'[{title} - on]', *on, '', f'[{title} - off]', *off, ''])


# ---- Full resolution at all times. The game's controller asks one function for a lower size step; its answer falls through to "none" instead of returning
def full_resolution():
    p = Patch('full-resolution', 'Always full resolution')
    p.put(0x6b92d4, NOP, 0xd65f03c0, 'ret -> nop: continues into mov w0, #-1; ret (no smaller step)')
    return p


# ---- Render scale: the function that sizes each 3D view, its two multiplies
def render_scale(percent):
    p, at, back = Patch(f'render-scale-{percent}', f'Render scale {percent}%'), AT_SCALE, 0x8682c8
    code = [0x1e240840, 0x1e250861, *movw(9, bits(percent / 100)), 0x1e270126,   # fmul s0,s2,s4; fmul s1,s3,s5; s6 = scale
            0x1e260800, 0x1e260821, 0x1e241006, 0x1e270104]                      # fmul s0,s0,s6; fmul s1,s1,s6; fmov s6,#8.0; fmov s4,w8
    p.block(at, code + [b(at + 4 * len(code), back)], AT_SHARP, 'both sides of the view x the scale')
    p.put(0x8682b8, b(0x8682b8, at), 0x1e240840, 'b stub')
    return p


# ---- Model detail: the game picks a model's detail level from depth + bias; the depth is divided by k at each of the 12 places
DETAIL_SITES = ((0x028e16c, 0x1e212800), (0x028f070, 0x1e212800), (0x028fc70, 0x1e212800), (0x0291278, 0x1e212800), (0x02914e4, 0x1e212800), (0x1f71db4, 0x1e212800),
                (0x294d3d8, 0x1e232842), (0x294ef00, 0x1e212800), (0x294f92c, 0x1e212800), (0x29517ec, 0x1e212800), (0x2951bb8, 0x1e212800), (0x295c694, 0x1e212800))
def model_detail(k):
    imm8 = {2: 0x60, 4: 0x50, 8: 0x40}[k]   # fmov's encoding of 1/k
    p = Patch(f'model-detail-{k}x', f'Model detail {k}x as far')
    for i, (site, add) in enumerate(DETAIL_SITES):
        d, n, m, at = add & 31, add >> 5 & 31, add >> 16 & 31, AT_DETAIL + 20 * i
        p.block(at, [0x3c9f0fff, 0x1e201000 | imm8 << 13 | 31, 0x1f000000 | 31 << 16 | m << 10 | n << 5 | d, 0x3cc107ff, b(at + 16, site + 4)],   # q31 is kept on the stack
                AT_PICTURE, f's{d} = s{n} / {k} + s{m}')
        p.put(site, b(site, at), add, 'b stub')
    return p


# ---- Grass distance: grass and two other plant systems divide their distances by the view's detail factor, loaded at these 25 places
GRASS_SITES = ((0x0175858, 0xbd404d40), (0x0db1690, 0xbd404d00), (0x0e9c2bc, 0xbd404d00), (0x0e9e96c, 0xbd404d00), (0x0ea102c, 0xbd404d00), (0x0ea36c8, 0xbd404d41),
               (0x0ea3f4c, 0xbd404d41), (0x0ea5638, 0xbd404d40), (0x0ea596c, 0xbd404d08), (0x0ea5bdc, 0xbd404d44), (0x0ea702c, 0xbd404d23), (0x0ea7850, 0xbd404d00),
               (0x1f902f8, 0xbd404d01), (0x1f90494, 0xbd404d60), (0x1f90fcc, 0xbd404d01), (0x1f9116c, 0xbd404d40), (0x1f91a88, 0xbd404d00), (0x1f91f60, 0xbd404d60),
               (0x1f9282c, 0xbd404d01), (0x1f929d8, 0xbd404d00), (0x1f9441c, 0xbd404d01), (0x1f944f0, 0xbd404d01), (0x1f945c4, 0xbd404d01), (0x1f94a64, 0xbd404d05),
               (0x1f94ce4, 0xbd404d60))
def grass_distance(times):
    imm8 = {1.5: 0x78, 2: 0x00}[times]   # fmov's encoding of 1.5 and 2.0
    p = Patch(f'grass-{times}x', f'Grass {times}x as far')
    for i, (site, load) in enumerate(GRASS_SITES):
        t, at = load & 31, AT_GRASS + 24 * i
        p.block(at, [load, 0x3c9f0fff, 0x1e201000 | imm8 << 13 | 31, 0x1e201800 | 31 << 16 | t << 5 | t, 0x3cc107ff, b(at + 20, site + 4)], AT_SCALE, f's{t} / {times}')
        p.put(site, b(site, at), load, 'b stub')
    return p


# ---- Sharper textures: the function that builds the engine's samplers loads a detail bias from the sampler's description (x24) just before it passes it on. A lower bias
# picks finer versions of a texture. Only samplers for surface textures get it: they repeat, filter linearly and have mip levels, without depth comparison or min / max.
# The others must keep theirs: with a bias on every linear sampler, images read at a set blur level changed too and shadows turned brown
SHARP = {'sharper': (0xe0, -0.5), 'sharpest': (0xf0, -1.0)}   # fmov's encoding, the bias
def textures(how):
    (imm8, bias), site, load = SHARP[how], 0x2fabf8, 0xbd401b00
    p = Patch(f'textures-{how}', f'Textures {how}', restart=True)
    code = [load, 0xb9401f10, 0x72101e1f, 'eq', 0x12085e10, *movw(17, 0x01000101), 0x6b11021f, 'ne',   # s0 = bias; a mip filter; mag and min filter linear, repeats
            0x79404f10, 'bit0', 0x39409310, 'set',                                                     # no comparison; no min / max
            0x2d420b01, 0x1e2703e3, 0x1e236821, 0x1e212040, 'le', 0x1e201001 | imm8 << 13, 0x1e212800]   # a level range above max(lowest, 0): s0 += bias
    end, jump = len(code), {'ne': 0x54000001, 'eq': 0x54000000, 'le': 0x5400000d, 'set': 0x35000010, 'bit0': 0x37000010}   # every skip lands on the branch back
    code = [jump[w] | (end - i) << 5 if isinstance(w, str) else w for i, w in enumerate(code)]
    p.block(AT_SHARP, code + [b(AT_SHARP + 4 * end, site + 4)], PAD_END, f'surface textures: detail bias {bias}')
    p.put(site, b(site, AT_SHARP), load, 'b stub')
    return p


# ---- Picture size and shape
WIDE = 16 / 9
TANF, ATANF, CREATE_LAYER = 0x2c98810, 0x2c98820, 0x2c997a0   # the game's own import stubs
DYNSTR, LAYER_SYMBOL, LAYER_NAME = 0x2cc9520, 0x2cc63b8, 0x36a3800
def picture(w, h):
    p, r = Patch(f'picture-{w}x{h}', f'{w}x{h} picture'), w / h
    p.put(0xd53b1c, 0xd2800009 | w << 5, 0xd2814009, f'mov x9, #{w} (the frame, was 2560)')
    p.put(0xd53b3c, 0xf2c00009 | h << 5, 0xf2c0b409, f'movk x9, #{h}, lsl #32 (was 1440)')
    if abs(r / WIDE - 1) < 0.005: return p

    def near_wide():   # flags: hi = the number in w16 is not 16:9 within 0.01. Cameras that draw into textures have other shapes and keep them
        lo, hi = bits(WIDE - .01), bits(WIDE + .01)
        return [*movw(17, lo), 0x4b110210, *movw(17, hi - lo), 0x6b11021f]   # sub w16,w16,w17; cmp w16,w17
    at = AT_PICTURE
    def hook(site, old, body, note):
        nonlocal at
        code = [x(at + 4 * i) if callable(x) else x for i, x in enumerate(body)]
        end = p.block(at, code + [b(at + 4 * len(code), site + 4)], AT_LAYER, note)
        p.put(site, b(site, at), old, 'b stub'); at = (end + 15) & ~15
    for site, reg, off in ((0x6e0748, 19, 0x140), (0xc3d56c, 22, 0x68)):   # the two places that copy a camera's aspect
        load = ldr_s(0, reg, off)
        hook(site, load, [load, 0x1e260010, *near_wide(), 0x54000088, *movw(16, bits(r)), 0x1e270200], 'a 16:9 camera gets the new aspect')
    if r < WIDE:   # taller: the sides stay, more is seen above and below. half = atan(tan(half) * 16:9 / r)
        for site, reg, off in ((0x6e0714, 19, 0x140), (0xc3d53c, 22, 0x68)):
            hook(site, 0x1e210808, [0x1e210808, ldr_s(0, reg, off), 0x1e260010, *near_wide(), 0x54000128, 0x1e204100, lambda a: bl(a, TANF), *movw(16, bits(WIDE / r)),
                                    0x1e270201, 0x1e210800, lambda a: bl(a, ATANF), 0x1e204008, 0x1e282900], 'a 16:9 camera gets a taller angle')
    # A 1920x1080 layout becomes as tall or as wide as the picture, so the HUD keeps its proportions in the middle
    grow = [*movw(16, bits(1920 / r)), 0x1e270200] if r < WIDE else [*movw(16, bits(1080 * r)), 0x1e270201, 0xbd002801]   # str s1,[x0,#0x28]
    n = len(grow)
    hook(0x35a65c, ldr_s(0, 8, 0x10), [ldr_s(0, 8, 0x10), ldr_s(1, 8, 0xc), 0x1e260030, *movw(17, bits(1920.0)), 0x6b11021f, 0x54000001 | (6 + n) << 5,
                                        0x1e260010, *movw(17, bits(1080.0)), 0x6b11021f, 0x54000001 | (1 + n) << 5, *grow], 'full-screen layouts in the new shape')
    # The display layer in the new shape: the import without a size becomes nn::vi::CreateLayer(Layer**, Display*, int, int)
    name = b'_ZN2nn2vi11CreateLayerEPPNS0_5LayerEPNS0_7DisplayEii\0'; name += bytes(-len(name) % 4)
    for i in range(0, len(name), 4): p.put(LAYER_NAME + i, struct.unpack_from('<I', name, i)[0], None, 'the sized CreateLayer\'s name' if i == 0 else '')
    p.put(LAYER_SYMBOL, LAYER_NAME - DYNSTR, 0x3aca, 'the import\'s name')
    p.block(AT_LAYER, [0x52800002 | w << 5, 0x52800003 | h << 5, b(AT_LAYER + 8, CREATE_LAYER)], AT_GRASS, f'mov w2, #{w}; mov w3, #{h}; b CreateLayer')
    p.put(0xc104a4, bl(0xc104a4, AT_LAYER), bl(0xc104a4, CREATE_LAYER), 'bl stub')
    return p


def picture_data(w, h, image, checkout, out):
    """The two RomFS files: the docked 3D size, and room for the larger screen textures. Both change in place and keep their length"""
    sys.path.insert(0, str(Path(checkout) / 'dm/tools'))
    import decomp, romfs, zstandard   # noqa: E401  # nxnative's own readers
    def read(rel_path):
        with romfs.open(f'{image}/{rel_path}', 'rb') as f: return f.read()
    def edit(buf, at, old, new):
        if struct.unpack_from('<i', buf, at)[0] != old: sys.exit(f'the data file is not the one of 1.4.3 (+{at:#x})')
        struct.pack_into('<i', buf, at, new)
    def save(rel_path, data, **kw):
        f = Path(out) / 'romfs' / rel_path; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(zstandard.ZstdCompressor(level=19, write_checksum=False, write_content_size=True, **kw).compress(bytes(data)))
    plain = lambda raw, **kw: bytearray(zstandard.ZstdDecompressor(**kw).decompress(raw, max_output_size=1 << 28))
    raw = read('Pack/Bootup.Nin_Ounce_NVN2.pack.zs')
    d = zstandard.ZstdCompressionDict(decomp.sarc_zs_dicts(bytes(plain(read('Pack/ZsDic.pack.zs'))))[decomp.zs_dict_id(raw)])
    pack, member = plain(raw, dict_data=d), b'System/GameGraphics/ModelSceneExtensionParam/Default.game__gfx__ModelSceneExtensionParam.bgyml'
    start = sarc_member(pack, member)
    for at, old, new in ((0x2bd8, 2560, w), (0x2be0, 1440, h), (0x2bec, 2560, w), (0x2bf4, 1440, h)): edit(pack, start + at, old, new)
    save('Pack/Bootup.Nin_Ounce_NVN2.pack.zs', pack, dict_data=d, write_dict_id=True)
    heap, textures, graphics = plain(read('System/HeapSize/Product.Nin_Ounce_NVN2.HeapDef.byml.zs')), 212992, 403456   # KiB
    more = max(textures, -(-int(textures * (w * h) / (2560 * 1440)) // 1024) * 1024) - textures
    edit(heap, 0xaac, textures, textures + more); edit(heap, 0xb68, graphics, graphics + more)
    save('System/HeapSize/Product.Nin_Ounce_NVN2.HeapDef.byml.zs', heap, write_dict_id=False)


def sarc_member(d, want):
    sfat = struct.unpack_from('<H', d, 4)[0]; count = struct.unpack_from('<H', d, sfat + 6)[0]; names = sfat + 12 + 16 * count + 8
    for i in range(count):
        _, attr, s, _ = struct.unpack_from('<4I', d, sfat + 12 + 16 * i); at = names + (attr & 0xffff) * 4
        if attr >> 24 and d[at:d.index(b'\0', at)] == want: return struct.unpack_from('<I', d, 12)[0] + s
    sys.exit('the pack does not hold the resolution settings')


CODE = lambda: [full_resolution(), render_scale(75), render_scale(50), model_detail(2), model_detail(4), grass_distance(1.5), grass_distance(2),
                textures('sharper'), textures('sharpest')]


def write(p, out):
    f = Path(out) / p.name / 'exefs' / f'{p.name}.pchtxt'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(p.pchtxt()); print(f)
    f = Path(out) / p.name / 'ips' / f'{BUILD.upper()}.ips'; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(p.ips())   # its own folder: a tool that reads both would apply it twice


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='cmd', required=True)
    q = s.add_parser('picture'); q.add_argument('size'); q.add_argument('--romfs', required=True); q.add_argument('--nxnative', required=True); q.add_argument('--out', required=True)
    q = s.add_parser('code'); q.add_argument('--out', required=True)
    q = s.add_parser('check'); q.add_argument('image')
    o = a.parse_args()
    if o.cmd == 'picture':
        w, h = (int(x) for x in o.size.lower().split('x'))
        if not (1.2 < w / h < 2.5 and 1280 <= w <= 7680 and w % 8 == h % 8 == 0): sys.exit('the size must be 1.2:1 to 2.5:1, up to 7680 wide, both sides a multiple of 8')
        p = picture(w, h); write(p, o.out); picture_data(w, h, o.romfs, o.nxnative, Path(o.out) / p.name)
    elif o.cmd == 'code':
        for p in CODE(): write(p, o.out)
        f = Path(o.out) / 'cheats' / f'{BUILD[:16].upper()}.txt'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text('\n'.join(p.cheat() for p in CODE())); print(f)
    else:
        img, bad = Path(o.image).read_bytes(), 0
        for p in CODE() + [picture(3840, 2160), picture(3360, 1440), picture(2560, 1600)]:
            for at, _, old, _ in p.words:
                have, = struct.unpack_from('<I', img, at)
                if have != (old or 0): bad += 1; print(f'{p.name}: +{at:#x} holds {have:08x}, expected {old or 0:08x}')
        sys.exit(f'{bad} differences' if bad else print('every address holds what the mods expect'))


if __name__ == '__main__': main()
