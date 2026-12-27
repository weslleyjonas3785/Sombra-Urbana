# -*- coding: utf-8 -*-
"""MODELOS 6 (rodar.ps1 modelos/ue_6_aros.py -Editor): faz SM_<carro>_aro, a roda com o pneu destruido: a borracha encolhe ate o aro (K do raio) e fica rasgada.
Depois rode cidade/6_portas.py, que grava em cada carro."""
import math, os, traceback, unreal
E = unreal.EditorAssetLibrary; P = '/Game/Modelos/'; K = .74; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Modelos'], True)
    for d in sorted(E.list_assets(P, True, False)):
        d = d.split('.')[0]
        if not d.endswith('_roda') or '/SM_' not in d: continue
        sm = E.load_asset(d); q = d[:-5] + '_aro'
        if E.does_asset_exist(q): E.delete_asset(q)
        a = E.duplicate_asset(d, q); m = sm.get_static_mesh_description(0); vs = [unreal.VertexID(i) for i in range(m.get_vertex_count())]; vs = [v for v in vs if m.is_vertex_valid(v)]; ps = [m.get_vertex_position(v) for v in vs]; R = max(math.hypot(p.x, p.z) for p in ps); f = 0
        for v, p in zip(vs, ps):
            r = math.hypot(p.x, p.z)
            if r <= K * R: continue
            g = math.atan2(p.z, p.x); s = K * R * (1 + .035 * math.sin(g * 7) * math.sin(g * 3 + 1) + .03 * (r - K * R) / (R - K * R)) / r; m.set_vertex_position(v, unreal.Vector(p.x * s, p.y * .94, p.z * s)); f += 1
        a.build_from_static_mesh_descriptions([m], False, True); E.save_loaded_asset(a, False); b = a.get_bounding_box(); log(q.split('/')[-1], 'raio %.1f -> %.1f' % (R, b.max.z), 'pontos', len(vs), 'mexidos', f, 'materiais', len(a.static_materials) == len(sm.static_materials))
    log('aros ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()