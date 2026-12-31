# -*- coding: utf-8 -*-
"""MODELOS 1 (Python do ambiente de sons, fora da Unreal): deixa os modelos baixados prontos para o jogo.
Rodar: Ferramentas/sons/ambiente/Scripts/python.exe Ferramentas/modelos/1_preparar.py [nome,nome]
Entrada: original/*.glb (creditos em CREDITOS.md). Saida: pronto/*.glb + pronto/medidas.json + previa.png
Tudo sai em metros, com a frente em +X, a base em y=0 (glTF usa Y para cima). Nos carros as 4 rodas viram arquivos separados.
CARROS: nome: (comprimento em metros, eixo da frente no original). OBJETOS: nome: (tamanho maior em metros, giro)."""
import io, json, math, os, sys, logging, warnings
import numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
logging.disable(50); warnings.simplefilter('ignore')
AQUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
O, S = AQUI + '/original/', AQUI + '/pronto/'
os.makedirs(S, exist_ok=True)
CARROS = dict(pol_charger=(5.05, '+z'), pol_crown=(5.38, '+z'), pol_ranger=(5.4, '+z'), pol_suv=(5.0, '+z'), pol_80s=(4.95, '-x'), pol_fox=(4.9, '-x'),
              sedan2010=(4.65, '-x'), sedan83=(4.75, '-x'), sedan80s=(4.9, '-x'), japones86=(4.4, '-x'), mazda3=(4.58, '+z'), van=(5.9, '+z'),
              jipe_g=(4.7, '+z'), ranger=(5.4, '+z'), picape_jp=(5.0, '-x'), picape78=(4.7, '-x'),
              luxo_laranja=(4.55, '+x'), luxo_azul=(4.45, '+x'), luxo_jdm=(4.6, '+x'))
TORTAS = ('japones86', 'picape78')      # no original a roda da frente esta esterçada: usa a de tras
OBJETOS = dict(escopeta=(1.0, ''), escopeta2=(1.0, ''), mp5=(.68, ''), ak47=(.88, ''), mascara=(.31, ''), furadeira=(.3, ''), parafusadeira=(.27, ''), corta_aco=(.62, ''), macarico=(.3, ''), alicate=(.62, ''), lockpick=(.2, ''), cofre=(.75, ''), celular=(.15, ''), colar=(.2, ''), pulseira=(.09, ''),
               grana=(.16, ''), notebook=(.36, ''), tv=(.7, ''), alarme=(.4, ''), lixeira=(2.0, ''), mala=(.7, ''),
               cofre_gigante3=(3.2, ''), broca=(1.1, ''), caixa=(.5, ''), bancada=(1.8, ''), bandagem=(.12, ''), agua=(.24, ''), sanduiche=(.2, ''), mesa=(1.5, ''), sofa=(2.1, ''), cama=(2.1, ''), livro=(.26, ''), colete=(.6, ''), maquina=(1.9, ''))
FORA = ('shadow', 'badges')      # sem emblema de marca
# arquivos que trazem o mesmo carro 3 vezes (uma por cor): so os nos de um deles
SO_NOS = dict(luxo_laranja=('mc.Body_4', 'mc-wheel.Bk.L_0', 'mc-wheel.Bk.R_1', 'mc-wheel.Ft.L_2', 'mc-wheel.Ft.R_3'), luxo_azul=('r8_4', 'r8.001_0', 'r8.002_1', 'r8.003_2', 'r8.004_3'))


def carrega(n):
    """lista de (vertices, triangulos, uv, normais, material) ja em coordenadas do mundo"""
    s = trimesh.load(O + n + '.glb', force='scene'); r = []; pais = s.graph.transforms.parents; quais = SO_NOS.get(n)
    for no in s.graph.nodes_geometry:
        T, g = s.graph[no]; m = s.geometry[g]
        if any(f in no.lower() for f in FORA) or not hasattr(m, 'faces') or not len(m.faces) or (quais and pais.get(no) not in quais): continue
        v = trimesh.transform_points(m.vertices, T); uv = getattr(m.visual, 'uv', None)
        N = np.array(m.vertex_normals) @ np.linalg.inv(T[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        f = np.array(m.faces)
        if np.linalg.det(T[:3, :3]) < 0: f = f[:, ::-1]
        r.append([v, f, np.array(uv) if uv is not None else np.zeros((len(v), 2)), N, m.visual.material])
    return r


def gira(ps, R):
    for p in ps: p[0] = p[0] @ R.T; p[3] = p[3] @ R.T


def lim(ps):
    a = np.array([[p[0][p[1].ravel()].min(0), p[0][p[1].ravel()].max(0)] for p in ps])
    return a[:, 0].min(0), a[:, 1].max(0)


RY = lambda g: np.array([[math.cos(math.radians(g)), 0, math.sin(math.radians(g))], [0, 1, 0], [-math.sin(math.radians(g)), 0, math.cos(math.radians(g))]])


def ilhas(ps):
    """pecas soltas: (indice da parte, triangulos, minimo, maximo)"""
    r = []
    for i, (v, f, *_) in enumerate(ps):
        _, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True); inv = inv.ravel(); g = inv[f]
        n = inv.max() + 1
        _, lab = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), shape=(n, n)), directed=False)
        lf = lab[g[:, 0]]
        for k in np.unique(lf):
            t = np.flatnonzero(lf == k); q = v[f[t].ravel()]; r.append((i, t, q.min(0), q.max(0)))
    return r


