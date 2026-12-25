# -*- coding: utf-8 -*-
"""CIDADE 2 (dentro da Unreal, editor completo: ver Ferramentas/rodar.ps1): cria os Blueprints
/Game/Cidade/BP_Pedestre e BP_Carro. O comportamento esta nos textos PEDESTRE e CARRO logo abaixo.
Notacao: G.Nome le a variavel, S.Nome grava. Medidas em cm e cm/s."""
import os, re, sys, time, traceback, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType
E = unreal.EditorAssetLibrary
SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
FL = unreal.SubobjectDataBlueprintFunctionLibrary
PG = '/Game/Cidade'
log = lambda *a: unreal.log('MAPA ' + ' '.join(str(x) for x in a))
SPL = '"/Script/Engine.SplineComponent"'

# reaproveita quem ficou longe do jogador: sorteia um ponto fora da vista, entre PERTO e LONGE (cm)
RECICLA = '''
      (S.Achou false)
      (for k (range 8)
        (if (not G.Achou)
          (S.TmpI (Math|Random|RandomIntegerInRange 0 (- (Utilities|Array|Length G.Rotas) 1)))
          (S.Rota (Utilities|Array|Get(acopy) G.Rotas G.TmpI))
          (bind sc (Utilities|Casting|CastToSplineComponent :Object (Actor|GetComponentByClass :self G.Rota :ComponentClass %(spl)s))
            (:then
              (S.TmpD (Math|Random|RandomFloatInRange 0.0 (Spline|GetSplineLength :self sc)))
              (bind pp (Spline|GetLocationAtDistanceAlongSpline :self sc :Distance G.TmpD :CoordinateSpace "World"))
              (bind cam (Game|GetPlayerCameraManager 0))
              (bind dd (Math|Vector|Distance(Vector) pp jog))
              (bind naFrente (Math|Vector|DotProduct (Math|Vector|Normalize (- pp (Camera|GetCameraLocation :self cam))) (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self cam))))
              (if (and (and (> dd %(perto)s) (< dd %(longe)s)) (or (> dd %(visto)s) (< naFrente 0.25)))
                (bind (h2 ocupado) (Collision|SphereTraceForObjects :Start pp :End (+ pp (Math|Vector|MakeVector 0.0 0.0 50.0)) :Radius %(espaco)s :ObjectTypes (Utilities|Array|MakeArray (Utilities|Enum|LiteralenumEObjectTypeQuery "%(tipo)s"))))
                (if (not ocupado)
                  (S.Spl sc)
                  (S.Comp (Spline|GetSplineLength :self sc))
                  (S.Dist G.TmpD)
                  (S.Achou true)))))))
'''

