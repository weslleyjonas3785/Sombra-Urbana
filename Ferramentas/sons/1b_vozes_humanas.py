# -*- coding: utf-8 -*-
"""SONS 1b (Python do ambiente, fora da Unreal): regrava as falas de 1_vozes.py com voz mais humana.
Modelo: Qwen3-TTS 1.7B VoiceDesign em ONNX (Apache 2.0), em modelo/qwen_vd. A voz e a atuacao saem de uma descricao
escrita (GENTE + ATUA abaixo); nenhuma voz e de pessoa real. O som NAO passa por filtro: so corta o silencio e acerta o volume.
Grava em wav_novo/<idioma>/ e confere no Whisper; o resultado fica em vozes_humanas.json. So depois de conferir e que vai para wav/.
Rodar: ambiente/Scripts/python.exe -X utf8 1b_vozes_humanas.py [pt,en,es] [parte do nome] [parte/total]
Repetir uma fala: apague o wav dela em wav_novo/<idioma>/ e rode de novo com $env:OUTRA='1' (2, 3...), que sorteia outra atuacao."""
import os, sys, json, time, importlib.util as U, numpy as np, soundfile as sf, librosa
R = os.path.dirname(os.path.abspath(__file__)) + '/'
def modulo(n, p):
    sp = U.spec_from_file_location(n, p); m = U.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m); return m
vz = modulo('vz', R + '1_vozes.py')

SOTAQUE = {'pt': 'Native Brazilian Portuguese speaker with a natural São Paulo accent. ', 'en': 'Native American English speaker with a natural accent. ', 'es': 'Native Latin American Spanish speaker with a natural Mexican accent. '}
JEITO = 'Spontaneous everyday speech, like a real person recorded on the street, not a narrator. '
GENTE = {'m1': 'A man in his mid thirties with a warm, slightly raspy voice.', 'm2': 'A man around fifty with a deep, rough, lived-in voice.',
         'f1': 'A woman around twenty five with a clear, lively voice.', 'f2': 'A woman around forty five with a mature, husky voice.',
         'p1': 'A tough male police officer in his forties with a deep commanding voice.', 'p2': 'A male police officer around thirty with a firm, strong, low voice.',
         'a': 'A calm professional woman around thirty five, an emergency call operator.', 'j': 'A male street robber around twenty eight with a low, gritty voice.'}
ELE = lambda v: 'She' if v[0] in 'fa' else 'He'
# (parte do nome, como atuar); vale a primeira que bater
ATUA = [('flagra', 'turns around and catches a thief with a hand in the pocket: a startled gasp of shock in the first words that turns into furious anger, shouting.'), ('grita_liga', 'is being robbed right now and yells to people down the street: desperate, very loud, voice almost cracking.'), ('guarda_reforco', 'is on the phone right after having the service gun stolen: tense, breathless, rushed, scared.'), ('guarda_chama', 'is running down the street shouting to other guards at full voice: alarmed, out of breath.'), ('guarda_vem', 'shouts from a distance while running to help a colleague: firm, commanding, very loud.'), ('barulho', 'heard a loud drill noise coming from inside a shop: puzzled and suspicious, talking to himself or herself, annoyed.'), ('achou', 'opens a door and finds a robber inside: shocked in the first words, then screaming for help in panic.'), ('voz_liga', 'is calling the police, scared and out of breath, speaking fast and nervously into the phone.'), ('atendente', 'answers the phone quickly, calm and attentive.'),
        ('socorro', 'is screaming for help in panic, voice cracking.'), ('ouviu', 'heard a noise inside the house at night, frightened, tense, speaking with a trembling voice.'),
        ('medo', 'is terrified, breathless, almost crying, begging.'), ('policia_preso', 'is arresting a suspect, firm and out of breath after a chase.'), ('policia_xingado', 'was just insulted, angry and threatening, with sarcasm.'),
        ('policia_rua', 'is talking to a passerby, stern, suspicious and unfriendly.'), ('policia', 'is shouting an order, tense and aggressive.'),
        ('jogador_render', 'is giving up, nervous and frustrated.'), ('jogador_negar', 'is defiant and angry.'), ('jogador_passa', 'is mugging someone on the street, loud whisper turning into a threatening growl, tense and in a hurry.'), ('jogador', 'is shouting aggressively during a robbery.'),
        ('voz_sai', 'is a shop clerk shouting at a customer to get out of a staff-only room, alarmed and angry.'), ('balcao', 'is a shop clerk shouting at a customer who is entering a forbidden door, alarmed and angry.'), ('caixa','is a bank teller greeting a customer, friendly and smiling.'), ('carro', 'is yelling furiously at a thief stealing the car.'),
        ('motorista', 'just slammed the brakes and is yelling and cursing out of the car window, furious.'),
        ('masc_', 'suddenly sees a man in a ski mask, startled and terrified, yelling.'), ('susp', 'is suspicious and uneasy, talking to a shady stranger in a low, wary voice.'),
        ('bravo', 'is hostile and impatient, picking a fight.'), ('esb', 'is annoyed after being bumped by a stranger, snapping.')]