def recorta(p, t):
    f = p[1][t]; u, inv = np.unique(f, return_inverse=True)
    return [p[0][u], inv.reshape(-1, 3), p[2][u], p[3][u], p[4]]


def exporta(ps, arq):
    """junta por material e grava"""
    g = {}
    for p in ps: g.setdefault(getattr(p[4], 'name', '') or str(id(p[4])), []).append(p)
    sc = trimesh.Scene()
    for k, (nome, l) in enumerate(g.items()):
        o = 0; fs = []
        for p in l: fs.append(p[1] + o); o += len(p[0])
        mt = l[0][4]
        if hasattr(mt, 'baseColorTexture') and mt.baseColorTexture is not None and max(mt.baseColorTexture.size) > 1024: mt.baseColorTexture = mt.baseColorTexture.resize((1024, 1024))
        for c in ('metallicRoughnessTexture', 'normalTexture', 'occlusionTexture', 'emissiveTexture'):
            x = getattr(mt, c, None)
            if x is not None and max(x.size) > 1024: setattr(mt, c, x.resize((1024, 1024)))
        m = trimesh.Trimesh(np.vstack([p[0] for p in l]), np.vstack(fs), vertex_normals=np.vstack([p[3] for p in l]), visual=trimesh.visual.TextureVisuals(np.vstack([p[2] for p in l]), material=mt), process=False)
        sc.add_geometry(m, node_name='m%d' % k, geom_name='m%d' % k)
    sc.export(arq)
    return list(g)


def cores(p):
    """cor media por triangulo, para a previa"""
    mt = p[4]; n = len(p[1]); f = getattr(mt, 'baseColorFactor', None); f = np.ones(4) if f is None else np.array(f, float)
    if f.max() > 1: f = f / 255
    t = getattr(mt, 'baseColorTexture', None)
    if t is None: c = np.ones((n, 3)) * f[:3]
    else:
        a = np.asarray(t.convert('RGB').resize((256, 256))) / 255.; u = p[2][p[1]].mean(1) % 1
        c = a[np.clip(((1 - u[:, 1]) * 255).astype(int), 0, 255), np.clip((u[:, 0] * 255).astype(int), 0, 255)] * f[:3]
    return c, float(f[3]) if len(f) > 3 else 1


def previa(ps, w=360, h=230, az=-35, el=22):
    """desenho rapido so para conferir forma, frente (+X aponta para a direita) e cores"""
    a, b = lim(ps); c = (a + b) / 2; e = np.linalg.norm(b - a) * .52
    R = np.array([[1, 0, 0], [0, math.cos(math.radians(el)), -math.sin(math.radians(el))], [0, math.sin(math.radians(el)), math.cos(math.radians(el))]]) @ RY(az)
    img = np.ones((h, w, 3)) * .93; zb = np.full((h, w), -1e9); L = np.array([.35, .8, .5]); L /= np.linalg.norm(L)
    for p in ps:
        col, al = cores(p); q = (p[0] - c) @ R.T; x = q[:, 0] / e * h / 2 * 1.25 + w / 2; y = h / 2 - q[:, 1] / e * h / 2 * 1.25
        for t, k in zip(p[1], col):
            X, Y, Z = x[t], y[t], q[t, 2]
            nn = np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]); d = np.linalg.norm(nn)
            if d < 1e-12: continue
            sh = .35 + .65 * abs(nn @ L) / d
            x0, x1, y0, y1 = max(0, int(X.min())), min(w - 1, int(X.max()) + 1), max(0, int(Y.min())), min(h - 1, int(Y.max()) + 1)
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); D = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if abs(D) < 1e-9: continue
            l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / D; l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / D; l2 = 1 - l0 - l1
            z = l0 * Z[0] + l1 * Z[1] + l2 * Z[2]; ok = (l0 >= -.01) & (l1 >= -.01) & (l2 >= -.01) & (z > zb[y0:y1 + 1, x0:x1 + 1])
            zb[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]; img[y0:y1 + 1, x0:x1 + 1][ok] = np.clip(k * sh, 0, 1)
    return Image.fromarray((img * 255).astype(np.uint8))


