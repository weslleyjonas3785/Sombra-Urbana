# -*- coding: utf-8 -*-
"""MODELOS 4 (dentro da Unreal, rodar.ps1 modelos/ue_4_colisao.py -Editor; depois de ue_2 e ue_3): deixa carros e moveis solidos.
Carro: duas caixas (lataria e cabine). MOVEIS: uma caixa. TRIANGULOS: usa a propria forma. O resto (coisas pequenas) continua sem colisao."""
import os, unreal
E = unreal.EditorAssetLibrary; P = '/Game/Modelos/'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
CARROS = ('japones86', 'jipe_g', 'mazda3', 'picape78', 'picape_jp', 'ranger', 'sedan2010', 'sedan80s', 'sedan83', 'van', 'luxo_laranja', 'luxo_azul', 'luxo_jdm')
MOVEIS = ('caixa', 'cama', 'sofa', 'mesa', 'bancada', 'maquina', 'lixeira', 'cofre'); TRIANGULOS = ('cofre_gigante3',)
SMs = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def caixa(x0, x1, y0, y1, z0, z1):
    c = unreal.KBoxElem(); [c.set_editor_property(k, float(v)) for k, v in (('x', x1 - x0), ('y', y1 - y0), ('z', z1 - z0))]
    c.set_editor_property('center', unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return c


for n in CARROS + MOVEIS + TRIANGULOS:
    m = E.load_asset(P + n + '/SM_' + n); b = m.get_bounding_box(); a, z = b.min, b.max; s = m.get_editor_property('body_setup'); F = unreal.CollisionTraceFlag
    if n in TRIANGULOS: s.set_editor_property('collision_trace_flag', F.CTF_USE_COMPLEX_AS_SIMPLE)
    else:
        h = z.z - a.z; cx = [caixa(a.x, z.x, a.y, z.y, a.z, z.z)]
        if n in CARROS: g = .92 if n == 'van' else .52; cx = [caixa(a.x * .98, z.x * .98, a.y * .9, z.y * .9, a.z, a.z + h * .62), caixa(a.x * g, z.x * g, a.y * .78, z.y * .78, a.z + h * .5, z.z)]
        ag = s.get_editor_property('agg_geom'); ag.set_editor_property('box_elems', cx); s.set_editor_property('agg_geom', ag); s.set_editor_property('collision_trace_flag', F.CTF_USE_SIMPLE_AS_COMPLEX)
    E.save_loaded_asset(m, False); log(n, 'caixas', SMs.get_simple_collision_count(m))
log('colisao ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()