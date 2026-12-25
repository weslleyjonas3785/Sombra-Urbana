# -*- coding: utf-8 -*-
"""ROUBO 3c (rodar.ps1 roubo/3c_assenta.py -Editor, depois de 3b): nada flutua. Encosta cada objeto na superficie logo abaixo dele e avisa
o que ficou sem apoio ou com a beirada para fora. SO_VER=1 so mostra."""
import math, os, time, traceback, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 5: return
        unreal.unregister_slate_post_tick_callback(_h)
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='assenta'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SL = unreal.SystemLibrary; V = unreal.Vector
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
TIPOS = (0, 3, 7, 16, 18, 19); al = AS.get_all_level_actors(); it = []
for a in al:
    if a.get_class().get_name().startswith('BP_Coisa'):
        if a.get_editor_property('Tipo') in TIPOS: it.append(a)
    elif isinstance(a, unreal.StaticMeshActor) and a.get_actor_label() in ('Mostruario', 'Expositor', 'Caixa'): it.append(a)
baixo = [a for a in it if a.get_actor_label() in ('Expositor', 'Caixa')]; it = baixo + [a for a in it if a not in baixo]      # primeiro os apoios
gente = [a for a in al if a.get_class().get_name().startswith(('BP_Pedestre', 'BP_Carro', 'SkeletalMeshActor'))]


def caixa(a):
    c = next((c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() in ('Malha', 'StaticMeshComponent0') and c.static_mesh), None)
    if not c: return None
    b = c.static_mesh.get_bounding_box(); t = c.get_world_transform(); ps = [unreal.MathLibrary.transform_location(t, V(x, y, z)) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y) for z in (b.min.z, b.max.z)]
    return c, ps, min(p.z for p in ps)


def raio(p, z0, z1, ig):
    h = SL.line_trace_single(mundo, V(p.x, p.y, z0), V(p.x, p.y, z1), CH, True, ig, unreal.DrawDebugTrace.NONE, True); return h.to_tuple()[4].z if h else None


mexi = 0; semapoio, beirada, maior = [], [], []
for a in it:
    q = caixa(a)
    if not q: continue
    c, ps, zb = q; ig = [a] + gente; mx = sum(p.x for p in ps) / 8; my = sum(p.y for p in ps) / 8; quem = '%s / %s' % (a.get_actor_label(), str(a.get_folder_path()).replace('Becos/', ''))
    if a.get_actor_label() != 'Expositor' : ig = ig
    z = raio(V(mx, my, 0), zb + 14, zb - 160, ig)
    if z is None: semapoio.append(quem); continue
    # os quatro cantos (70% para dentro) tem de ter o mesmo apoio
    pe = sorted(ps, key=lambda p: p.z)[:4]; fora = 0
    for p in pe:
        y = raio(V(mx + (p.x - mx) * .7, my + (p.y - my) * .7, 0), zb + 14, zb - 160, ig); fora += y is None or y < z - 3
    if fora: beirada.append('%s (%d cantos)' % (quem, fora))
    d = z - zb
    if abs(d) > .4:
        mexi += 1
        if abs(d) > 4: maior.append('%s %.0f cm' % (quem, d))
        if os.environ.get('SO_VER') != '1': a.set_actor_location(a.get_actor_location() + V(0, 0, d + .1), False, False)
log('objetos', len(it), 'ajustados', mexi); log('mexeu mais de 4 cm', len(maior), maior[:60]); log('sem apoio', len(semapoio), semapoio[:40]); log('beirada para fora', len(beirada), beirada[:60])
if os.environ.get('SO_VER') != '1': log('salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
