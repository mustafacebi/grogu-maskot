# model.py icinden ANIM=1 ile calisir (ayni isim alani): uygulamanin tum govde durumlarini 3D render eder.
# Yonler GOVDE uzayinda verilir: +x karakterin solu, -y onu, +z yukari. Kok matrisi tum govdeyi dondurur/tasir.
# Cikti: OUT/<durum>/NN.png (480x440, sola bakan ham render; kareler3d.py aynalar) + OUT/bilgi.json
import json
from bpy_extras.object_utils import world_to_camera_view

GOVDE_UZAYI[0] = True
S, C, PI = math.sin, math.cos, math.pi
def sn(t, f=1, ph=0): return S(2 * PI * (f * t + ph))
def kok(rz=0, dz=0, rx=0, dx=0, ry=0):
    return (Matrix.Translation((dx, 0, dz)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
            @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y'))
YAN = -55      # yuruyus/tirmanma: karakter ekranin yanina doner (aynalaninca saga)

def temel(**k):
    d = dict(**kollar((0.42, 0.05, -1), (0.25, -0.2, -1), (-0.42, 0.05, -1), (-0.25, -0.2, -1)),
             **bacaklar((0.08, 0, -1), (0.03, 0.03, -1), (-0.08, 0, -1), (-0.03, 0.03, -1)), head=(0, -0.08, 1))
    d.update(k); return d

def bas(x=0, y=-0.08, z=1): return {'head': (x, y, z)}
def kol_l(u, a, e=None): return {'upper_arm.L': u, 'forearm.L': a, 'hand.L': e or a}
def kol_r(u, a, e=None): return {'upper_arm.R': u, 'forearm.R': a, 'hand.R': e or a}
def comelme(): return bacaklar((0.75, -0.6, -0.2), (0.05, 0.25, -1), (-0.7, -0.6, -0.25), (-0.05, 0.25, -1))

def idle(t):
    return temel(**bas(0.06 * sn(t), -0.08, 1), chest=(0, 0.02 * sn(t), 1)), kok(dz=0.004 * sn(t, 2))
def walking(t):
    a = sn(t); b = sn(t, 1, 0.5)
    d = dict(**kol_l((0.15, 0.45 * a, -1), (0.1, 0.45 * a - 0.35, -1)), **kol_r((-0.15, -0.45 * a, -1), (-0.1, -0.45 * a - 0.35, -1)),
             **bacaklar((0.06, -0.55 * a, -1), (0.03, max(0.0, 0.9 * b) - 0.1, -1), (-0.06, 0.55 * a, -1), (-0.03, max(0.0, -0.9 * b) - 0.1, -1)),
             head=(0, -0.15, 1), spine=(0, -0.08, 1))
    return d, kok(rz=YAN, dz=0.018 * abs(sn(t, 2)))
def thinking(t):
    return temel(**kol_r((-0.25, -0.55, -0.75), (0.25, -0.55, 0.9), (0.2, -0.3, 1)), **kol_l((0.5, -0.4, -0.6), (-0.55, -0.6, 0.1)),
                 **bas(-0.15 + 0.05 * sn(t), -0.05, 1)), kok(dz=0.003 * sn(t))
def tool_running(t):   # sirayla iki elle ag firlatma hazirligi
    a = sn(t, 2)
    return temel(**kol_l((0.3, -0.7, -0.4), (0.1, -1, 0.15 + 0.15 * a)), **kol_r((-0.3, -0.7, -0.4), (-0.1, -1, 0.15 - 0.15 * a)),
                 **bas(0, -0.4, 1), spine=(0, -0.1, 1)), kok()
def tool_success(t):
    up = 0.5 + 0.5 * sn(t)
    return temel(**kol_r((-0.3, -0.2, 0.3 + up), (-0.1, -0.1, 1)), **bas(0, -0.15, 1)), kok(dz=0.03 * up)
def tool_failure(t):
    return temel(**bas(0.1 * sn(t), -0.6, 0.8), chest=(0, -0.15, 1), **kol_l((0.2, 0, -1), (0.1, -0.05, -1)), **kol_r((-0.2, 0, -1), (-0.1, -0.05, -1))), kok()
def done(t):   # zafer: iki kol havada
    w = 0.12 * sn(t, 2)
    return temel(**kol_l((0.6, 0, 0.8), (0.3 + w, 0, 1)), **kol_r((-0.6, 0, 0.8), (-0.3 - w, 0, 1)), **bas(0, -0.2, 1)), kok(dz=0.01 * abs(sn(t)))
def auth_success(t):   # el sallama
    w = 0.35 * sn(t, 2)
    return temel(**kol_r((-0.9, -0.2, 0.2), (-0.2 + w, -0.2, 1)), **bas(-0.1, -0.15, 1)), kok()
def question(t):
    return temel(**kol_r((-0.45, -0.5, -0.6), (-0.4, -0.8, 0.35), (-0.3, -0.5, 0.8)), **bas(0.25 + 0.05 * sn(t), -0.1, 1)), kok()
def permission(t):
    return temel(**kol_r((-0.5, -0.6, -0.3), (-0.3, -0.9, 0.3 + 0.1 * sn(t, 2))), **kol_l((0.45, -0.6, -0.3), (0.3, -0.9, 0.3 - 0.1 * sn(t, 2))), **bas(0, -0.3, 1)), kok()
def subagent_running(t):   # comelip etrafa bakmak
    return dict(**kol_l((0.35, -0.6, -0.7), (0.1, -0.3, -1)), **kol_r((-0.6, -0.3, -0.75), (-0.2, -0.7, -0.6)), **comelme(),
                spine=(0, -0.6, 0.8), chest=(0, -0.7, 0.7), head=(0.35 * sn(t), -0.3, 1)), kok(dz=-0.38)
def asleep(t):   # comelmis, bas dizlerde, nefes
    return dict(**kol_l((0.2, -0.8, -0.5), (-0.4, -0.8, 0.1)), **kol_r((-0.2, -0.8, -0.5), (0.4, -0.8, 0.1)),
                **bacaklar((0.25, -0.95, 0.1), (0.05, 0.1, -1), (-0.25, -0.95, 0.1), (-0.05, 0.1, -1)),
                spine=(0, -0.5, 0.85), chest=(0, -0.75 - 0.03 * sn(t), 0.65), head=(0.1, -0.9, 0.2)), kok(dz=-0.42)
def jump(t):
    h = max(0.0, S(PI * t)); c = 1 - h
    return dict(**kol_l((0.5, -0.2, 0.6 * h - 0.7 * c), (0.3, -0.1, h - 0.6 * c)), **kol_r((-0.5, -0.2, 0.6 * h - 0.7 * c), (-0.3, -0.1, h - 0.6 * c)),
                **bacaklar((0.2, -0.6 * c, -1), (0.05, 0.6 * c, -1), (-0.2, -0.6 * c, -1), (-0.05, 0.6 * c, -1)), head=(0, -0.2, 1)), kok(dz=0.35 * h - 0.15 * c)
def react_happy(t):
    h = abs(sn(t))
    return temel(**kol_l((0.7, -0.1, 0.6), (0.2, 0, 1)), **kol_r((-0.7, -0.1, 0.6), (-0.2, 0, 1)), **bas(0, -0.2, 1)), kok(dz=0.12 * h)
def react_ears(t):   # basini sallar
    return temel(**bas(0.3 * sn(t, 2), -0.1, 1)), kok()
def react_held(t):   # tutulup tasiniyor: kollar ve bacaklar sarkik sallanir
    s = sn(t)
    return dict(**kol_l((0.5, 0.1 * s, -1), (0.3, 0.2 * s, -1)), **kol_r((-0.5, -0.1 * s, -1), (-0.3, -0.2 * s, -1)),
                **bacaklar((0.1, 0.3 * s, -1), (0.05, 0.4 * s, -1), (-0.1, -0.3 * s, -1), (-0.05, -0.4 * s, -1)), head=(0, -0.3, 1)), kok(ry=6 * s, dz=0.06)
def atis(t):   # ag atisi: kol uzanir (t=0.3 birakma)
    u = min(1.0, t / 0.3)
    return dict(**kol_l((0.55, 0.15, -0.8), (-0.35, -0.6, -0.2)), **kol_r((-1, -0.45 + 0.3 * (1 - u), 0.12 - 0.6 * (1 - u)), (-1, -0.5, 0.15 + 0.5 * (1 - u)), (-1, -0.55, 0.3)),
                **bacaklar((0.28, -0.05, -1), (0.12, 0.08, -1), (-0.12, -0.1, -1), (-0.05, 0.05, -1)),
                spine=(-0.08, 0, 1), chest=(-0.1, 0.02, 1), head=(-0.25, -0.1, 1)), kok()
def sallan(t):   # ipe tutunmus sallanma
    s = sn(t)
    return dict(**kol_l((0.15, 0.05, 1), (0.05, 0, 1)), **{'shoulder.L': (0.75, 0, 0.6)}, **kol_r((-0.6, -0.5, -0.3 + 0.15 * s), (-0.2, -0.9, 0.3)),
                **bacaklar((0.45, -0.7 + 0.2 * s, -0.45), (0.2, 0.5, -1), (-0.25, -0.45 - 0.2 * s, -0.85), (-0.15, 0.8, -0.6)),
                spine=(0.05, -0.1, 1), chest=(0.08, -0.05, 1), head=(0, -0.35, 1)), kok(ry=8 * s)
def ters_kok(sal=0.0):
    return Matrix.Translation((0, 0, KAFA_UST + 0.02)) @ Matrix.Rotation(PI + math.radians(sal), 4, 'Y')
def sarkma(t, el=False):   # bas asagi ipte: govde uzayinda kollar 'asagi' = basin otesi
    s = sn(t)
    d = dict(**kol_l((0.6, -0.2, 0.8), (0.25, -0.3, 1)), **kol_r((-0.6, -0.2, 0.8), (-0.25, -0.35, 1)),
             **bacaklar((0.03, 0.05, -1), (0.0, 0.15, -1), (-0.03, -0.1, -1), (-0.02, 0.25, -0.95), (0.05, -1, -0.2), (-0.05, -1, -0.2)),
             head=(0.1 * s, -0.2, 1))
    if el:   # selam: bir el sallanir
        d.update(kol_r((-0.9, -0.3, -0.1), (-0.3 + 0.35 * sn(t, 3), -0.4, -1)))
    return d, ters_kok(5 * s)
def tirman(t):   # duvara tirmanma: yandan, kollar sirayla yukari
    a = sn(t)
    return dict(**kol_l((0.2, -0.6, 0.5 + 0.4 * a), (0.1, -0.5, 1)), **kol_r((-0.2, -0.6, 0.5 - 0.4 * a), (-0.1, -0.5, 1)),
                **bacaklar((0.25, -0.7, -0.4 - 0.3 * a), (0.1, 0.4, -1), (-0.25, -0.7, -0.4 + 0.3 * a), (-0.1, 0.4, -1)),
                spine=(0, -0.25, 1), head=(0, -0.2, 1)), kok(rz=YAN - 20, dz=0.03 * a)
def gag_dans(t):
    a = sn(t, 2)
    return temel(**kol_l((0.8, -0.2, 0.3 * a), (0.4, -0.3, 0.8 * a)), **kol_r((-0.8, -0.2, -0.3 * a), (-0.4, -0.3, -0.8 * a)),
                 **bacaklar((0.15 + 0.15 * a, -0.2, -1), (0.05, 0.1, -1), (-0.15 + 0.15 * a, -0.2, -1), (-0.05, 0.1, -1)),
                 **bas(0.2 * a, -0.15, 1), spine=(0.12 * a, 0, 1)), kok(rz=20 * sn(t), dz=0.02 * abs(a))
def gag_guc(t):   # ag atma gosterisi: once hazirlik, sonra iki atis
    q = (t * 2) % 1
    return atis(q)
def gag_oyku(t):
    return sarkma(t, el=True)
LOOK = {'look-d': (0, -0.5, 0.6), 'look-dl': (-0.4, -0.5, 0.6), 'look-dr': (0.4, -0.5, 0.6), 'look-l': (-0.6, -0.4, 1),
        'look-r': (0.6, -0.4, 1), 'look-u': (0, -0.2, 1.4), 'look-ul': (-0.5, -0.2, 1.3), 'look-ur': (0.5, -0.2, 1.3)}

DURUM = {'idle': (idle, 16), 'walking': (walking, 12), 'thinking': (thinking, 16), 'tool_running': (tool_running, 16),
         'tool_success': (tool_success, 8), 'tool_failure': (tool_failure, 12), 'done': (done, 15), 'auth_success': (auth_success, 14),
         'question': (question, 12), 'permission': (permission, 12), 'subagent_running': (subagent_running, 14), 'asleep': (asleep, 16),
         'jump': (jump, 8), 'react-happy': (react_happy, 12), 'react-ears': (react_ears, 10), 'react-held': (react_held, 8),
         'atis': (atis, 9), 'sallan': (sallan, 8), 'sarkma': (sarkma, 12), 'tirman': (tirman, 8),
         'gag-dans': (gag_dans, 24), 'gag-guc': (gag_guc, 32), 'gag-oyku': (gag_oyku, 48)}
for k_, v_ in LOOK.items():
    DURUM[k_] = ((lambda v: (lambda t: (temel(head=v), kok())))(v_), 1)

def aynala(yol):   # saga baksin diye yatay cevir (Pillow gerekmez)
    im = bpy.data.images.load(yol, check_existing=False); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
    im.pixels.foreach_set(np.ascontiguousarray(px.reshape(h, w, 4)[:, ::-1]).ravel())
    im.filepath_raw = yol; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

sc.render.resolution_x, sc.render.resolution_y = GX * 2, GY * 2
kamera(int(os.environ.get('ACI', '24')))
SECILI = POZLAR
bilgi = {}
def ekran(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [round(1 - v.x, 3), round(1 - v.y, 3)]   # aynali, ust-orijinli
for ad, (fn, n) in DURUM.items():
    if SECILI and ad not in SECILI:
        continue
    os.makedirs(os.path.join(OUT, ad), exist_ok=True)
    for i in range(n):
        yon, km = fn(i / n)
        poz(yon, km)
        sc.render.filepath = os.path.join(OUT, ad, '%02d.png' % i)
        bpy.ops.render.render(write_still=True)
        aynala(sc.render.filepath)
        if ad == 'sallan' and i == 0:
            bilgi['sallanEl'] = ekran(ao.matrix_world @ pb('hand.L').tail)
        if ad == 'atis' and i == 3:
            bilgi['el'] = ekran(ao.matrix_world @ pb('hand.R').tail)
        if ad == 'idle' and i == 0:
            bilgi['basUst'] = ekran(ao.matrix_world @ pb('head').tail)
    print('DURUM', ad, n)
json.dump(bilgi, open(os.path.join(OUT, 'bilgi.json'), 'w'))
# manifest: sablondaki (piksel Holland) efekt/mermi/yardimci durumlari aynen kalir, govde durumlari 3D olur
SABLON = os.environ.get('SABLON')
if SABLON and not SECILI:
    m = json.load(open(os.path.join(SABLON, 'manifest.json'), encoding='utf-8'))
    k = m['karakter']
    k.update(id='spiderman-3d', kostumu='spiderman', kostumAdi='Tom Holland (3D)')
    if 'sallanEl' in bilgi: k['sallanEl'] = bilgi['sallanEl']
    if 'basUst' in bilgi: k['basUstu'] = round(1 - bilgi['basUst'][1], 3)
    if 'el' in bilgi:
        k['el'] = bilgi['el']
        for e in k.get('efektler', []):
            e['el'] = bilgi['el']
    for ad, (fn, n) in DURUM.items():
        eski = m['states'].get(ad, {'durationsMs': [100], 'loop': True})
        m['states'][ad] = {'frames': ['%02d.png' % i for i in range(n)], 'durationsMs': [eski['durationsMs'][0]] * n, 'loop': eski['loop']}
    import shutil
    for ad in m['states']:
        if ad not in DURUM and os.path.isdir(os.path.join(SABLON, ad)):
            shutil.copytree(os.path.join(SABLON, ad), os.path.join(OUT, ad), dirs_exist_ok=True)
    json.dump(m, open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('MANIFEST yazildi')
print('BITTI')
