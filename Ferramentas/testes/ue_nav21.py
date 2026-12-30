# -*- coding: utf-8 -*-
"""so mede: o que no mapa e nos blueprints entra na malha de navegacao (nao salva nada)"""
import os, unreal, collections
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); al = AS.get_all_level_actors(); K = collections.Counter(); err = collections.Counter(); IN = []; MOV = collections.Counter()
    def af(c):
        for n in ('can_ever_affect_navigation', 'bCanEverAffectNavigation'):
            try: return bool(c.get_editor_property(n))
            except Exception as e: err[type(c).__name__ + ' ' + str(e)[:90]] += 1
        return None
    for a in al:
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            v = af(c); K[(a.get_class().get_name(), type(c).__name__, v)] += 1
            if v and isinstance(c, unreal.InstancedStaticMeshComponent): IN.append((c.get_instance_count(), a.get_actor_label(), str(c.get_collision_profile_name())))
            if v and c.get_editor_property('mobility') == unreal.ComponentMobility.MOVABLE: MOV[(a.get_class().get_name(), c.get_name())] += 1
    log('erros', err.most_common(4)); [log('  ', *k, n) for k, n in K.most_common(45)]; log('moveis que afetam', MOV.most_common(40)); log('instancias', sorted(IN, reverse=True)[:14])
    SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); FL = unreal.SubobjectDataBlueprintFunctionLibrary
    for p in sorted(unreal.EditorAssetLibrary.list_assets('/Game/Roubo', False)):
        b = unreal.load_asset(p) if '/BP_' in p else None
        if not isinstance(b, unreal.Blueprint): continue
        o_ = {FL.get_object(SO.k2_find_subobject_data_from_handle(h)) for h in SO.k2_gather_subobject_data_for_blueprint(b)}; q = [o.get_name() for o in o_ if isinstance(o, unreal.PrimitiveComponent) and af(o) and o.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION]
        if q: log('BP', b.get_name(), len(q), sorted(q)[:14])
except Exception:
    import traceback; unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()