def um(n):
    ps = carrega(n); info = {}
    if n in CARROS:
        comp, fr = CARROS[n]
        gira(ps, RY({'+x': 0, '-x': 180, '+z': 90, '-z': -90}[fr]))
        a, b = lim(ps); k = comp / (b[0] - a[0]); c = (a + b) / 2
        for p in ps: p[0] = (p[0] - [c[0], a[1], c[2]]) * k
        a, b = lim(ps); I = ilhas(ps)
        pn = [i for i in I if i[2][1] < .06 and .5 < i[3][1] - i[2][1] < 1.0 and abs((i[3][1] - i[2][1]) - (i[3][0] - i[2][0])) < .09 and i[3][2] - i[2][2] < .5]
        roda = {}
        for sx in (-1, 1):
            for sz in (-1, 1):
                q = [i for i in pn if np.sign((i[2][0] + i[3][0]) / 2) == sx and np.sign((i[2][2] + i[3][2]) / 2) == sz]
                if q: roda[(sx, sz)] = (np.min([i[2] for i in q], 0), np.max([i[3] for i in q], 0))
        info['rodas'] = {}
        usados = {i: np.zeros(len(p[1]), bool) for i, p in enumerate(ps)}
        for (sx, sz), (p0, p1) in roda.items():
            cen = (p0 + p1) / 2; r = (p1[1] - p0[1]) / 2; pt = []
            for i, t, q0, q1 in I:
                cc = (q0 + q1) / 2
                if usados[i][t].any(): continue
                if np.hypot(*(cc - cen)[:2]) < r * .9 and (q1 - q0)[:2].max() < 2 * r * 1.03 and q0[2] > p0[2] - .16 and q1[2] < p1[2] + .16 and np.abs(np.array([q0, q1])[:, :2] - cen[:2]).max() < r * 1.04:
                    usados[i][t] = True; x = recorta(ps[i], t); x[0] = x[0] - cen; pt.append(x)
            nome = 'E' if sz < 0 else 'D'; nome = ('F' if sx > 0 else 'T') + nome
            info['rodas'][nome] = [round(float(v), 3) for v in (cen[0], r, cen[2])] + [round(float(r), 3)]      # altura = raio: o pneu encosta no chao
            if nome == ('TD' if n in TORTAS else 'FD'): exporta(pt, S + n + '_roda.glb')
        corpo = [recorta(p, np.flatnonzero(~usados[i])) for i, p in enumerate(ps) if (~usados[i]).any()]
        info['mats'] = exporta(corpo, S + n + '.glb')
    else:
        tam, g = OBJETOS[n]
        a, b = lim(ps); k = tam / (b - a).max(); c = (a + b) / 2
        if n == 'lixeira':          # verde -> azul
            vis = set()
            for p in ps:
                t = getattr(p[4], 'baseColorTexture', None)
                if t is None or id(p[4]) in vis: continue
                vis.add(id(p[4])); h = np.array(t.convert('RGB').convert('HSV')).astype(int); v = (h[..., 0] > 45) & (h[..., 0] < 135) & (h[..., 1] > 40)
                h[..., 0] = np.where(v, 152 + (h[..., 0] - 90) // 6, h[..., 0]); p[4].baseColorTexture = Image.fromarray(h.astype(np.uint8), 'HSV').convert('RGB')
        for p in ps: p[0] = (p[0] - [c[0], a[1], c[2]]) * k
        info['mats'] = exporta(ps, S + n + '.glb')
    a, b = lim(ps)
    info['min'], info['max'] = [round(float(v), 3) for v in a], [round(float(v), 3) for v in b]
    info['tri'] = int(sum(len(p[1]) for p in ps))
    return info, previa(ps)


if __name__ == '__main__':
    import concurrent.futures as cf
    so = sys.argv[1].split(',') if len(sys.argv) > 1 else [n for n in list(CARROS) + list(OBJETOS) if os.path.exists(O + n + '.glb')]
    M = json.load(open(S + 'medidas.json')) if os.path.exists(S + 'medidas.json') else {}
    with cf.ProcessPoolExecutor(6) as ex: res = dict(zip(so, ex.map(um, so)))
    W = Image.new('RGB', (5 * 360, (len(so) + 4) // 5 * 246), 'white'); d = ImageDraw.Draw(W)
    for i, n in enumerate(so):
        info, im = res[n]; M[n] = info; p = (i % 5 * 360, i // 5 * 246); W.paste(im, p); d.text((p[0] + 4, p[1] + 231), '%s %d tri, rodas %s' % (n, info['tri'], list(info.get('rodas', []))), fill='black')
        print(n, info['min'], info['max'], info['tri'], info.get('rodas', ''), info['mats'])
    W.save(AQUI + '/previa.png'); json.dump(M, open(S + 'medidas.json', 'w'), indent=1)
