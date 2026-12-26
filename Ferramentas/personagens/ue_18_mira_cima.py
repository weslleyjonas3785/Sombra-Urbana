# -*- coding: utf-8 -*-
"""PERSONAGENS 18 (rodar.ps1 personagens/ue_18_mira_cima.py -Editor): olhar para cima e para baixo com a arma sem soltar a mao esquerda.
Refaz as poses de mira para cima (CU) e para baixo (CD) a partir da pose do meio: tronco leva metade do giro, bracos o giro inteiro, juntos; maos e arma nao mudam entre si.
E troca a conta do PitchN nos ABP: era o seno do angulo (30 graus viravam 45 nos bracos), agora e o angulo / 90. Rode depois de ue_14_maos_arma.py."""
import os, traceback, unreal
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_14_maos_arma.py', encoding='utf-8').read(); exec(_t[_t.index('import json'):_t.index("DED = [[")])
from editor_toolset.toolsets.blueprint import BlueprintTools as B
PAI = {}
def pai(o):
    if o not in PAI: PAI[o] = str(SM.get_bone_parent(corpo, o)).lower()
    return PAI[o]
FR = {'Bip01-Spine': 1 / 6, 'Bip01-Spine1': 2 / 6, 'Bip01-Spine2': 3 / 6, 'Bip01-Neck': .75, 'Bip01-Head': .9, 'Bip01-L-Clavicle': 1.0, 'Bip01-R-Clavicle': 1.0}      # parte do giro de cada osso


def pose(alvo, meio, graus):
    a, c = E.load_asset(alvo), E.load_asset(meio); L = {}; G = {}
    FR.update({k.lower(): v for k, v in list(FR.items())}); ossos = [str(t).lower() for t in AL.get_animation_track_names(a)]
    def l(o):
        if o not in L: L[o] = T(c, o, 0)
        return L[o]
    def g(o):
        if o in ('none', ''): return (0, 0, 0, 1)
        if o not in G: G[o] = qm(g(pai(o)), l(o)[1])
        return G[o]
    novo = {}
    def n(o):      # giro final no corpo
        if o in ('none', ''): return (0, 0, 0, 1)
        if o not in novo: novo[o] = qm(eixo((1, 0, 0), graus * FR[o]), g(o)) if o in FR else qm(n(pai(o)), l(o)[1])
        return novo[o]
    k = AL.get_num_frames(a) + 1; q = a.get_editor_property('controller'); q.open_bracket('mira', False); ok = 0
    for o in ossos:
        t, r, e = l(o); r = qm(qi(n(pai(o))), n(o)); ok += bool(q.set_bone_track_keys(o, [unreal.Vector(*t)] * k, [unreal.Quat(*r)] * k, [e] * k, False))
    q.close_bracket(False); log('spine1 meio', l('bip01-spine1')[1], 'pedido', qm(qi(n(pai('bip01-spine1'))), n('bip01-spine1')), 'lido', T(a, 'Bip01-Spine1', 0)[1], 'pai', pai('bip01-spine1'), 'giro', eixo((1, 0, 0), graus * FR['Bip01-Spine1']), 'quadros', k, 'nomes', ossos[:6]); E.save_loaded_asset(a, False); log(alvo.split('/')[-1], 'graus', graus, 'trilhas', ok, 'de', len(ossos))


try:
    for alvo, meio, graus in (('MM_Rifle_Idle_ADS_AO_CU_RB', 'MM_Rifle_Idle_ADS_AO_CC_RB', 89), ('MM_Rifle_Idle_ADS_AO_CD_RB', 'MM_Rifle_Idle_ADS_AO_CC_RB', -88.2), ('MF_Pistol_Idle_ADS_AO_CU_RB', 'MF_Pistol_Idle_ADS1_RB', 90), ('MF_Pistol_Idle_ADS_AO_CD_RB', 'MF_Pistol_Idle_ADS1_RB', -90)): pose(D + alvo, D + meio, graus)
    for n in ('AO_Rifle_RB', 'AO_Pistol_RB'): x = E.load_asset(D + n); x.modify(); E.save_loaded_asset(x, False)
    for abp in ('ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Escopeta_RB', 'ABP_TP_Smg_RB'):
        bp = E.load_asset(D + abp); gr = next(x for x in B.list_graphs(bp) if x.get_name() == 'EventGraph'); ed = unreal.BlueprintGraphEditor.get_graph_editor(gr); nos = B.find_nodes(gr)
        if any(str(x.get_node_title()).startswith('Asin') for x in nos): log(abp, 'ja estava'); continue
        poe = next(x for x in nos if 'Set PitchN' in str(x.get_node_title())); dt = next(x for x in nos if 'Dot Product' in str(x.get_node_title()))
        info = lambda x: B._get_node_info(x); acha = lambda x, lado, nome: next(p.get_editor_property('pin_id') for p in info(x).get_editor_property(lado) if str(p.get_editor_property('name')).lower().startswith(nome.lower()))
        s = ed.add_call_function_node('/Script/Engine.KismetMathLibrary:DegAsin'); m = ed.add_call_function_node('/Script/Engine.KismetMathLibrary:Multiply_DoubleDouble')
        s.set_node_pos(unreal.IntPoint(-700, 760)); m.set_node_pos(unreal.IntPoint(-600, 640))
        B.connect_pins(acha(dt, 'output_pins', 'Return'), acha(s, 'input_pins', 'A')); B.connect_pins(acha(s, 'output_pins', 'Return'), acha(m, 'input_pins', 'A')); B.set_pin_value(acha(m, 'input_pins', 'B'), '0.0111111'); B.connect_pins(acha(m, 'output_pins', 'Return'), acha(poe, 'input_pins', 'PitchN'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False); log(abp, 'PitchN agora vem de', [str(p)[:200] for p in info(poe).get_editor_property('input_pins')][1])
    log('mira cima ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()