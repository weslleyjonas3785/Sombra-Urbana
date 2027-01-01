"""so mede: portas repetidas (duas portas na mesma parede, a menos de 4,5 m) em todos os lugares"""
import unreal, traceback, os
try:
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
    P = []
    for a in AS.get_all_level_actors():
        L = a.get_actor_label(); n = a.get_class().get_name()
        if n == 'BP_Coisa_C':
            t = a.get_editor_property('Tipo')
            if 'orta' in L or 'orta' in str(a.get_editor_property('Nome')): P.append((a, L, t, str(a.get_folder_path()), a.get_actor_location(), a.get_actor_rotation().yaw))
        elif 'orta' in L: P.append((a, L, n, str(a.get_folder_path()), a.get_actor_location(), a.get_actor_rotation().yaw))
    log('portas', len(P)); import math; tipos = {}
    for i, p in enumerate(P):
        for q in P[i + 1:]:
            d = q[4] - p[4]
            if abs(d.z) < 100 and d.length() < 450 and abs(math.sin(math.radians(p[5] - q[5]))) < .1:
                y = math.radians(p[5]); fora = abs(-d.x * math.sin(y) + d.y * math.cos(y))
                if fora < 60: tipos.setdefault((p[1].split(' ')[0:3].__str__(), q[1].split(' ')[0:3].__str__()), []).append((p[1], q[1], p[3], p[2], q[2], round(d.length()), [round(v) for v in p[4].to_tuple()]))
    for k, v in tipos.items(): log(len(v), v[:3])
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()