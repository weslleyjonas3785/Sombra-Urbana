# -*- coding: utf-8 -*-
"""MODELOS 1c (python do ambiente, com -I): tira as texturas das pecas de loja usadas em roubo/3p_lojas.py e grava em modelos/original/lojas/tex (sem repetir, tamanho menor) + plano.json,
que o modelos/ue_8c_materiais.py le (o importador da Unreal 5.8 nao liga as texturas destes GLB). Com 'limpa' apaga de _trabalho/Content/Lojas o que o importador criou e ninguem usa
(Unreal fechada; rode depois do ue_8c; para trazer de novo: ue_8_lojas.py)."""
import glob, hashlib, io, json, os, re, shutil, struct, sys
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)); F = os.path.dirname(A); I = A + '/original/lojas/'; O = I + 'tex/'; fonte = open(os.path.join(F, 'roubo', '3p_lojas.py'), encoding='utf-8').read()
lit = {re.sub('^[mpd]:', '', x) for x in re.findall(r"'([A-Za-z:_0-9]{4,})'", fonte)}
def usada(kit, glb):
    if kit in ('mercado', 'protecao'): return True
    n = re.sub('^SM_F1[45]_', '', glb); return any(n == x or (x.endswith('_') and n.startswith(x)) or n.endswith('_' + x) for x in lit)
if sys.argv[1:] == ['limpa']:
    C = os.path.join(os.path.dirname(F), '_trabalho', 'Content', 'Lojas'); q = 0; us = {(x['kit'], x['glb']) for x in json.load(open(O + 'plano.json'))}
    for kit in ('mercado', 'padaria', 'diner', 'protecao'):
        for d in os.listdir(os.path.join(C, kit)):
            p = os.path.join(C, kit, d)
            for x in ([os.path.join(p, 'Textures'), os.path.join(p, 'Materials')] if (kit, d) in us else [p]):
                if os.path.isdir(x): shutil.rmtree(x); q += 1
    for f in glob.glob(C + '/**/*convcol*.uasset', recursive=True): os.remove(f); q += 1
    print('apagados', q, 'restam MB', sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(C) for f in fs) // 2**20); sys.exit()
os.makedirs(O, exist_ok=True); [os.remove(f) for f in glob.glob(O + '*.png')]; feito = {}; plano = []
for f in sorted(glob.glob(I + '*/**/*.glb', recursive=True)):
    kit = os.path.relpath(f, I).split(os.sep)[0]; glb = os.path.basename(f)[:-4]
    if kit == 'seguranca' or '_Arch_' in glb or not usada(kit, glb): continue
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = 20 + n + 8; tx = j.get('textures', [])

    def tira(d, tipo, lado):
        if not d: return None
        im = j['images'][tx[d['index']]['source']]; v = j['bufferViews'][im['bufferView']]; o = bi + v.get('byteOffset', 0); q = b[o:o + v['byteLength']]; h = hashlib.sha1(q).hexdigest()[:12]
        if (h, tipo) not in feito:
            x = Image.open(io.BytesIO(q)).convert('RGB'); l = max(x.size)
            if all(e[0] == e[1] for e in x.getextrema()): x = x.resize((4, 4))
            elif l > lado: x = x.resize((max(4, x.width * lado // l), max(4, x.height * lado // l)), Image.LANCZOS)
            feito[(h, tipo)] = 'T_%s_%s' % (tipo, h); x.save(O + feito[(h, tipo)] + '.png')
        return feito[(h, tipo)]
    for m in j['materials']:
        p = m.get('pbrMetallicRoughness', {}); e = m.get('extensions', {}); vidro = m.get('alphaMode') == 'BLEND' or 'KHR_materials_transmission' in e
        g = 1024 if kit == 'mercado' or 'Poster' in glb or 'Menu' in glb or 'Print' in glb else 512; c = dict(kit=kit, glb=glb, nome=m['name'], vidro=vidro, dupla=kit == 'protecao')
        if not vidro: c.update(d=tira(p.get('baseColorTexture'), 'D', g), m=tira(p.get('metallicRoughnessTexture'), 'M', 512), n=tira(m.get('normalTexture'), 'N', 512), e=tira(m.get('emissiveTexture'), 'E', 512) if max(m.get('emissiveFactor', [0])) > 0 else None, forca=e.get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1), rug=p.get('roughnessFactor', 1), met=p.get('metallicFactor', 1))
        plano.append(c)
json.dump(plano, open(O + 'plano.json', 'w'), indent=0); print('materiais', len(plano), 'texturas', len(feito), 'MB', sum(os.path.getsize(x) for x in glob.glob(O + '*.png')) // 2**20)
print(len({(x['kit'], x['glb']) for x in plano if x['kit'] in ('diner', 'padaria')}), 'pecas de diner e padaria')