CARRO = '''
(event EventBeginPlay
  (if (!= G.Raio 51.0)
    (Rendering|Material|SetMaterial :self G.Carroceria :ElementIndex 1 :Material G.Pintura))
  (bind todas (Actor|GetAllActorsWithTag :Tag "RotaCarro"))
  (S.Rotas todas)
  (bind sc (Utilities|Casting|CastToSplineComponent :Object (Actor|GetComponentByClass :self G.Rota :ComponentClass %(spl)s))
    (:then
      (S.Spl sc)
      (S.Comp (Spline|GetSplineLength :self sc)))))

(event EventTick (DeltaSeconds)
  (if (> G.Comp 100.0)
    (S.Vel (Math|Interpolation|FInterpToConstant G.Vel G.VelAlvo DeltaSeconds (select (< G.VelAlvo G.Vel) 1000.0 300.0)))
    (S.Dist (Math|Float|%%(Float) (+ G.Dist (* G.Vel DeltaSeconds)) G.Comp))
    (bind fr (Spline|GetLocationAtDistanceAlongSpline :self G.Spl :Distance (Math|Float|%%(Float) (+ G.Dist 135.0) G.Comp) :CoordinateSpace "World"))
    (bind tr (Spline|GetLocationAtDistanceAlongSpline :self G.Spl :Distance (Math|Float|%%(Float) (+ G.Dist (- G.Comp 135.0)) G.Comp) :CoordinateSpace "World"))
    (Transformation|SetActorLocationAndRotation :NewLocation (Math|Vector|Lerp(Vector) tr fr 0.5) :NewRotation (Math|Rotator|MakeRotFromX (- fr tr)))
    (bind giro (Math|Rotator|MakeRotator :Roll 0.0 :Pitch (/ (* (* G.Vel DeltaSeconds) -57.3) G.Raio) :Yaw 0.0))
    (Transformation|AddLocalRotation :self G.Roda1 :DeltaRotation giro)
    (Transformation|AddLocalRotation :self G.Roda2 :DeltaRotation giro)
    (Transformation|AddLocalRotation :self G.Roda3 :DeltaRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch (/ (* (* G.Vel DeltaSeconds) 57.3) G.Raio) :Yaw 0.0))
    (Transformation|AddLocalRotation :self G.Roda4 :DeltaRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch (/ (* (* G.Vel DeltaSeconds) 57.3) G.Raio) :Yaw 0.0))
    (S.Relogio (+ G.Relogio DeltaSeconds))
    (if (> G.Relogio 0.15)
      (S.Relogio 0.0)
      (bind alto (Math|Vector|MakeVector 0.0 0.0 90.0))
      (bind p1 (Spline|GetLocationAtDistanceAlongSpline :self G.Spl :Distance (Math|Float|%%(Float) (+ G.Dist 330.0) G.Comp) :CoordinateSpace "World"))
      (bind p2 (Spline|GetLocationAtDistanceAlongSpline :self G.Spl :Distance (Math|Float|%%(Float) (+ G.Dist (+ 650.0 (* G.Vel 0.8))) G.Comp) :CoordinateSpace "World"))
      (bind (hit bateu) (Collision|SphereTraceForObjects :Start (+ p1 alto) :End (+ p2 alto) :Radius 65.0 :ObjectTypes (Utilities|Array|MakeArray (Utilities|Enum|LiteralenumEObjectTypeQuery "ObjectTypeQuery3"))))
      (bind curva (Math|Vector|DotProduct (Transformation|GetActorForwardVector) (Spline|GetDirectionAtDistanceAlongSpline :self G.Spl :Distance (Math|Float|%%(Float) (+ G.Dist (+ 300.0 (* G.Vel 0.8))) G.Comp) :CoordinateSpace "World")))
      (S.VelAlvo (select bateu 0.0 (select (< curva 0.5) 330.0 (select (< curva 0.93) 520.0 G.VelMax))))
      (bind jog (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0)))
      (if (> (Math|Vector|Distance(Vector) (Transformation|GetActorLocation) jog) 18000.0)
''' + RECICLA.replace('\n      ', '\n        ') + ''')))) '''

