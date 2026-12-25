# -*- coding: utf-8 -*-
"""Passo 6 (dentro da Unreal): mapa na tela (tecla M), nome do bairro e resgate do mar.
Cria /Game/Mapa/Jogo/BP_MapaHUD e BP_ResgateDoMar e liga o HUD no GameMode."""
import json, os, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType
AQUI = os.path.dirname(os.path.abspath(__file__))
E = unreal.EditorAssetLibrary
L = json.load(open(os.path.join(AQUI, 'layout.json'), encoding='utf-8'))
MW, MH = L['tam']
PJ = '/Game/Mapa/Jogo'
log = lambda *a: unreal.log('MAPA ' + ' '.join(str(x) for x in a))

t = unreal.AssetImportTask()
t.filename, t.destination_path, t.destination_name = os.path.join(AQUI, 'mapa_original.png'), PJ, 'T_MapaDaCidade'
t.automated, t.replace_existing, t.save = True, True, False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tx = E.load_asset(PJ + '/T_MapaDaCidade')
tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
tx.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tx.set_editor_property('never_stream', True)
E.save_loaded_asset(tx, False)


# solta as referencias antigas antes de recriar os Blueprints
gm = E.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode')
unreal.get_default_object(gm.generated_class()).set_editor_property('hud_class', unreal.HUD.static_class())
B.compile_blueprint(gm)
E.save_loaded_asset(gm, False)
unreal.SystemLibrary.collect_garbage()


def bp(nome, pai):
    p = PJ + '/' + nome
    if E.does_asset_exist(p): E.delete_asset(p)
    return B.create(PJ, nome, pai)


# ------------------------------------------------ HUD
h = bp('BP_MapaHUD', unreal.HUD.static_class())
B.add_variable(h, 'MapaAberto', 'bool')
B.add_variable(h, 'Bairro', 'int')
B.add_variable(h, 'BairroAntes', 'int')
B.add_variable(h, 'MomentoTroca', 'float')
B.add_variable(h, 'Nomes', 'string', None, ContainerType.ARRAY)
B.add_variable(h, 'Grade', 'int', None, ContainerType.ARRAY)
B.compile_blueprint(h)
r = bp('BP_ResgateDoMar', unreal.Actor.static_class())
B.add_variable(r, 'UltimoSeco', 'Vector')
B.compile_blueprint(r)

