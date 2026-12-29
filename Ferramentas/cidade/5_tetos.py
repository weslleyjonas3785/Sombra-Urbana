"""CIDADE 5a (sons/ambiente/Scripts/python.exe cidade/5_tetos.py modelos/pronto): mede a altura da lataria bem em cima da cabeca de quem senta na frente (|y| 28 a 46 cm), a cada 10 cm. Grava tetos.json, lido por 5_bancos.py.
Usa a superficie dos triangulos, nao os vertices: o teto desce perto da porta e a cabeca furava ali."""
import glob, json, os, sys, numpy as np, trimesh
D = sys.argv[1]; R = {}; C = .02; X0, NX, Y0, NY = -1.3, 160, .28, 9
for f in sorted(glob.glob(D + '/*_roda.glb')):
    n = os.path.basename(f)[:-9]; m = trimesh.load(D + '/' + n + '.glb', force='mesh'); T = m.triangles.copy(); T = T[(T[:, :, 0].max(1) > X0) & (T[:, :, 0].min(1) < X0 + NX * C)]; H = np.full((2, NX, NY), -1.0)
    for s in (0, 1):
        t = T.copy(); t[:, :, 2] *= 1 if s else -1; t = t[(t[:, :, 2].max(1) > Y0) & (t[:, :, 2].min(1) < Y0 + NY * C)]
        for a, b, c in t:
            d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9: continue
            i0, i1 = max(0, int((min(a[0], b[0], c[0]) - X0) / C)), min(NX - 1, int((max(a[0], b[0], c[0]) - X0) / C)); k0, k1 = max(0, int((min(a[2], b[2], c[2]) - Y0) / C)), min(NY - 1, int((max(a[2], b[2], c[2]) - Y0) / C))
            if i1 < i0 or k1 < k0: continue
            x, y = np.meshgrid(X0 + (np.arange(i0, i1 + 1) + .5) * C, Y0 + (np.arange(k0, k1 + 1) + .5) * C, indexing='ij'); u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (y - a[2])) / d; v = ((b[0] - a[0]) * (y - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; ok = (u >= -.01) & (v >= -.01) & (u + v <= 1.01)
            z = np.where(ok, a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]), -1); q = H[s, i0:i1 + 1, k0:k1 + 1]; np.maximum(q, z, out=q)
    H = H.min(0) if (H.max((1, 2)) > .5).all() else H.max(0); o = {}
    for k in range(-12, 17):
        i = int((k / 10 - X0) / C); q = H[max(0, i - 3):i + 3]; mx = q.max()
        if mx > 0: o[str(k)] = round(float(q[q > .85 * mx].min()), 3)
    R[n] = o
antes = json.load(open(D + '/tetos.json'))
for n in R: print(n.ljust(12), 'x -10..60 cm  antes', [round(100 * antes.get(n, {}).get(str(k), 0)) for k in range(-1, 7)], 'agora', [round(100 * R[n].get(str(k), 0)) for k in range(-1, 7)])
json.dump(R, open(D + '/tetos.json', 'w'))