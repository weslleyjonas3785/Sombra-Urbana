# -*- coding: utf-8 -*-
"""ROUBO 3o (rodar.ps1 roubo/3o_delegacia.py -Editor): 1) recepcao da delegacia: refaz o modelo (mapa/malha.py: delegacia), poe o agente, o ponto do E (loja 27: pagar a multa), placas e luzes.
Apaga e refaz so a pasta 'Delegacia dentro' do Outliner. Medidas em metros no eixo do predio (frente em -y).
2) so tres policias: guarda de bairro (farda azul, pol_crown), normal (farda preta com quepe, pol_charger) e forte (tatico, pol_ranger). Viatura de outro modelo vira copia de uma dessas; farda de outro tipo e trocada.
Rode de novo depois de 3_becos.py ou 3_povoar.py (antes de cidade/8_semaforos.py)."""
import os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import malha
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); FARDA = dict(pol_crown='Police_Male_01', pol_charger='Police_Male_03', pol_ranger='Police_Male_02')


def faz():
    E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); mat = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'folha_coqueiro': 'M_FolhaCoqueiro'}.get(n, 'MI_' + n))
    M = malha.delegacia(); log('materiais', M.mats); at = AS.get_all_level_actors(); AS.destroy_actors([a for a in at if str(a.get_folder_path()) == 'Delegacia dentro']); at = AS.get_all_level_actors()
    pr = next(a for a in at if a.get_actor_label() == 'Delegacia' and isinstance(a, unreal.StaticMeshActor)); atual = pr.static_mesh_component.static_mesh.get_path_name().split('.')[0]; log('modelo', atual); malha.salvar(M, atual, mat, nanite=False); T = pr.get_actor_transform(); g = pr.get_actor_rotation().yaw
    V = lambda x, y, z: unreal.MathLibrary.transform_location(T, unreal.Vector(x * 100, y * 100, z * 100))

    def poe(c, x, y, z, giro, nome): a = AS.spawn_actor_from_class(c, V(x, y, z), unreal.Rotator(0, 0, g + giro)); a.set_actor_label(nome); a.set_folder_path('Delegacia dentro'); return a
    c = poe(E.load_blueprint_class('/Game/Roubo/BP_Coisa'), 0, -.9, 1.15, 0, 'Falar com o agente')
    next(q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha').set_collision_profile_name('NoCollision')
    for k, v in dict(Tipo=5, Nome='Falar com o agente', Centro=V(0, -.9, 1.3), SoRoubo=False, Loja=27, Alcance=260.0).items(): c.set_editor_property(k, v)
    a = poe(unreal.SkeletalMeshActor, 0, .35, .11, 180, 'Agente da delegacia'); s = a.skeletal_mesh_component; s.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Police_Male_03')); s.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    s.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_m_idle_waiting_01'), True, True, 0, 1)); s.set_editor_property('ld_max_draw_distance', 6000.0)
    for x, y, z, w, txt, cor, giro in ((0, -.66, 2.72, 30.0, 'ATENDIMENTO E MULTAS', (20, 45, 110), -90), (-4.12, -2.4, 2.32, 17.0, 'PROCURADOS', (170, 20, 20), 0)):
        t = poe(unreal.TextRenderActor, x, y, z, giro, 'Placa ' + txt).text_render
        for k, v in dict(text=txt, world_size=w, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)).items(): t.set_editor_property(k, v)
    for x, y in ((-2.2, -3.4), (2.2, -3.4), (0, .9)):
        p = poe(unreal.PointLight, x, y, 3.0, 0, 'Luz da delegacia dentro').point_light_component; p.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=12.0, attenuation_radius=750.0, cast_shadows=False, max_draw_distance=5000.0, max_distance_fade_range=800.0, light_color=unreal.Color(r=235, g=242, b=255, a=255)).items(): p.set_editor_property(k, v)
    # ---- viaturas: tres modelos
    carros = [a for a in at if a.get_class().get_name().startswith('BP_Carro') and a.get_editor_property('Policia')]; por = {}; [por.setdefault(str(a.get_editor_property('Modelo')), []).append(a) for a in carros]; log('viaturas antes', {k: len(v) for k, v in por.items()})
    for v in [a for a in carros if str(a.get_editor_property('Modelo')) not in FARDA]:
        novo = min(('pol_crown', 'pol_charger'), key=lambda k: len(por[k])); b = AS.duplicate_actor(por[novo][0]); b.set_actor_transform(v.get_actor_transform(), False, True)
        for q in ('Rota', 'Dist', 'Vel', 'VelAlvo', 'VelMax', 'Relogio'): b.set_editor_property(q, v.get_editor_property(q))
        b.set_actor_label(v.get_actor_label().rsplit('_pol_', 1)[0] + '_' + novo); b.set_folder_path(str(v.get_folder_path())); por[novo].append(b); AS.destroy_actor(v)
    for k in FARDA:
        for a in por[k]:
            for s in a.get_components_by_class(unreal.SkeletalMeshComponent):
                if s.get_name() in ('Motorista', 'Carona'): s.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_' + FARDA[k]))
    log('viaturas agora', {k: len(por[k]) for k in FARDA})
    # ---- fardas a pe: so guarda de bairro e normal
    n = 0
    for a in AS.get_all_level_actors():
        if a.get_class().get_name().startswith('BP_Carro'): continue
        for s in a.get_components_by_class(unreal.SkeletalMeshComponent):
            m = s.get_skeletal_mesh_asset() if hasattr(s, 'get_skeletal_mesh_asset') else s.get_editor_property('skeletal_mesh_asset'); m = m.get_name() if m else ''
            if m.startswith('SKM_Police') and m not in ('SKM_Police_Male_01', 'SKM_Police_Male_03'): s.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Police_Male_01')); n += 1; log('  farda trocada', a.get_actor_label(), m)
    log('fardas trocadas a pe', n)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('delegacia ok', len(M.tri), 'triangulos')


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
