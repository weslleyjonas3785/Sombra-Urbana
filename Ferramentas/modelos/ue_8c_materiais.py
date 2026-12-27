# -*- coding: utf-8 -*-
"""MODELOS 8c (rodar.ps1 modelos/ue_8c_materiais.py -Editor, depois de ue_8_lojas.py e 1c_texturas.py): traz as texturas de modelos/original/lojas/tex para /Game/Lojas/Tex, cria os
materiais M_Loja* e um MI por material e troca nas pecas. Depois: 1c_texturas.py limpa (Unreal fechada), roubo/0b_protecao.py e roubo/3p_lojas.py."""
import json, os, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/original/lojas/tex/'; E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); t0 = time.time(); P = '/Game/Lojas'
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a))); MP = unreal.MaterialProperty; ST = unreal.MaterialSamplerType
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); plano = json.load(open(A + 'plano.json'))


def mestre(nome, luz, dupla, amostra):
    c = '%s/%s' % (P, nome); m = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset(nome, P, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); m.set_editor_property('two_sided', dupla)

    def ex(k, x, y, **a):
        e = ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + k), x, y)
        for q, v in a.items(): e.set_editor_property(q, v)
        return e

    def tex(n, y, tipo): return ex('TextureSampleParameter2D', -900, y, parameter_name=n, texture=amostra[n], sampler_type=tipo)

    def vezes(a, sa, n, y):
        p = ex('ScalarParameter', -600, y + 150, parameter_name=n, default_value=1.0); q = ex('Multiply', -300, y); ML.connect_material_expressions(a, sa, q, 'A'); ML.connect_material_expressions(p, '', q, 'B'); return q
    d, o, n = tex('D', 0, ST.SAMPLERTYPE_COLOR), tex('M', 400, ST.SAMPLERTYPE_MASKS), tex('N', 800, ST.SAMPLERTYPE_NORMAL); ML.connect_material_property(d, 'RGB', MP.MP_BASE_COLOR); ML.connect_material_property(n, 'RGB', MP.MP_NORMAL)
    ML.connect_material_property(vezes(o, 'G', 'Rug', 400), '', MP.MP_ROUGHNESS); ML.connect_material_property(vezes(o, 'B', 'Met', 700), '', MP.MP_METALLIC)
    if luz: ML.connect_material_property(vezes(tex('E', 1200, ST.SAMPLERTYPE_COLOR), 'RGB', 'Forca', 1200), '', MP.MP_EMISSIVE_COLOR)
    m.set_editor_property('used_with_nanite', True); ML.recompile_material(m); E.save_loaded_asset(m, False); return m


try:
    nomes = sorted({c[k] for c in plano for k in 'dmne' if c.get(k)}); fal = [n for n in nomes if not E.does_asset_exist('%s/Tex/%s' % (P, n))]; ts = []
    for n in fal:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=A + n + '.png', destination_path=P + '/Tex', automated=True, save=False, replace_existing=True).items(): t.set_editor_property(k, v)
        ts.append(t)
    AT.import_asset_tasks(ts); T = {}; TC = unreal.TextureCompressionSettings; log('texturas novas', len(fal), 'de', len(nomes))
    for n in nomes:
        x = T[n] = E.load_asset('%s/Tex/%s' % (P, n)); q = n[2]
        x.set_editor_property('compression_settings', TC.TC_NORMALMAP if q == 'N' else TC.TC_MASKS if q == 'M' else TC.TC_DEFAULT); x.set_editor_property('srgb', q in 'DE')
        if q == 'N': x.set_editor_property('flip_green_channel', True)
    E.save_directory(P + '/Tex', True, True); am = {k: next(T[n] for n in nomes if n[2] == k) for k in 'DMNE'}; reto = E.load_asset('/Engine/EngineMaterials/DefaultNormal')
    ms = {(l, d): mestre('M_Loja' + ('Luz' if l else '') + ('Dupla' if d else ''), l, d, am) for l in (False, True) for d in (False, True)}; vidro = E.load_asset('/Game/Mapa/Materiais/M_VidroLoja'); feito, por = {}, {}
    for c in plano:
        ch = (c.get('d'), c.get('m'), c.get('n'), c.get('e'), c['dupla'], c.get('rug'), c.get('met'))
        if c['vidro']: mi = vidro
        elif ch in feito: mi = feito[ch]
        else:
            n = 'MI_L_' + c['nome'].replace('MI_', '').replace('M_', '').replace(' ', '_'); q = P + '/Mat/' + n; mi = E.load_asset(q) if E.does_asset_exist(q) else AT.create_asset(n, P + '/Mat', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            ML.set_material_instance_parent(mi, ms[(bool(c['e']), c['dupla'])])
            for k in 'dmne':
                t = T.get(c.get(k)) or (reto if k == 'n' else None)
                if t: ML.set_material_instance_texture_parameter_value(mi, k.upper(), t)
            ML.set_material_instance_scalar_parameter_value(mi, 'Rug', c['rug'] or .35); ML.set_material_instance_scalar_parameter_value(mi, 'Met', c['met'])
            if c['e']: ML.set_material_instance_scalar_parameter_value(mi, 'Forca', min(c['forca'], 4))
            ML.update_material_instance(mi); feito[ch] = mi
        por[(c['kit'], c['glb'], c['nome'])] = mi
    E.save_directory(P + '/Mat', False, True); us = {(c['kit'], c['glb']) for c in plano}; q = 0; falta = set()
    for a in E.list_assets(P, True):
        s = a.split('.')[0].split('/')
        if len(s) < 6 or (s[3], s[4]) not in us or 'StaticMeshes' not in s or 'convcol' in a: continue
        o = E.load_asset(a)
        if not isinstance(o, unreal.StaticMesh): continue
        for i, x in enumerate(o.static_materials):
            for n in (str(x.material_slot_name), x.material_interface.get_name() if x.material_interface else ''):
                mi = por.get((s[3], s[4], n))
                if mi: o.set_material(i, mi); break
            else: falta.add((s[4], str(x.material_slot_name)))
        q += 1; E.save_loaded_asset(o, False)
    log('materiais', len(feito), 'pecas', q, 'sem material', len(falta), sorted(falta)[:12])
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
