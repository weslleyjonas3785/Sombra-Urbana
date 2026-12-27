# -*- coding: utf-8 -*-
"""ROUBO 0b (rodar.ps1 roubo/0b_protecao.py -Editor): camera, caixa de alarme com teclado, sirene, porta de aco e batente dos fundos com as pecas da Fab
(/Game/Lojas/protecao, vindas de modelos/1b_seguranca.py + modelos/ue_8_lojas.py). Grava por cima de /Game/Roubo/Modelos/SM_camera, SM_alarme_fechado e SM_porta_fundos; cria SM_sirene, SM_batente_fundos, SM_suporte_camera, SM_aviso_alarme."""
import math, os, sys, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'mapa')); import malha
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); mat = lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n)
TODAS = [E.load_asset(a) for a in E.list_assets('/Game/Lojas/protecao', True)]; TODAS = [m for m in TODAS if isinstance(m, unreal.StaticMesh)]


def junta(nome, ini, colisao):
    dm = unreal.new_object(unreal.DynamicMesh); mats = []; GA, GM = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_Materials; ms = [m for m in TODAS if ini in m.get_name()]; assert ms, (ini, [m.get_name() for m in TODAS])
    for q in ms:
        d = unreal.new_object(unreal.DynamicMesh); GA.copy_mesh_from_static_mesh(q, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); x = [s.material_interface for s in q.static_materials]; [mats.append(i) for i in x if i not in mats]
        for i in range(len(x)): GM.remap_material_i_ds(d, i, 500 + i)
        for i, m in enumerate(x): GM.remap_material_i_ds(d, 500 + i, mats.index(m))
        unreal.GeometryScript_MeshEdits.append_mesh(dm, d, unreal.Transform())
    m = malha.gravar(dm, PM + nome, mats, [x.get_name() for x in mats], False, colisao); b = m.get_bounding_box(); log(nome, 'pecas', len(ms), [round(v, 1) for v in b.min.to_tuple()], [round(v, 1) for v in b.max.to_tuple()], 'tri', m.get_num_triangles(0), [x.get_name() for x in mats])


try:
    junta('camera', 'cctv', True); junta('alarme_fechado', 'teclado', True); junta('sirene', 'sirene', False); junta('porta_fundos', 'folha_aco', True); junta('batente_fundos', 'batente_aco', True)
    M = malha.Malha(); M.caixa(-.35, 0, -.03, .7, .05, .05, 'escuro', fundo=True); M.caixa(-.7, 0, -.13, .04, .2, .25, 'escuro', fundo=True); M.viga((-.68, 0, -.12), (-.3, 0, -.02), .03, 'escuro'); malha.salvar(M, PM + 'suporte_camera', mat, nanite=False, colisao=False)
    M = malha.Malha(); M.caixa(0, -.012, 0, .4, .02, .3, 'amarelo', fundo=True); M.caixa(0, -.024, .02, .36, .006, .26, 'escuro', fundo=True)      # placa amarela: raio e linhas de texto
    M.caixa(-.09, -.03, .06, .1, .006, .18, 'amarelo', fundo=True); M.caixa(-.09, -.034, .12, .02, .004, .1, 'escuro', fundo=True); M.caixa(-.09, -.034, .08, .02, .004, .02, 'escuro', fundo=True)
    for k in range(4): M.caixa(.07, -.03, .07 + .05 * k, .16 - .03 * (k % 2), .006, .02, 'branco' if k else 'vermelho', fundo=True)
    malha.salvar(M, PM + 'aviso_alarme', mat, nanite=False, colisao=False); log('protecao pronta')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()