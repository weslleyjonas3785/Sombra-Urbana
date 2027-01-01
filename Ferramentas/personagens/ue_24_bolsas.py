# -*- coding: utf-8 -*-
"""PERSONAGENS 24 (passos.ps1 personagens/ue_24_bolsas.py): mochilas media e grande = bolsas de viagem (duffel) da imagem do usuario (Pedidos_imagens/v37_duffel.webp): facetadas, atravessadas nas costas, com a alca no peito.
Grava SM_mochila_m e SM_mochila_g por cima; a cor e sempre o material 0 (M_bolsa_0 a 7, lista CorMoc de jogador.bp). Medidas em cm no corpo do jogador (ue_11_objetos.py: P0, faixa, curva)."""
import os, traceback
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_11_objetos.py', encoding='utf-8').read(); exec(_t[_t.index('import json'):_t.index("ALCA = [")]); exec(_t[_t.index('def curva('):_t.index('def alcas(')])
CORES = [(.085, .20, .030), (.022, .065, .26), (.018, .019, .022), (.30, .018, .016), (.42, .13, .012), (.12, .03, .22), (.17, .175, .185), (.46, .075, .20)]      # verde, azul, preto, vermelho, laranja, roxo, cinza, rosa
# alca no corpo: sai da ponta de cima, passa no ombro, cruza o peito e volta por baixo do outro braco
ALCA = [(17, -19, 141), (13.5, -15.5, 145.5), (11.5, -10.5, 151), (11, -4.5, 153.8), (10.8, 0, 153.4), (10, 5, 150.8), (8, 10, 146), (4.5, 13.2, 139.5), (.5, 14.6, 133), (-4.5, 14.7, 126), (-10, 13, 119), (-14.5, 9, 114.5), (-17.6, 3, 112), (-18.4, -3, 111), (-17.5, -9, 111), (-17, -16, 112)]


def bolsa(nome, comp, raio, n, qual):
    M = globals()['M'] = malha.Malha(); G = math.radians(27); cx, cz = 0, 126.5; cy = -15.5 - raio; h = comp / 2
    def L(x, y, z): c, s_ = math.cos(G), math.sin(G); return P0(cx + x * c - z * s_, cy + y, cz + x * s_ + z * c)      # da bolsa deitada para as costas; +y = contra o corpo
    dire = lambda *v: malha.norm(malha.V(L(*v), L(0, 0, 0))); EX, EY, EZ = dire(1, 0, 0), dire(0, 1, 0), dire(0, 0, 1); C = L(0, 0, 0)
    volta = [math.radians(22.5 + 45 * i) for i in range(9)]
    def anel(x, e): return [L(x, e * raio * math.cos(a), e * raio * .94 * math.sin(a)) for a in volta[:8]]
    def tira(pts, larg, esp, m, lado):      # fita que acompanha os pontos; lado = direcao da largura
        an = []
        for i, p in enumerate(pts):
            d = malha.norm(malha.V(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)])); f = malha.norm(malha.X(d, lado)); f = f if malha.P(f, malha.V(p, C)) > 0 else tuple(-v for v in f); an.append([tuple(p[j] + lado[j] * a + f[j] * b for j in range(3)) for a, b in ((-larg / 2, -.002), (larg / 2, -.002), (larg / 2, esp), (-larg / 2, esp))])
        for a, b in zip(an, an[1:]):
            cc = tuple((sum(p[k] for p in a) + sum(p[k] for p in b)) / 8 for k in range(3))
            for i in range(4): q = [a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]]; M.face(q, m, malha.norm(tuple(sum(p[k] for p in q) / 4 - cc[k] for k in range(3))))
        for a, b in ((an[0], an[1]), (an[-1], an[-2])): M.face(a, m, malha.norm(malha.V(a[0], b[0])))
    aneis = [(-h, .70), (-h + raio * .28, .95), (-h * .42, 1.03), (h * .05, 1.0), (h * .45, 1.03), (h - raio * .28, .95), (h, .70)]; A_ = [anel(x, e) for x, e in aneis]
    for a, b, (x0, _), (x1, _) in zip(A_, A_[1:], aneis, aneis[1:]):
        cc = L((x0 + x1) / 2, 0, 0)
        for i in range(8):      # duas faces por lado: facetada como na imagem
            q = [a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]]
            for tri in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): M.face(tri, 'cor', malha.norm(tuple(sum(p[k] for p in tri) / 3 - cc[k] for k in range(3))))
    for a, q in ((A_[0], -1), (A_[-1], 1)):
        for i in range(1, 7): M.face([a[0], a[i], a[i + 1]], 'cor', dire(q, 0, 0))
    for q in (-1, 1):      # duas fitas em volta e as pernas da alca de mao
        x = q * comp * .215; tira([L(x, 1.045 * raio * math.cos(a), .985 * raio * math.sin(a)) for a in volta], .052 * n, .007, 'fita', EX)
        tira([L(x, -raio * .42, raio * .90), L(x * .86, -raio * .40, raio * 1.28), L(x * .42, -raio * .38, raio * 1.48)], .030, .010, 'fita', EY)
        tira([L(q * (h - raio * .30), raio * .97 * math.cos(a), raio * .915 * math.sin(a)) for a in volta], .012, .004, 'vinco', EX)
        tira([L(q * h * .99, raio * .25, raio * .45), L(q * (h + 2.2), raio * .25, raio * .62)], .028, .008, 'metal', EY)
    tira([L(-comp * .10, -raio * .38, raio * 1.48), L(0, -raio * .38, raio * 1.51), L(comp * .10, -raio * .38, raio * 1.48)], .034, .020, 'cor', EY)
    # ziper em cima e bolso com ziper do lado de fora
    tira([L(-h * .86, -raio * .12, raio * .93), L(0, -raio * .12, raio * .98), L(h * .86, -raio * .12, raio * .93)], .016, .004, 'vinco', EY)
    tira([L(-comp * .15, -raio * .99, raio * .30), L(comp * .15, -raio * .99, raio * .30)], .030, .004, 'vinco', EZ); tira([L(-comp * .14, -raio * 1.02, raio * .30), L(comp * .14, -raio * 1.02, raio * .30)], .010, .004, 'metal', EZ)
    tira([L(-comp * .13, -raio * 1.04, raio * .30), L(-comp * .13, -raio * 1.04, raio * .02)], .012, .005, 'metal', EX)
    pts = [P0(*p) for p in curva(ALCA)]; faixa([L(h + 1.8, raio * .25, raio * .62)] + pts[2:-2] + [L(-h - 1.8, raio * .25, raio * .55)], .046, .008, 'fita')
    k = int(len(pts) * .47); faixa(pts[k - 3:k + 4], .058, .015, 'vinco')      # almofada no peito
    malha.salvar(M, '/Game/Roubo/Modelos/SM_mochila_' + nome, lambda m: cor[qual] if m == 'cor' else MT[m], nanite=False, colisao=False); x = E.load_asset('/Game/Roubo/Modelos/SM_mochila_' + nome); log('bolsa', nome, 'faces', len(M.tri), 'materiais', [w.material_interface.get_name() for w in x.static_materials])


try:
    cor = [liso('bolsa_%d' % i, c, .78) for i, c in enumerate(CORES)]; MT = {'fita': liso('bolsa_fita', (.018, .018, .02), .7), 'vinco': liso('bolsa_vinco', (.007, .007, .008), .8), 'metal': liso('bolsa_metal', (.20, .20, .21), .38)}
    bolsa('m', 46, 12.5, 1.0, 0); bolsa('g', 58, 15.5, 1.15, 1)
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