PEDESTRE = '''
(event EventBeginPlay
  (bind todas (Actor|GetAllActorsWithTag :Tag "RotaPedestre"))
  (S.Rotas todas)
  (Components|Animation|PlayAnimation :self G.Corpo :NewAnimToPlay G.AnimAnda :bLooping true)
  (Components|Animation|SetPlayRate :self G.Corpo :Rate (/ G.VelBase G.VelNatural))
  (Components|Animation|SetPosition :self G.Corpo :InPos (Math|Random|RandomFloatInRange 0.0 0.9) :bFireNotifies false)
  (bind sc (Utilities|Casting|CastToSplineComponent :Object (Actor|GetComponentByClass :self G.Rota :ComponentClass %(spl)s))
    (:then
      (S.Spl sc)
      (S.Comp (Spline|GetSplineLength :self sc)))))

(event EventTick (DeltaSeconds)
  (if (> G.Comp 100.0)
    (if (== G.Estado 0)
      (S.Dist (Math|Float|%%(Float) (+ (+ G.Dist G.Comp) (* (* (* G.VelBase G.Fator) G.Sentido) DeltaSeconds)) G.Comp))
      (bind lado (* (Spline|GetRightVectorAtDistanceAlongSpline :self G.Spl :Distance G.Dist :CoordinateSpace "World") (* G.Lado G.Sentido)))
      (bind dir (* (Spline|GetDirectionAtDistanceAlongSpline :self G.Spl :Distance G.Dist :CoordinateSpace "World") (Math|Vector|MakeVector G.Sentido G.Sentido 0.0)))
      (Transformation|SetActorLocationAndRotation :NewLocation (+ (Spline|GetLocationAtDistanceAlongSpline :self G.Spl :Distance G.Dist :CoordinateSpace "World") lado) :NewRotation (Math|Interpolation|RInterpTo (Transformation|GetActorRotation) (Math|Rotator|MakeRotFromX dir) DeltaSeconds 5.0))
      (else
        (S.Tempo (- G.Tempo DeltaSeconds))
        (if G.Interno
          (bind d2 (Spline|GetRightVectorAtDistanceAlongSpline :self G.Spl :Distance G.Dist :CoordinateSpace "World"))
          (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterpTo (Transformation|GetActorRotation) (Math|Rotator|MakeRotFromX (* d2 G.OlhaPara)) DeltaSeconds 4.0)))
        (if (< G.Tempo 0.0)
          (S.Estado 0)
          (Components|Animation|PlayAnimation :self G.Corpo :NewAnimToPlay G.AnimAnda :bLooping true)
          (Components|Animation|SetPlayRate :self G.Corpo :Rate (/ G.VelBase G.VelNatural)))))
    (S.Relogio (+ G.Relogio DeltaSeconds))
    (if (> G.Relogio 0.3)
      (S.Relogio 0.0)
      (bind jogador (Game|GetPlayerPawn 0))
      (bind jog (Transformation|GetActorLocation :self jogador))
      (bind eu (Transformation|GetActorLocation))
      (bind ponta (+ (+ eu (Math|Vector|MakeVector 0.0 0.0 95.0)) (* (Transformation|GetActorForwardVector) 60.0)))
      (if (== G.Estado 0)
        (bind (hit bateu) (Collision|SphereTraceForObjects :Start ponta :End (+ ponta (* (Transformation|GetActorForwardVector) 70.0)) :Radius 20.0 :ObjectTypes (Utilities|Array|MakeArray (Utilities|Enum|LiteralenumEObjectTypeQuery "ObjectTypeQuery3"))))
        (if (and bateu (< (Math|Vector|Distance(Vector) eu jog) 260.0))
          (S.Estado 1)
          (S.Tempo 1.6)
          (Components|Animation|PlayAnimation :self G.Corpo :NewAnimToPlay G.AnimPara :bLooping true)
          (else
            (bind novo (select bateu 0.45 1.0))
            (if (!= novo G.Fator)
              (S.Fator novo)
              (Components|Animation|SetPlayRate :self G.Corpo :Rate (* novo (/ G.VelBase G.VelNatural))))
            (S.TmpI (Math|Float|Truncate (Spline|GetInputKeyValueAtDistanceAlongSpline :self G.Spl :Distance G.Dist)))
            (if (or (and G.Interno (!= G.TmpI G.Indice)) (and (not G.Interno) (< (Math|Random|RandomFloatInRange 0.0 1.0) 0.006)))
              (S.Indice G.TmpI)
              (S.Estado 1)
              (S.Tempo (Math|Random|RandomFloatInRange 5.0 13.0))
              (Components|Animation|PlayAnimation :self G.Corpo :NewAnimToPlay G.AnimPara :bLooping true)))))
      (if (and (not G.Interno) (> (Math|Vector|Distance(Vector) eu jog) 13500.0))
''' + RECICLA.replace('\n      ', '\n        ') + ''')))) '''


existia = set()
SO_BP = os.environ.get('BP_SO', '')     # BP_SO=BP_Carro mexe so nele


def bp(nome):
    p = PG + '/' + nome
    if E.does_asset_exist(p):          # ja existe: so o comportamento e reescrito (variaveis e componentes ficam)
        existia.add(nome)
        return E.load_asset(p)
    return B.create(PG, nome, unreal.Actor.static_class())


def comp(b, classe, nome):
    """acrescenta um componente ao Blueprint e devolve o modelo dele para configurar"""
    h = SO.k2_gather_subobject_data_for_blueprint(b)[0]
    p = unreal.AddNewSubobjectParams()
    p.set_editor_property('parent_handle', h); p.set_editor_property('new_class', classe); p.set_editor_property('blueprint_context', b)
    n, erro = SO.add_new_subobject(p)
    SO.rename_subobject(n, unreal.Text(nome))
    o = FL.get_object(SO.k2_find_subobject_data_from_handle(n))
    assert o, erro
    return o


def var(b, nome, tipo, lista=False):
    if nome in [str(v) for v in B.list_variables(b)]: return       # ja existe: variavel nova pode ser acrescentada sem recriar o Blueprint
    k = ContainerType.ARRAY if lista else None
    if isinstance(tipo, str): B.add_variable(b, nome, tipo, None, k)
    else: B.add_object_variable(b, nome, tipo.static_class(), None, k)
    B.set_variable_instance_editable(b, nome, True)