def fase2():
    g = B.get_graph(h, 'EventGraph')
    CEL = 12
    NX, NY = MW // CEL, MH // CEL + 1
    dsl = '''
    (event EventReceiveDrawHUD (SizeX SizeY)
      (bind sx (Math|Conversions|ToFloat(Integer) SizeX))
      (bind sy (Math|Conversions|ToFloat(Integer) SizeY))
      (bind pc (HUD|GetOwningPlayerController))
      (bind quem (HUD|GetOwningPawn))
      (if (Game|Player|WasInputKeyJustPressed :self pc :Key "M")
        (Variables|Default|SetMapaAberto (not (Variables|Default|GetMapaAberto))))
      (bind loc (Transformation|GetActorLocation :self quem))
      (bind px (+ (.x loc) %(ox)s))
      (bind py (+ (.y loc) %(oy)s))
      (bind ix (Math|Float|Truncate (/ px %(cel)s)))
      (bind iy (Math|Float|Truncate (/ py %(cel)s)))
      (if (and (and (>= ix 0) (< ix %(nx)d)) (and (>= iy 0) (< iy %(ny)d)))
        (Variables|Default|SetBairro (Utilities|Array|Get(acopy) (Variables|Default|GetGrade) (+ (* iy %(nx)d) ix)))
        (else (Variables|Default|SetBairro 0)))
      (if (!= (Variables|Default|GetBairro) (Variables|Default|GetBairroAntes))
        (Variables|Default|SetBairroAntes (Variables|Default|GetBairro))
        (Variables|Default|SetMomentoTroca (Utilities|Time|GetGameTimeinSeconds)))
      (bind nome (Utilities|Array|Get(acopy) (Variables|Default|GetNomes) (Variables|Default|GetBairro)))
      (bind esc (/ sy 1080.0))
      (HUD|DrawRect :RectColor "(R=0.0,G=0.0,B=0.0,A=0.55)" :ScreenX (* esc 36.0) :ScreenY (- sy (* esc 118.0)) :ScreenW (* esc 470.0) :ScreenH (* esc 82.0))
      (HUD|DrawRect :RectColor "(R=1.0,G=0.6,B=0.05,A=1.0)" :ScreenX (* esc 36.0) :ScreenY (- sy (* esc 118.0)) :ScreenW (* esc 7.0) :ScreenH (* esc 82.0))
      (HUD|DrawText :Text nome :TextColor "(R=1.0,G=1.0,B=1.0,A=1.0)" :ScreenX (* esc 60.0) :ScreenY (- sy (* esc 110.0)) :Font "/Engine/EngineFonts/Roboto.Roboto" :Scale (* esc 1.7))
      (HUD|DrawText :Text "M  -  abrir ou fechar o mapa" :TextColor "(R=0.8,G=0.8,B=0.8,A=1.0)" :ScreenX (* esc 61.0) :ScreenY (- sy (* esc 66.0)) :Font "/Engine/EngineFonts/Roboto.Roboto" :Scale (* esc 0.95))
      (if (Variables|Default|GetMapaAberto)
        (bind w (* sx 0.84))
        (bind a (* w 0.5625))
        (bind x0 (* sx 0.08))
        (bind y0 (/ (- sy a) 2.0))
        (HUD|DrawRect :RectColor "(R=0.0,G=0.0,B=0.0,A=0.6)" :ScreenX 0.0 :ScreenY 0.0 :ScreenW sx :ScreenH sy)
        (HUD|DrawTexture :Texture "%(tex)s" :ScreenX x0 :ScreenY y0 :ScreenW w :ScreenH a :TextureU 0.0 :TextureV 0.0 :TextureUWidth 1.0 :TextureVHeight 1.0 :TintColor "(R=1.0,G=1.0,B=1.0,A=1.0)")
        (bind mx (+ x0 (* w (/ px %(mw)s))))
        (bind my (+ y0 (* a (/ py %(mh)s))))
        (bind ls (Math|Vector|GetForwardVector (Pawn|GetControlRotation :self pc)))
        (HUD|DrawLine :StartScreenX mx :StartScreenY my :EndScreenX (+ mx (* (.x ls) (* esc 34.0))) :EndScreenY (+ my (* (.y ls) (* esc 34.0))) :LineColor "(R=1.0,G=0.1,B=0.1,A=1.0)" :LineThickness (* esc 5.0))
        (HUD|DrawRect :RectColor "(R=1.0,G=1.0,B=1.0,A=1.0)" :ScreenX (- mx (* esc 11.0)) :ScreenY (- my (* esc 11.0)) :ScreenW (* esc 22.0) :ScreenH (* esc 22.0))
        (HUD|DrawRect :RectColor "(R=1.0,G=0.05,B=0.05,A=1.0)" :ScreenX (- mx (* esc 8.0)) :ScreenY (- my (* esc 8.0)) :ScreenW (* esc 16.0) :ScreenH (* esc 16.0))))
    ''' % dict(ox='%.1f' % (MW * 50), oy='%.1f' % (MH * 50), cel='%.1f' % (CEL * 100), nx=NX, ny=NY, tex=tx.get_path_name(), mw='%.1f' % (MW * 100), mh='%.1f' % (MH * 100))
    B.write_graph_dsl(g, dsl)
    B.compile_blueprint(h)


    def dentro(x, y, pol):
        r, j = False, len(pol) - 1
        for i in range(len(pol)):
            (xi, yi), (xj, yj) = pol[i], pol[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: r = not r
            j = i
        return r


    grade = []
    for iy in range(NY):
        for ix in range(NX):
            x, y = (ix + .5) * CEL, (iy + .5) * CEL
            k = next((i + 1 for i, b in enumerate(L['bairros']) if dentro(x, y, b['pol'])), 0)
            if not k:
                for p in L['pontes']:
                    if p['a'][0] < x < p['b'][0] and abs(y - p['a'][1]) < 16: k = len(L['bairros']) + 1 + L['pontes'].index(p)
            grade.append(k)
    cdo = unreal.get_default_object(h.generated_class())
    cdo.set_editor_property('Grade', grade)
    cdo.set_editor_property('Nomes', ['Orla'] + [b['nome'] for b in L['bairros']] + [p['nome'] for p in L['pontes']])
    E.save_loaded_asset(h, False)
    log('HUD ok, grade', len(grade))

    # ------------------------------------------------ resgate do mar
    g = B.get_graph(r, 'EventGraph')
    B.write_graph_dsl(g, '''
    (event EventTick (DeltaSeconds)
      (bind quem (Game|GetPlayerPawn 0))
      (Utilities|IsValid quem
        (:"Is Valid"
          (bind loc (Transformation|GetActorLocation :self quem))
          (if (< (.z loc) -120.0)
            (Transformation|SetActorLocation :self quem :NewLocation (+ (Variables|Default|GetUltimoSeco) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 60.0)) :bTeleport true)
            (else
              (if (and (> (.z loc) 220.0) (== (.z (Transformation|GetVelocity :self quem)) 0.0))
                (Variables|Default|SetUltimoSeco loc)))))))
    ''')
    B.compile_blueprint(r)
    E.save_loaded_asset(r, False)

    gm = E.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode')
    unreal.get_default_object(gm.generated_class()).set_editor_property('hud_class', h.generated_class())
    B.compile_blueprint(gm)
    E.save_loaded_asset(gm, False)

    LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    m = unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in AS.get_all_level_actors():
        if a.get_actor_label() == 'ResgateDoMar': AS.destroy_actor(a)
    a = AS.spawn_actor_from_class(r.generated_class(), unreal.Vector(0, 0, 3000), unreal.Rotator(0, 0, 0), False)
    a.set_actor_label('ResgateDoMar')
    ini = next(x for x in AS.get_all_level_actors() if x.get_actor_label() == 'InicioDoJogador')
    unreal.get_default_object(r.generated_class()).set_editor_property('UltimoSeco', ini.get_actor_location())
    E.save_loaded_asset(r, False)
    unreal.EditorLoadingAndSavingUtils.save_map(m, '/Game/Mapa/Ilhas')
    for k in (h, r): log(k.get_name(), 'nos no grafo:', len(B.find_nodes(B.get_graph(k, 'EventGraph'), '')))
    log('jogo ok')


# As variaveis novas so aparecem para o grafo depois de alguns quadros do editor: a segunda parte espera 4 s.
# Rode no editor completo (console: py caminho/ue_5_jogo.py), nao como commandlet.
import time, traceback
_t = time.time()


def _espera(dt):
    if time.time() - _t < 4: return
    unreal.unregister_slate_post_tick_callback(_h)
    try: fase2()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


_h = unreal.register_slate_post_tick_callback(_espera)
