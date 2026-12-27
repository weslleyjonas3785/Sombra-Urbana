# -*- coding: utf-8 -*-
"""MODELOS 5b (rodar.ps1 modelos/ue_5_portas.py -Editor, depois de 5_portas.py): faz /Game/Modelos/<carro>/SM_<carro>_aberto (sem as portas) e SM_<carro>_porta_FE, FD, TE, TD.
As vagas de material ficam na mesma ordem do SM_<carro>, para a tinta servir em tudo; Forro e Banco vao no fim. SO=nome1,nome2 so alguns."""
import glob, json, os, re, sys, time, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E = unreal.EditorAssetLibrary; P = '/Game/Modelos/'; t0 = time.time(); log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a))); SMs = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); so = [x for x in os.environ.get('SO', '').split(',') if x]; norma = lambda s: re.sub(r'[^A-Za-z0-9\-]', '_', s)


def cor(nome, c, asp):
    q = P + 'Base/MI_' + nome; mi = E.load_asset(q) if E.does_asset_exist(q) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_' + nome, P + 'Base', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML = unreal.MaterialEditingLibrary; ML.set_material_instance_parent(mi, E.load_asset(P + 'Base/M_Modelo')); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(*c, 1)); ML.set_material_instance_scalar_parameter_value(mi, 'Aspereza', asp); ML.update_material_instance(mi); E.save_loaded_asset(mi, False); return mi


FORRO, BANCO = cor('Forro', (.018, .018, .02), .75), cor('BancoCarro', (.045, .04, .038), .8)


def faz(caminho, partes, nomes, mats):
    M = malha.Malha(); M.mats = nomes
    for p in partes:
        k = nomes.index(norma(p['m'])); b = len(M.v); M.v += [(x, z, y) for x, y, z in p['v']]; M.n += [(x, z, y) for x, y, z in p['n']]; M.uv += [(u, 1 - v) for u, v in p['uv']]; M.cor += [(1, 1, 1, 1)] * len(p['v']); M.tri += [(a + b, c + b, d + b) for a, c, d in p['f']]; M.tm += [k] * len(p['f'])
    return malha.salvar(M, caminho, lambda n: mats[nomes.index(n)], nanite=False, colisao=False)


for f in sorted(glob.glob(A + '/portas/*.json')):
    c = os.path.basename(f)[:-5]
    if so and c not in so: continue
    D = json.load(open(f)); sm = E.load_asset(P + '%s/SM_%s' % (c, c)); sl = sm.static_materials; nomes = [norma(str(x.material_slot_name)) for x in sl]; mats = [x.material_interface for x in sl]; tem = {norma(p['m']) for p in D['corpo']} | {norma(p['m']) for d in D['portas'].values() for p in d['partes']}
    if tem - set(nomes) - {'Forro', 'Banco'}: log('ATENCAO', c, 'material sem vaga', tem - set(nomes))
    nomes += ['Forro', 'Banco']; mats += [FORRO, BANCO]
    a = faz(P + '%s/SM_%s_aberto' % (c, c), D['corpo'], nomes, mats); s0, s1 = sm.get_editor_property('body_setup'), a.get_editor_property('body_setup'); s1.set_editor_property('agg_geom', s0.get_editor_property('agg_geom')); s1.set_editor_property('collision_trace_flag', s0.get_editor_property('collision_trace_flag')); E.save_loaded_asset(a, False)
    ok = [str(x.material_slot_name) for x in a.static_materials] == nomes; r = []
    for k, d in D['portas'].items(): q = faz(P + '%s/SM_%s_porta_%s' % (c, c, k), d['partes'], nomes, mats); r.append((k, q.get_num_triangles(0), len(q.static_materials) == len(nomes)))
    log(c, 'corpo', a.get_num_triangles(0), 'de', sm.get_num_triangles(0), 'vagas iguais', ok, 'caixas', SMs.get_simple_collision_count(a), r)
log('portas ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()