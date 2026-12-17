#!/usr/bin/env python3
"""Picture mods for The Legend of Zelda: Tears of the Kingdom - Nintendo Switch 2 Edition 1.4.3, as code patches, a cheat file and changed game data.

    totkmods.py picture 3840x2160 --romfs <RomFS.img> --nxnative <checkout> --out <mods folder>
    totkmods.py shadows --picture 3840x2160 --romfs <RomFS.img> --nxnative <checkout> --out <mods folder>
    totkmods.py code --out <mods folder>        every code-only mod, as .pchtxt and .ips patches and as one cheat file
    totkmods.py check <main image>              compare every patched address with the game's own code

`code` needs no game file. `picture` and `shadows` read data files from your own dump and write changed copies; do not share those copies.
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


# ---- Shadows: the last of the four shadow maps only takes things of 50 m and up, and the maps end at 120 and 450 m. The game writes these numbers when the field
# changes and once at its start. The map size follows the field of view, 1024 to 1440; with `size` it is fixed, and shadows() makes the memory for it
SHADOW_SIZE = 2048
def shadow_patch(size=None):
    p = Patch('shadows-better' if size else 'shadows-farther', 'Better shadows' if size else 'Shadows 2x as far', restart=True)
    top = lambda op, f: op | bits(f) >> 16 << 5   # mov of a float whose lower half is zero
    for at, new, old, note in ((0x6bb864, top(0xd2a00008, 8), 0xd2a84908, 'last map: smallest thing 8 m (was 50)'), (0xb71b68, top(0xd2a00009, 8), 0xd2a84909, 'the same at the start'),
                               (0x6bb878, top(0x52a00008, 240), 0x52a85e08, 'third map ends at 240 m (was 120)'), (0xb71b78, top(0x52a00009, 240), 0x52a85e09, 'the same at the start'),
                               (0x6bb880, top(0x52a00008, 900), 0x52a87c28, 'last map ends at 900 m (was 450)'), (0xb71b48, top(0x52a00008, 900), 0x52a87c28, 'the same at the start'),
                               (0xb73e48, top(0xf2e00008, 3), 0xf2e7f808, 'first map ends 6 m behind the player (was 3)')): p.put(at, new, old, note)
    if size: p.put(0x929208, 0x52800000 | size << 5 | 14, 0x11001dce, f'mov w14, #{size} (map size)')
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


# ---- Menus, fades and HUD of the other shapes: the game's layout files (.bflyt, .bflan), changed in place
MENUS = [(m, 'RootPane', 1920, 1080) for m in ('AppMenuOverlay_00', 'AppAlbum_00', 'AppPictureBook_00', 'ChallengeLog_00', 'CharaDirectory_00', 'Pouch_00')]   # cut off at 16:9: parts of them wait outside the normal screen
MENUS += [('LoadingFade_00', 'N_BarInOut_00', 1920, 1080), ('LoadingFade_00', 'N_Tips_00', 1920, 720)]
MAP = ('N_Cut_01', 'N_Cut_02', 'N_Cut_03')   # the map's layers; not the whole layout, because the minimap is the same one, moved into the corner
FADES = {'EventFade_00': ('P_Pict_00',), 'EventFadeWipe_00': ('P_Fade_00',), 'GameOver_00': ('P_BG_00',), 'StaffRoll_00': ('P_bg_00',), 'LoadingFade_00': ('P_BG_00', 'P_Bar_00')}
BACKGROUNDS = ('PauseMenuBG_00', 'TitleMenuBG_00', 'ShortCutBG_00', 'ShopMenu_00', 'ShopMenuParasailBG_00', 'OwnedHorseList_00', 'AutoBuilder_00', 'SystemLoadList_00', 'SystemOption_00', 'SystemSaveLoad_00',
               'SystemActionGuide_00', 'MessageLog_01')   # blurred pictures of the game behind a menu: the area they copy and the pane that shows it, both as large as the picture
# what moves with the picture's edges: layout, panes, and the edge they belong to (-1 left or bottom, 1 right or top, 0 stays)
HUD = (('PlayerStatus_00', ('N_HeartGaugeTargetLT_00', 'N_DevilDemoTargetLT_00', 'N_HeartPos_00'), -1, 1),   # hearts, stamina vessels, ability
       ('PlayerStatus_00', ('Pa_CompanionLife_00', 'N_AutoBuilder_00'), -1, 0),
       ('PlayerStatus3D_00', ('N_DevilDemoTargetLT_00', 'N_ExtraStaminaTarget_01', 'N_EnergyGaugeTargetL_00'), -1, 1),   # extra stamina, battery
       ('EnvironmentInfo_00', ('N_Sensor_00', 'N_Sensor_01', 'N_Noise_00', 'N_Temp_00', 'N_Time_00', 'N_IsTimeOn_01'), 1, -1),
       ('AppMap_00', ('N_Cut_00', *MAP), 1, -1),   # the minimap: only its animation holds the corner position
       ('Time_00', ('N_InOut_00',), 1, -1), ('PickUpWin_00', ('Pa_PickUpWin_00',), 1, 0), ('Location_00', ('N_Small_00',), -1, -1), ('EventSkip_00', ('Pa_Skip_00',), 1, -1),
       ('SaveLoadIcon_00', None, -1, -1), ('InstantTips_00', ('N_All_00',), 1, 1),
       ('Challenge_00', ('N_ChallengeProgress_00', 'A_ProgressAlign_00', 'N_ProgressIn_00'), 1, 0))


class Layouts:
    """One layout archive (a SARC) in memory"""
    def __init__(self, data):
        self.d, self.files = data, {}
        sfat = struct.unpack_from('<H', data, 4)[0]; count = struct.unpack_from('<H', data, sfat + 6)[0]; names, base = sfat + 12 + 16 * count + 8, struct.unpack_from('<I', data, 12)[0]
        for i in range(count):
            _, attr, a, _ = struct.unpack_from('<4I', data, sfat + 12 + 16 * i); n = names + (attr & 0xffff) * 4
            self.files[data[n:data.index(b'\0', n)].decode()] = base + a

    def sections(self, start):
        at = start + struct.unpack_from('<H', self.d, start + 6)[0]
        for _ in range(struct.unpack_from('<H', self.d, start + 16)[0]):
            yield bytes(self.d[at:at + 4]), at
            at += struct.unpack_from('<I', self.d, at + 4)[0]

    def panes(self, layout):
        """name -> (offset, depth) of the layout's panes"""
        out, depth = {}, 0
        for kind, at in self.sections(self.files[f'blyt/{layout}.bflyt']):
            if kind == b'pas1': depth += 1
            elif kind == b'pae1': depth -= 1
            elif kind in (b'pan1', b'pic1', b'txt1', b'prt1', b'wnd1', b'bnd1', b'scr1', b'ali1'): out.setdefault(self.d[at + 12:at + 36].split(b'\0')[0].decode(), (at, depth))
        return out

    def scissor(self, at, w=1920., h=1080.):   # a scissor pane has the fields of a plain one and hides what its children draw outside it
        if self.d[at:at + 4] != b'pan1': sys.exit(f'the layout is not the one of 1.4.3 (+{at:#x})')
        self.d[at:at + 4] = b'scr1'; struct.pack_into('<2f', self.d, at + 76, w, h)

    def add(self, at, *by):
        for i, v in enumerate(by): struct.pack_into('<f', self.d, at + 4 * i, struct.unpack_from('<f', self.d, at + 4 * i)[0] + v)

    def keys(self, layout, pane, size=False):
        """(axis, offset of the value) of every key that animates this pane's position, or its size"""
        for name, start in self.files.items():
            if not (name.startswith(f'anim/{layout}_') and name.endswith('.bflan')): continue
            for kind, at in self.sections(start):
                if kind != b'pai1': continue
                n, entries = struct.unpack_from('<HI', self.d, at + 14)
                for i in range(n):
                    e = at + struct.unpack_from('<I', self.d, at + entries + 4 * i)[0]
                    if self.d[e:e + 28].split(b'\0')[0] != pane.encode() or self.d[e + 29]: continue
                    for j in range(self.d[e + 28]):
                        tag = e + struct.unpack_from('<I', self.d, e + 32 + 4 * j)[0]
                        if self.d[tag:tag + 4] != b'FLPA': continue
                        for k in range(self.d[tag + 4]):
                            c = tag + struct.unpack_from('<I', self.d, tag + 8 + 4 * k)[0]; axis, curve, keys = self.d[c + 1], self.d[c + 2], struct.unpack_from('<H', self.d, c + 4)[0]
                            if axis in ((8, 9) if size else (0, 1)) and curve == 2: yield from ((axis % 8, c + struct.unpack_from('<I', self.d, c + 8)[0] + 12 * x + 4) for x in range(keys))   # 12-byte keys: frame, value, slope