PAPO = ['amused and excited, chatting with a friend.', 'complaining, tired and resigned, sighing.', 'venting to a friend, a little frustrated.', 'relaxed and friendly, making plans.', 'annoyed but good-humored, complaining.',
        'cheerful, recommending a place to a friend.', 'speaking lower, a bit worried, sharing gossip.', 'laughing in disbelief at a friend.', 'casual, looking at the sky, thoughtful.', 'happily surprised to meet an old friend.']


def direcao(n, v, idi):
    if 'papo' in n: a = 'is ' + PAPO[int(n.rsplit('_', 1)[1])]
    else: a = next(a for k, a in ATUA if k in n)
    return SOTAQUE[idi] + JEITO + GENTE[v] + ' ' + ELE(v) + ' ' + a


def apara(x):
    x = librosa.effects.trim(x, top_db=42, frame_length=1024, hop_length=256)[0]
    return np.concatenate((np.zeros(600, np.float32), x, np.zeros(2400, np.float32))) * (.92 / (np.abs(x).max() + 1e-6))


if __name__ == '__main__':
    idis = sys.argv[1].split(',') if len(sys.argv) > 1 else ['pt']; filtro = sys.argv[2] if len(sys.argv) > 2 else ''
    a, b = map(int, sys.argv[3].split('/')) if len(sys.argv) > 3 else (0, 1); NT = int(os.environ.get('NUCLEOS', '5'))
    J = R + 'vozes_humanas%s.json' % ('_%d' % a if b > 1 else ''); REL = json.load(open(J, encoding='utf-8')) if os.path.exists(J) else {}
    from faster_whisper import WhisperModel
    E = modulo('qv', R + 'modelo/qwen_vd/run_onnx.py').Qwen3TtsOnnxEngine(R + 'modelo/qwen_vd', num_threads=NT)
    vz.WH = {'turbo': WhisperModel(R + 'modelo/whisper-turbo', device='cpu', compute_type='int8', cpu_threads=NT)}
    t0 = time.time(); fim = float(os.environ.get('ATE', '1e9'))
    for idi in idis:
        os.makedirs(R + 'wav_novo/' + idi, exist_ok=True)
        L = [(nome.replace('{v}', v), v, t[idi].replace('{o}', 'o' if v[0] == 'm' else 'a')) for nome, quem, _, t in vz.F for v in quem]
        for i, (n, v, txt) in enumerate(L):
            p = R + 'wav_novo/%s/%s.wav' % (idi, n)
            if i % b != a or filtro not in n or os.path.exists(p): continue
            if time.time() - t0 > fim: print('parou no tempo'); sys.exit()
            tim = {'m1': 'p1', 'm2': 'p2'}.get(v, v) if 'policia' in n or 'guarda' in n else v; fem = tim[0] in 'fa'; melhor = None
            for k in range(4):
                x, sr, _ = E.synthesize(txt, speaker=None, language=idi, instruct=direcao(n, tim, idi), seed=sum(map(ord, n)) * 31 + (k + 4 * int(os.environ.get('OUTRA', '0'))) * 7919, max_new_tokens=int(50 + len(txt) * 1.7))
                x = np.asarray(x, np.float32)
                if len(x) < sr * .4: continue
                x = apara(x); r = vz.confere(x, txt, idi, 'turbo'); h = vz.tom(x); s = len(x) / sr; ritmo = len(txt) / s
                nota = r[0] - (0 if r[2] == idi else .5) - max(0, .85 - r[3]) - (0 if 6 < ritmo < 27 else .25) - (max(0, 165 - h) / 100 if fem else max(0, h - 270) / 150)
                if melhor is None or nota > melhor[0]: melhor = (nota, x, r, k, h)
                if nota >= .96: break
            if melhor is None: print('FALHOU', idi, n, flush=True); continue
            nota, x, r, k, h = melhor
            if 'atendente' in n: x = vz.telefone(x)
            sf.write(p, x, sr, subtype='PCM_16')
            REL['%s/%s' % (idi, n)] = {'texto': txt, 'whisper': r[1], 'acerto': round(r[0], 3), 'idioma': r[2], 'certeza': r[3], 'nota': round(nota, 3), 'tom': round(h), 'tentativa': k + 1, 'segundos': round(len(x) / sr, 2)}
            json.dump(REL, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('%5.0fs %s %s nota %.2f tom %.0f x%d | %s' % (time.time() - t0, idi, n, nota, h, k + 1, r[1]), flush=True)
    print('vozes ok')
