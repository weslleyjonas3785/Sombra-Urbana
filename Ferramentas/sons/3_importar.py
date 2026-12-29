# -*- coding: utf-8 -*-
"""SONS 3 (dentro da Unreal, rodar.ps1 sons\3_importar.py): importa wav/*.wav para /Game/Roubo/Sons.
Nomes com _loop tocam sem parar. ALCANCE diz ate quantos metros cada som e ouvido (o que nao esta na lista toca igual em todo lugar)."""
import glob, os, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); P = '/Game/Roubo/Sons'
E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
ALCANCE = {'tiro_': (6, 260), 'sirene': (12, 230), 'alarme_loop': (8, 120), 'motor_loop': (5, 60), 'carro_': (6, 60), 'explosao': (15, 400), 'fogo_loop': (3, 40), 'batida': (4, 80), 'vidro': (2, 40), 'atropela': (3, 40), 'campainha': (6, 45), 'mordida': (2, 12), 'gole': (2, 12), 'bandagem': (2, 12), 'splash': (3, 40), 'bracada': (2, 20), 'amb_pessoas': (6, 30), 'freada': (4, 60), 'buzina': (5, 80), 'porta_': (2, 28), 'voz_papo': (6, 28), 'voz_': (9, 60), 'digitando': (2, 22), 'chamando': (2, 18), 'atende': (2, 18), 'macarico': (3, 35), 'notas': (2, 12),
           'recarga': (3, 30), 'pneu_fura': (5, 90), 'impacto': (2, 40), 'gazua': (2, 15), 'furadeira': (3, 45), 'broca': (5, 70), 'corta': (2, 20), 'cofre': (2, 20), 'algema': (2, 18), 'amb_restaurante': (5, 16), 'amb_loja': (5, 15), 'passo': (2, 20), 'lixeira': (2, 18)}
FORA = ('voz_jogador',)
ts = []
# vozes: wav/pt vai para Sons (o principal), wav/en e wav/es para Sons/en e Sons/es; efeitos: wav/*.wav
def pasta(f): i = os.path.basename(os.path.dirname(f)); return P + ('/' + i if i in ('en', 'es') else '')
for f in sorted(x for x in glob.glob(A + '/wav/*.wav') if not os.path.basename(x).startswith('voz_')) + sorted(glob.glob(A + '/wav/??/voz_*.wav')):
    if os.environ.get('SO') and not any(s in f.replace('\\', '/') for s in os.environ['SO'].split(',')): continue
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = pasta(f); t.destination_name = os.path.basename(f)[:-4]; t.automated = True; t.replace_existing = True; t.save = False; ts.append(t)
AT.import_asset_tasks(ts)


def alcance(k):
    p = P + '/Alcance/SA_' + k.strip('_')
    a = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset('SA_' + k.strip('_'), P + '/Alcance', unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    s = a.get_editor_property('attenuation'); d0, d1 = ALCANCE[k]
    s.set_editor_property('attenuation_shape_extents', unreal.Vector(d0 * 100, 0, 0)); s.set_editor_property('falloff_distance', d1 * 100.0)
    s.set_editor_property('distance_algorithm', unreal.AttenuationDistanceModel.NATURAL_SOUND); s.set_editor_property('d_b_attenuation_at_max', -50.0)
    a.set_editor_property('attenuation', s); E.save_loaded_asset(a, False); return a


sa = {k: alcance(k) for k in ALCANCE}; n = 0
for t in ts:
    w = E.load_asset(t.destination_path + '/' + t.destination_name); assert w, t.destination_name
    w.set_editor_property('looping', t.destination_name.endswith('_loop'))
    k = next((k for k in ALCANCE if t.destination_name.startswith(k) and not t.destination_name.startswith(FORA)), None)
    w.set_editor_property('attenuation_settings', sa.get(k)); n += k is not None
    E.save_loaded_asset(w, False)
if not E.does_asset_exist(P + '/Mix_Geral'): E.save_loaded_asset(AT.create_asset('Mix_Geral', P, unreal.SoundMix, unreal.SoundMixFactory()), False)
unreal.log('MAPA sons importados %d, com alcance %d' % (len(ts), n))
import os
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