def shape_layouts(data, w, h, hud):
    """The layout archive for a picture of w x h: menus cut off at 16:9, fades as large as the picture, the HUD in the middle or at the edges"""
    a, r = Layouts(data), w / h; cw, ch = max(1920, 1080 * r), max(1080, 1920 / r)
    value = lambda at: struct.unpack_from('<f', a.d, at)[0]
    for m, n, *size in MENUS:
        if f'blyt/{m}.bflyt' in a.files: a.scissor(a.panes(m)[n][0], *size)
    for n in MAP if 'blyt/AppMap_00.bflyt' in a.files else ():
        a.scissor(a.panes('AppMap_00')[n][0])
        for axis, at in a.keys('AppMap_00', n, size=True):   # the size of the open map; the minimap's stays
            if value(at) == 2250: struct.pack_into('<f', a.d, at, (1920, 1080)[axis])
    for m in BACKGROUNDS:
        for n, (at, depth) in a.panes(m).items() if f'blyt/{m}.bflyt' in a.files else ():
            if depth and a.d[at:at + 4] in (b'pan1', b'pic1') and value(at + 76) == 1920 and value(at + 80) in (1080, 1920): struct.pack_into('<2f', a.d, at + 76, cw, ch * value(at + 80) / 1080)
    for m, names in FADES.items():
        if f'blyt/{m}.bflyt' in a.files:
            for n in names: struct.pack_into('<2f', a.d, a.panes(m)[n][0] + 76, cw + 4, ch + 4)
    if 'blyt/PauseMenuOverlay_00.bflyt' in a.files:   # the bar with the button hints at the bottom of the item menu: to both sides and down to the picture's edge
        panes, low = a.panes('PauseMenuOverlay_00'), (ch - 1080) / 2
        at = panes['P_FooterBase_00'][0]; a.add(at + 44, 0, -low); a.add(at + 76, cw - 1920, low); a.add(panes['S_DecoScissor_00'][0] + 76, cw - 1920)
    for layout, names, sx, sy in HUD if hud == 'edges' else ():
        if f'blyt/{layout}.bflyt' not in a.files: continue
        by, panes = (sx * (cw - 1920) / 2, sy * (ch - 1080) / 2), a.panes(layout)
        for n in names or [n for n, (_, depth) in panes.items() if depth == 1]:
            if layout != 'AppMap_00': a.add(panes[n][0] + 44, *by)
            for axis, at in a.keys(layout, n):
                if layout != 'AppMap_00' or value(at): a.add(at, by[axis])