COMUNS = [('Rota', unreal.Actor), ('Spl', unreal.SplineComponent), ('Comp', 'float'), ('Dist', 'float'), ('Relogio', 'float'), ('Achou', 'bool'), ('TmpI', 'int'), ('TmpD', 'float')]
c = bp('BP_Carro')
if 'BP_Carro' not in existia:
    for n, t in COMUNS + [('Vel', 'float'), ('VelAlvo', 'float'), ('VelMax', 'float'), ('Raio', 'float'), ('Policia', 'bool')]: var(c, n, t)
    var(c, 'Rotas', unreal.Actor, True)
    cx = comp(c, unreal.BoxComponent, 'Caixa')
    cx.set_editor_property('box_extent', unreal.Vector(225, 92, 62)); cx.set_editor_property('relative_location', unreal.Vector(8, 0, 78))
    cx.set_collision_profile_name('BlockAllDynamic'); cx.set_collision_object_type(unreal.CollisionChannel.ECC_PAWN)   # mesmo tipo dos pedestres: um so raio enxerga gente e carro
    for n in ('Carroceria', 'Vidros', 'Roda1', 'Roda2', 'Roda3', 'Roda4', 'Giroflex'):
        o = comp(c, unreal.StaticMeshComponent, n)
        o.set_collision_profile_name('NoCollision'); o.set_editor_property('ld_max_draw_distance', 24000.0 if n == 'Carroceria' else 14000.0)
    for n in ('Letreiro1', 'Letreiro2'):
        o = comp(c, unreal.TextRenderComponent, n)
        o.set_editor_property('ld_max_draw_distance', 8000.0); o.set_editor_property('cast_shadow', False); o.set_text('')
    B.compile_blueprint(c)

var(c, 'Pintura', unreal.MaterialInterface)
B.compile_blueprint(c)

p = bp('BP_Pedestre')
if 'BP_Pedestre' not in existia:
    for n, t in COMUNS + [('VelBase', 'float'), ('VelNatural', 'float'), ('Sentido', 'float'), ('Lado', 'float'), ('Fator', 'float'), ('Tempo', 'float'), ('OlhaPara', 'float'), ('Estado', 'int'), ('Indice', 'int'), ('Interno', 'bool'), ('AnimAnda', unreal.AnimSequence), ('AnimPara', unreal.AnimSequence)]: var(p, n, t)
    var(p, 'Rotas', unreal.Actor, True)
    cp = comp(p, unreal.CapsuleComponent, 'Capsula')
    cp.set_editor_property('capsule_half_height', 90.0); cp.set_editor_property('capsule_radius', 28.0); cp.set_editor_property('relative_location', unreal.Vector(0, 0, 91))
    cp.set_collision_profile_name('Pawn')
    k = comp(p, unreal.SkeletalMeshComponent, 'Corpo')
    k.set_editor_property('relative_rotation', unreal.Rotator(0, 0, -90))
    k.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    k.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
    k.set_editor_property('enable_update_rate_optimizations', True)
    k.set_editor_property('ld_max_draw_distance', 17000.0)
    k.set_collision_profile_name('NoCollision')
    B.compile_blueprint(p)


def escreve(b, dsl):
    if SO_BP and b.get_name() != SO_BP: return
    g = B.get_graph(b, 'EventGraph')
    for n in B.find_nodes(g, ''): B.delete_node(n)
    ids = {}

    def no(m):
        k = ('Get' if m[1] == 'G' else 'Set') + m[2]
        if k not in ids:
            a = [x for x in B.find_node_types(g, k) if x.split('|')[-1] == k and x.startswith('Variables|')]
            assert a, 'sem no para ' + k
            ids[k] = a[0]
        return '(%s)' % ids[k] if m[1] == 'G' else ids[k]
    B.write_graph_dsl(g, re.sub(r'\b([GS])\.(\w+)', no, dsl))
    B.compile_blueprint(b)
    E.save_loaded_asset(b, False)
    log(b.get_name(), 'nos no grafo:', len(B.find_nodes(g, '')))


def fase2():
    escreve(c, CARRO % dict(spl=SPL, perto='7000.0', longe='17000.0', visto='12500.0', espaco='900.0', tipo='ObjectTypeQuery3'))
    escreve(p, PEDESTRE % dict(spl=SPL, perto='4500.0', longe='12800.0', visto='9500.0', espaco='90.0', tipo='ObjectTypeQuery3'))
    log('blueprints ok')


# as variaveis novas so aparecem para o grafo depois de alguns quadros do editor
_t = time.time()


def _espera(dt):
    if time.time() - _t < 4: return
    unreal.unregister_slate_post_tick_callback(_h)
    try: fase2()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


_h = unreal.register_slate_post_tick_callback(_espera)
