# -*- coding: utf-8 -*-
"""TESTE (rodar.ps1 testes/solidos.py -Editor): lista tudo que e grande e nao segura jogador nem tiro (sem colisao)."""
import collections, os, unreal
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); T = AS.get_all_level_actors(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
C, V = unreal.CollisionChannel, unreal.CollisionResponseType; ruim = collections.Counter(); bom = collections.Counter(); pasta = {}
for a in T:
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.static_mesh
        if not m: continue
        b = m.get_bounding_box(); t = [round((q - p) / 100, 1) for p, q in zip(b.min.to_tuple(), b.max.to_tuple())]
        if sorted(t)[1] < .3 or max(t) < .6: continue
        s = m.get_editor_property('body_setup'); n = unreal.EditorStaticMeshLibrary.get_simple_collision_count(m) if hasattr(unreal, 'EditorStaticMeshLibrary') else -1
        f = s.get_editor_property('collision_trace_flag') if s else None
        q = c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION; vis = c.get_collision_response_to_channel(C.ECC_VISIBILITY) == V.ECR_BLOCK; pw = c.get_collision_response_to_channel(C.ECC_PAWN) == V.ECR_BLOCK
        k = (m.get_name(), tuple(t), 'colide %s tiro %s gente %s formas %s %s' % (q, vis, pw, n, str(f).split('.')[-1].split(':')[0]))
        qt = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
        simples = n > 0 or (f == unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        (bom if q and vis and pw and simples else ruim)[k] += qt; pasta[k] = str(a.get_folder_path())
log('solidos', len(bom), 'sem segurar', len(ruim))
for k, n in ruim.most_common(120): log(n, *k, '|', pasta[k])
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()