def data_tools(image, checkout, out):
    """Reading and writing RomFS files with nxnative's own readers"""
    sys.path.insert(0, str(Path(checkout) / 'dm/tools'))
    import decomp, romfs, zstandard   # noqa: E401
    def read(rel_path):
        with romfs.open(f'{image}/{rel_path}', 'rb') as f: return f.read()
    def edit(buf, at, old, new):
        if struct.unpack_from('<i', buf, at)[0] != old: sys.exit(f'the data file is not the one of 1.4.3 (+{at:#x})')
        struct.pack_into('<i', buf, at, new)
    def save(rel_path, data, **kw):
        f = Path(out) / 'romfs' / rel_path; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(zstandard.ZstdCompressor(level=19, write_checksum=False, write_content_size=True, **kw).compress(bytes(data)))
    return decomp, zstandard, read, edit, save, lambda raw, **kw: bytearray(zstandard.ZstdDecompressor(**kw).decompress(raw, max_output_size=1 << 28))


def heap_data(w, h, shadow, image, checkout, out):
    """The memory file: room for screen textures of w x h, and for shadow maps of this size (4 layers of 2 bytes a pixel, for 3 frames, above the game's 1024)"""
    _, _, read, edit, save, plain = data_tools(image, checkout, out); f = 'System/HeapSize/Product.Nin_Ounce_NVN2.HeapDef.byml.zs'
    heap, textures, graphics = plain(read(f)), 212992, 403456   # KiB
    more = max(textures, -(-int(textures * (w * h) / (2560 * 1440)) // 1024) * 1024) - textures
    if shadow: more += -(-(shadow * shadow - 1024 * 1024) * 8 * 3 // 1024 // 1024) * 1024
    edit(heap, 0xaac, textures, textures + more); edit(heap, 0xb68, graphics, graphics + more)
    save(f, heap, write_dict_id=False)


def picture_data(w, h, image, checkout, out, hud='edges'):
    """The RomFS files: the docked 3D size, room for the larger screen textures, and for other shapes the layouts. All change in place and keep their length"""
    decomp, zstandard, read, edit, save, plain = data_tools(image, checkout, out)
    raw = read('Pack/Bootup.Nin_Ounce_NVN2.pack.zs')
    dicts = {k: zstandard.ZstdCompressionDict(v) for k, v in decomp.sarc_zs_dicts(bytes(plain(read('Pack/ZsDic.pack.zs')))).items()}
    d = dicts[decomp.zs_dict_id(raw)]
    pack, member = plain(raw, dict_data=d), b'System/GameGraphics/ModelSceneExtensionParam/Default.game__gfx__ModelSceneExtensionParam.bgyml'
    start = sarc_member(pack, member)
    for at, old, new in ((0x2bd8, 2560, w), (0x2be0, 1440, h), (0x2bec, 2560, w), (0x2bf4, 1440, h)): edit(pack, start + at, old, new)
    save('Pack/Bootup.Nin_Ounce_NVN2.pack.zs', pack, dict_data=d, write_dict_id=True)
    heap_data(w, h, 0, image, checkout, out)
    for name in ('Common', 'Title') if abs(w / h / WIDE - 1) >= 0.005 else ():
        f = f'UI/LayoutArchive/{name}.Product.140.Nin_Ounce_NVN2.blarc.zs'; raw = read(f); d = dicts[decomp.zs_dict_id(raw)]; data = plain(raw, dict_data=d)
        shape_layouts(data, w, h, hud); save(f, data, dict_data=d, write_dict_id=True)


def sarc_member(d, want):
    sfat = struct.unpack_from('<H', d, 4)[0]; count = struct.unpack_from('<H', d, sfat + 6)[0]; names = sfat + 12 + 16 * count + 8
    for i in range(count):
        _, attr, s, _ = struct.unpack_from('<4I', d, sfat + 12 + 16 * i); at = names + (attr & 0xffff) * 4
        if attr >> 24 and d[at:d.index(b'\0', at)] == want: return struct.unpack_from('<I', d, 12)[0] + s
    sys.exit('the pack does not hold the resolution settings')


CODE = lambda: [full_resolution(), render_scale(75), render_scale(50), model_detail(2), model_detail(4), grass_distance(1.5), grass_distance(2),
                textures('sharper'), textures('sharpest'), shadow_patch()]


def write(p, out):
    f = Path(out) / p.name / 'exefs' / f'{p.name}.pchtxt'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(p.pchtxt()); print(f)
    f = Path(out) / p.name / 'ips' / f'{BUILD.upper()}.ips'; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(p.ips())   # its own folder: a tool that reads both would apply it twice


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='cmd', required=True)
    q = s.add_parser('picture'); q.add_argument('size'); q.add_argument('--hud', choices=('edges', 'center'), default='edges', help='other shapes: hearts and minimap at the edges of the picture, or in the 16:9 middle'); q.add_argument('--romfs', required=True); q.add_argument('--nxnative', required=True); q.add_argument('--out', required=True)
    q = s.add_parser('shadows'); q.add_argument('--picture', default='2560x1440', help='the picture size mod you use with it'); q.add_argument('--romfs', required=True); q.add_argument('--nxnative', required=True); q.add_argument('--out', required=True)
    q = s.add_parser('code'); q.add_argument('--out', required=True)
    q = s.add_parser('check'); q.add_argument('image')
    o = a.parse_args()
    if o.cmd == 'picture':
        w, h = (int(x) for x in o.size.lower().split('x'))
        if not (1.2 < w / h < 2.5 and 1280 <= w <= 7680 and w % 8 == h % 8 == 0): sys.exit('the size must be 1.2:1 to 2.5:1, up to 7680 wide, both sides a multiple of 8')
        p = picture(w, h); write(p, o.out); picture_data(w, h, o.romfs, o.nxnative, Path(o.out) / p.name, o.hud)
    elif o.cmd == 'shadows':
        w, h = (int(x) for x in o.picture.lower().split('x')); p = shadow_patch(SHADOW_SIZE); write(p, o.out); heap_data(w, h, SHADOW_SIZE, o.romfs, o.nxnative, Path(o.out) / p.name)
    elif o.cmd == 'code':
        for p in CODE(): write(p, o.out)
        f = Path(o.out) / 'cheats' / f'{BUILD[:16].upper()}.txt'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text('\n'.join(p.cheat() for p in CODE())); print(f)
    else:
        img, bad = Path(o.image).read_bytes(), 0
        for p in CODE() + [shadow_patch(SHADOW_SIZE), picture(3840, 2160), picture(3360, 1440), picture(2560, 1600)]:
            for at, _, old, _ in p.words:
                have, = struct.unpack_from('<I', img, at)
                if have != (old or 0): bad += 1; print(f'{p.name}: +{at:#x} holds {have:08x}, expected {old or 0:08x}')
        sys.exit(f'{bad} differences' if bad else print('every address holds what the mods expect'))


if __name__ == '__main__': main()
