# -*- coding: utf-8 -*-
"""ROUBO 0g (rodar.ps1 roubo/0g_lanches39.py -Editor): SM_pizza_fatia (fatia de 20 cm) e SM_misto (misto quente cortado ao meio), em /Game/Roubo/Modelos; frente em -y."""
import math, os, sys, traceback, unreal
F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(F, 'mapa')); import malha
E = unreal.EditorAssetLibrary; ml = unreal.MaterialEditingLibrary; P = '/Game/Roubo/Modelos/'; ma = {n: E.load_asset(P + 'M_pizza_' + n) for n in ('massa', 'queijo', 'molho', 'folha')}
def prisma(M, pts, z, h, m, lado=None, r=0.0):
    """poligono (x, y) anti-horario levantado de z a z+h"""
    M.face([(x, y, z + h) for x, y in pts], m, (0, 0, 1)); M.face([(x, y, z) for x, y in pts][::-1], m, (0, 0, -1))
    for i in range(len(pts)): a, b = pts[i], pts[(i + 1) % len(pts)]; n = (b[1] - a[1], a[0] - b[0], 0); M.face([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + h), (a[0], a[1], z + h)], lado or m, n)
try:
    for n, c in dict(pao=(.80, .47, .17), casca=(.50, .22, .06), marca=(.26, .10, .025), miolo=(.90, .74, .47), presunto=(.86, .30, .27), derretido=(.98, .66, .10)).items():
        k = 'M_misto_' + n; m = E.load_asset(P + k) if E.does_asset_exist(P + k) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(k, P[:-1], unreal.Material, unreal.MaterialFactoryNew()); ml.delete_all_material_expressions(m)
        x = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); x.set_editor_property('constant', unreal.LinearColor(*c, 1)); ml.connect_material_property(x, '', unreal.MaterialProperty.MP_BASE_COLOR)
        y = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); y.set_editor_property('r', .6); ml.connect_material_property(y, '', unreal.MaterialProperty.MP_ROUGHNESS); ml.recompile_material(m); E.save_loaded_asset(m, False); ma[n] = m
    # fatia: ponta em -y, borda de massa em +y
    M = malha.Malha(); L = .20; A = 27; y0 = -.11; arco = lambda r, n=12: [(r * math.sin(math.radians(A - 2 * A * k / n)), y0 + r * math.cos(math.radians(A - 2 * A * k / n))) for k in range(n + 1)]
    prisma(M, [(0, y0)] + arco(L), 0, .007, 'massa'); prisma(M, [(0, y0 + .006)] + arco(L - .020), .007, .003, 'molho'); prisma(M, [(0, y0 + .003)] + arco(L - .025), .010, .005, 'queijo')
    b = arco(L - .006, 16)
    for p, q in zip(b, b[1:]):      # borda gordinha: tubo em volta do arco
        for k in range(8):
            a1, a2 = math.tau * k / 8, math.tau * (k + 1) / 8; f = lambda c, t: (c[0] * (1 + .016 * math.cos(t) / L), y0 + (c[1] - y0) * (1 + .016 * math.cos(t) / L), .012 + .013 * math.sin(t)); m_ = (a1 + a2) / 2
            M.face([f(p, a1), f(q, a1), f(q, a2), f(p, a2)], 'massa', (p[0] / L * math.cos(m_), (p[1] - y0) / L * math.cos(m_), math.sin(m_)))
    for s in (0, -1):
        c = b[s]; n = (math.cos(math.radians(A)) * (1 if s == 0 else -1), -math.sin(math.radians(A)), 0); M.face([(c[0] * (1 + .016 * math.cos(t) / L), y0 + (c[1] - y0) * (1 + .016 * math.cos(t) / L), .012 + .013 * math.sin(t)) for t in [math.tau * k / 8 for k in range(8)]], 'massa', n)
    for x, y in ((0, -.010), (-.035, .050), (.036, .042)): M.cilindro(x, y, .015, .021, .003, 'molho', 18, .019)
    for x, y, g in ((.006, .060, 20), (-.018, .018, 70), (.022, .010, 130)): M.caixa(x, y, .015, .020, .009, .002, 'folha', g)
    for x, y, h in ((.012, -.062, .020), (-.030, -.038, .014)): M.caixa(x, y, .012 - h, .010, .006, h, 'queijo', 30 if x > 0 else -30)      # queijo escorrendo
    x = malha.salvar(M, P + 'SM_pizza_fatia', lambda n: ma[n], nanite=False, colisao=False); unreal.log('MAPA fatia %s' % x.get_bounding_box())
    # misto quente: pao de forma tostado cortado na diagonal; a metade da frente mostra o recheio
    M = malha.Malha(); T = .062
    def metade(cx, cy, z, k=1):      # triangulo com o corte virado para -y
        g = lambda e, q=0: [(cx - T * 1.414 * e, cy - q), (cx + T * 1.414 * e, cy - q), (cx + .010, cy + T * 1.35 * e), (cx - .010, cy + T * 1.35 * e)]
        prisma(M, g(1), z, .002, 'pao', 'casca'); prisma(M, g(.985), z + .002, .012, 'miolo', 'miolo'); prisma(M, g(1.02, .003), z + .014, .004, 'derretido'); prisma(M, g(1.0, .005), z + .018, .005, 'presunto'); prisma(M, g(1.03, .004), z + .023, .004, 'derretido'); prisma(M, g(.985), z + .027, .012, 'miolo', 'miolo'); prisma(M, g(1), z + .039, .003, 'pao', 'casca')
        for d in (-.045, -.015, .015, .045): M.caixa(cx + d, cy + (T * 1.35 - abs(d)) * .42, z + .0421, .006, (T * 1.35 - abs(d)) * .74, .0008, 'marca')
        for d, h in ((-.05, .010), (.018, .016), (.055, .008)): M.caixa(cx + d, cy - .005, z + .018 - h, .012, .004, h, 'derretido')
    metade(-.012, -.045, 0); metade(.016, .040, .004)
    x = malha.salvar(M, P + 'SM_misto', lambda n: ma[n], nanite=False, colisao=False); unreal.log('MAPA misto %s' % x.get_bounding_box())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()