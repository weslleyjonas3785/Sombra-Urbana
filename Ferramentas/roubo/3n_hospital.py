# -*- coding: utf-8 -*-
"""ROUBO 3n (rodar.ps1 roubo/3n_hospital.py -Editor): recepcao do hospital. Refaz o modelo (mapa/malha.py: hospital, dentro_hospital) e poe a recepcionista,
o ponto do E (loja 26: divida, bandagem e kit medico), a placa e as luzes. Apaga e refaz so a pasta 'Hospital' do Outliner. Medidas em metros no eixo do predio (frente em -y)."""
import json, math, os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import malha
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))


def faz():
    E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
    A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); mat = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'folha_coqueiro': 'M_FolhaCoqueiro'}.get(n, 'MI_' + n))
    M = malha.MODELOS['hospital'](); log('materiais', M.mats); malha.salvar(M, '/Game/Mapa/Modelos/SM_hospital', mat, nanite=False)
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Hospital'])
    l = next(q for q in L['locais'] if q['tema'] == 'hospital'); ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang'])
    V = lambda x, y, z: unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100)

    def poe(c, x, y, z, giro, nome): a = AS.spawn_actor_from_class(c, V(x, y, z), unreal.Rotator(0, 0, g + giro)); a.set_actor_label(nome); a.set_folder_path('Hospital'); return a
    c = poe(E.load_blueprint_class('/Game/Roubo/BP_Coisa'), 0, -1.5, 1.2, 0, 'Falar com a recepcionista')
    next(q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha').set_collision_profile_name('NoCollision')
    for k, v in dict(Tipo=5, Nome='Falar com a recepcionista', Centro=V(0, -1.5, 1.35), SoRoubo=False, Loja=26, Alcance=260.0).items(): c.set_editor_property(k, v)
    a = poe(unreal.SkeletalMeshActor, 0, -.3, .16, 180, 'Recepcionista do hospital'); s = a.skeletal_mesh_component; s.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Female_Adult_05')); s.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    s.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_f_idle_waiting_01'), True, True, 0, 1)); s.set_editor_property('ld_max_draw_distance', 6000.0)
    t = poe(unreal.TextRenderActor, 0, -1.26, 2.75, -90, 'Placa RECEPCAO').text_render
    for k, v in dict(text='RECEPÇÃO', world_size=34.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=170, g=20, b=20, a=255)).items(): t.set_editor_property(k, v)
    for x, y in ((-2.2, -4.2), (2.2, -4.2), (0, .3)):
        p = poe(unreal.PointLight, x, y, 3.0, 0, 'Luz da recepcao').point_light_component; p.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=12.0, attenuation_radius=750.0, cast_shadows=False, max_draw_distance=5000.0, max_distance_fade_range=800.0, light_color=unreal.Color(r=235, g=242, b=255, a=255)).items(): p.set_editor_property(k, v)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('hospital ok', len(M.tri), 'triangulos')


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
