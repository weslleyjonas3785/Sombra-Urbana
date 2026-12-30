# -*- coding: utf-8 -*-
"""SONS 1 (Python do ambiente, fora da Unreal): falas ATUADAS em portugues do Brasil (principal), ingles e espanhol.
Modelo: Chatterbox Multilingual (Resemble AI, licenca MIT), com emocao regulavel. O timbre de referencia de cada
personagem e sintetico: vem das vozes brasileiras do Kokoro (Apache 2.0), e nao de uma pessoa real.
CONFERENCIA: cada fala e ouvida pelo Whisper; se as palavras ou o idioma nao baterem, e gravada de novo (ate 8 vezes).
O resultado fica em vozes_conferidas.json: texto pedido, o que o Whisper ouviu, acerto e idioma.
Rodar: Ferramentas/sons/ambiente/Scripts/python.exe Ferramentas/sons/1_vozes.py [pt,en,es] [parte do nome]
Para mudar uma fala: edite aqui, apague o wav dela em wav/<idioma>/ e rode de novo; depois rode 3_importar.py."""
import os, sys, re, json, time, difflib, unicodedata, numpy as np, soundfile as sf, librosa
AQUI = os.path.dirname(os.path.abspath(__file__)); MD = AQUI + '/modelo/'; SR = 24000
# timbre: (voz de referencia por idioma, semitons). m/f = pessoas, p = policia, j = jogador
TIMBRE = {
    'm1': ({'pt': 'pm_alex', 'en': 'am_michael', 'es': 'em_alex'}, 0.0), 'm2': ({'pt': 'pm_santa', 'en': 'am_fenrir', 'es': 'em_santa'}, 1.2),
    'f1': ({'pt': 'pf_dora', 'en': 'af_heart', 'es': 'ef_dora'}, {'pt': 3.0, 'es': 3.0}), 'f2': ({'pt': 'pf_dora', 'en': 'af_bella', 'es': 'ef_dora'}, {'pt': 1.8, 'es': 1.8}),
    'p1': ({'pt': 'pm_alex', 'en': 'am_onyx', 'es': 'em_alex'}, -2.2), 'p2': ({'pt': 'pm_santa', 'en': 'am_eric', 'es': 'em_santa'}, -0.8),
    'a': ({'pt': 'pf_dora', 'en': 'af_sarah', 'es': 'ef_dora'}, 1.4),      # atendente do 190, pelo telefone
    'j': ({'pt': 'pm_alex', 'en': 'am_puck', 'es': 'em_alex'}, 1.0)}
REF = {'pt': 'Gente, que dia difícil! Hoje de manhã eu tive que correr pra pegar o ônibus, e de noite ainda choveu muito. Você acredita nisso?',
       'en': 'Man, what a day! This morning I had to run to catch the bus, and tonight it rained like crazy. Can you believe that?',
       'es': '¡Qué día tan difícil! Esta mañana tuve que correr para tomar el autobús, y por la noche llovió muchísimo. ¿Puedes creerlo?'}
# (nome, timbres, emocao 0.4 calmo .. 1.3 gritando, {idioma: texto}); {o} vira a/o conforme quem fala
F = []
def fala(nome, quem, emo, pt, en, es): F.append((nome, quem.split(), emo, {'pt': pt, 'en': en, 'es': es}))
CIV = 'm1 m2 f1 f2'
fala('voz_ligar_{v}_1', CIV, .85, 'Alô? Por favor, mandem uma viatura para a minha localização! Acabei de ver um cara roubando aqui!', 'Hello? Please, send a patrol car to my location! I just saw a guy robbing someone here!', '¿Hola? ¡Por favor, manden una patrulla a mi ubicación! ¡Acabo de ver a un tipo robando aquí!')
fala('voz_ligar_{v}_2', CIV, .95, 'Alô, polícia? Tem um homem mascarado roubando uma pessoa aqui na rua! Venham rápido, por favor!', 'Hello, police? There is a masked man robbing someone here on the street! Come quickly, please!', '¿Hola, policía? ¡Hay un hombre enmascarado robando a una persona en la calle! ¡Vengan rápido, por favor!')
# o que a testemunha diz ao 190 conforme a arma que viu: 0 mascara, 1 pistola, 2 escopeta, 3 fuzil (pessoa.bp: Conta190)
fala('voz_liga_{v}_0', CIV, .9, 'Alô, polícia? Avistei um bandido aqui na minha localização! Venham logo!', 'Hello, police? I just spotted a robber here at my location! Come quickly!', '¿Hola, policía? ¡Acabo de ver a un ladrón aquí en mi ubicación! ¡Vengan rápido!')
fala('voz_liga_{v}_1', CIV, .95, 'Alô, polícia? Avistei um bandido aqui na minha localização, e ele tá armado com uma pistola! Venham logo!', "Hello, police? I just spotted a robber here at my location, and he's armed with a pistol! Come quickly!", '¿Hola, policía? ¡Acabo de ver a un ladrón aquí en mi ubicación, y está armado con una pistola! ¡Vengan rápido!')
fala('voz_liga_{v}_2', CIV, 1.0, 'Alô, polícia? Avistei um bandido aqui na minha localização, e ele tá armado com calibre grosso! Venham logo!', "Hello, police? I just spotted a robber here at my location, and he's carrying a heavy weapon! Come quickly!", '¿Hola, policía? ¡Acabo de ver a un ladrón aquí en mi ubicación, y tiene un arma de grueso calibre! ¡Vengan rápido!')
fala('voz_liga_{v}_3', CIV, 1.05, 'Alô, polícia? Avistei um bandido aqui na minha localização, armado com fuzil! Venham logo!', "Hello, police? I just spotted a robber here at my location, armed with a rifle! Come quickly!", '¿Hola, policía? ¡Acabo de ver a un ladrón aquí en mi ubicación, armado con un fusil! ¡Vengan rápido!')
fala('voz_atendente', 'a', .5, 'Um nove zero, qual sua emergência?', "Nine one one, what's your emergency?", 'Nueve uno uno, ¿cuál es su emergencia?')
fala('voz_socorro_{v}_1', CIV, 1.2, 'Socorro! Socorro! Fui assaltad{o}!', 'Help! Help! I was robbed!', '¡Socorro! ¡Socorro! ¡Me robaron!')
fala('voz_socorro_{v}_2', CIV, 1.2, 'Ai meu Deus! Alguém me ajuda! Socorro!', 'Oh my God! Somebody help me! Help!', '¡Ay, Dios mío! ¡Que alguien me ayude! ¡Socorro!')
fala('voz_ouviu_{v}', CIV, .9, 'Quem tá aí? Tem alguém aí?', "Who's there? Is somebody there?", '¿Quién anda ahí? ¿Hay alguien ahí?')
fala('voz_medo_{v}_1', CIV, 1.05, 'Calma, calma! Não atira, por favor!', "Easy, easy! Don't shoot, please!", '¡Calma, calma! ¡No dispares, por favor!')
fala('voz_medo_{v}_2', CIV, 1.05, 'Tá bom, tá bom! Pode levar tudo! Só não atira!', "Okay, okay! Take everything! Just don't shoot!", '¡Está bien, está bien! ¡Llévate todo! ¡Pero no dispares!')
POL = 'm1 m2'      # no jogo os policiais usam os nomes ..._m1 e ..._m2; o timbre deles e p1/p2
fala('voz_policia_{v}_1', POL, 1.1, 'Polícia! Parado! Mãos na cabeça!', 'Police! Freeze! Hands on your head!', '¡Policía! ¡Quieto! ¡Manos en la cabeza!')
fala('voz_policia_{v}_2', POL, 1.15, 'Larga a arma! Larga a arma agora!', 'Drop the gun! Drop the gun now!', '¡Suelta el arma! ¡Suelta el arma ahora!')
fala('voz_policia_xingado_{v}', POL, 1.0, 'Ah, é? Então vai ser do jeito difícil!', "Oh yeah? Then we'll do this the hard way!", '¿Ah, sí? ¡Entonces será por las malas!')
fala('voz_policia_preso_{v}', POL, .9, 'Você está preso! Não se mexe!', "You're under arrest! Don't move!", '¡Estás arrestado! ¡No te muevas!')
fala('voz_policia_joelho_{v}', POL, 1.0, 'De joelhos! Devagar! Coloca a arma no chão!', 'On your knees! Slowly! Put the gun on the ground!', '¡De rodillas! ¡Despacio! ¡Pon el arma en el suelo!')
fala('voz_policia_fogo_{v}', POL, 1.2, 'Suspeito armado! Abrir fogo!', 'Suspect is armed! Open fire!', '¡Sospechoso armado! ¡Abran fuego!')
fala('voz_jogador_render', 'j', .9, 'Tá bom, tá bom! Eu me rendo!', 'Okay, okay! I give up!', '¡Está bien, está bien! ¡Me rindo!')
fala('voz_jogador_negar', 'j', 1.0, 'Eu não! Não vou me render!', "No way! I'm not giving up!", '¡Yo no! ¡No me voy a rendir!')
fala('voz_caixa_{v}', 'm1 f1', .6, 'Oi, tudo bom? Em que posso lhe ajudar?', 'Hi there! How can I help you today?', 'Hola, ¿qué tal? ¿En qué puedo ayudarle?')      # atendente do banco e da loterica
fala('voz_balcao_{v}', CIV, .9, 'Ei! Aí não pode entrar! Vou chamar a polícia!', "Hey! You can't go in there! I'm calling the police!", '¡Eh! ¡Ahí no se puede entrar! ¡Voy a llamar a la policía!')      # balconista
# porta proibida: o atendente manda sair (jogador.bp, Barra2); o seguranca manda voltar
fala('voz_sai_{v}', 'm1 f1', .85, 'Ei! Sai daí agora, senão eu vou chamar a polícia!', "Hey! Get out of there now, or I'm calling the police!", '¡Eh! ¡Sal de ahí ahora, o llamo a la policía!')
fala('voz_policia_volta_{v}', POL, 1.0, 'Ei, você! Área restrita! Volta agora!', 'Hey, you! Restricted area! Go back now!', '¡Eh, tú! ¡Zona restringida! ¡Regresa ahora!')
fala('voz_jogador_xingar', 'j', 1.1, 'Vai se foder!', 'Go fuck yourself!', '¡Vete a la mierda!')
fala('voz_jogador_chao', 'j', 1.2, 'Todo mundo no chão! Agora! Ninguém se mexe!', 'Everybody on the ground! Now! Nobody move!', '¡Todos al suelo! ¡Ahora! ¡Que nadie se mueva!')
fala('voz_jogador_passa', 'j', 1.1, 'Isso é um assalto! Passa tudo!', 'This is a robbery! Hand it all over!', '¡Esto es un asalto! ¡Dame todo!')      # assaltar um civil (jogador.bp, Assalta)
fala('voz_jogador_assalto', 'j', 1.1, 'Mãos pra cima! Passa tudo!', 'Hands up! Give me everything!', '¡Manos arriba! ¡Dame todo!')
for i, (e, *t) in enumerate((
        (.7, 'Você viu o jogo ontem? Que virada, hein!', 'Did you see the game last night? What a comeback!', '¿Viste el partido ayer? ¡Qué remontada!'),
        (.6, 'Nossa, tá tudo tão caro ultimamente.', 'Man, everything is so expensive lately.', 'Uf, todo está carísimo últimamente.'),
        (.65, 'Eu falei pra ela, mas ela não me escuta.', "I told her, but she doesn't listen to me.", 'Yo se lo dije, pero ella no me escucha.'),
        (.5, 'Amanhã eu passo lá na sua casa, pode ser?', "I'll stop by your place tomorrow, okay?", 'Mañana paso por tu casa, ¿te parece?'),
        (.7, 'Rapaz, o trânsito hoje tá impossível.', 'Wow, the traffic today is impossible.', 'Oye, el tráfico hoy está imposible.'),
        (.6, 'Já almoçou? Tem um lugar ótimo aqui na esquina.', "Have you had lunch? There's a great place on the corner.", '¿Ya almorzaste? Hay un lugar buenísimo aquí en la esquina.'),
        (.65, 'Dizem que essa área anda perigosa de noite.', 'They say this area is dangerous at night.', 'Dicen que esta zona es peligrosa de noche.'),
        (.9, 'Para com isso! Não acredito!', "Stop it! I can't believe it!", '¡Ya basta! ¡No lo puedo creer!'),
        (.5, 'Acho que vai chover mais tarde.', "I think it's going to rain later.", 'Creo que va a llover más tarde.'),
        (.75, 'Oi, tudo bem? Quanto tempo!', 'Hey, how are you? Long time no see!', '¡Hola! ¿Cómo estás? ¡Cuánto tiempo!'))): fala('voz_papo_{v}_%d' % i, CIV, e, *t)
fala('voz_carro_{v}', 'm1 f1', 1.2, 'Ei! Esse carro é meu! Pega ladrão!', "Hey! That's my car! Stop, thief!", '¡Oye! ¡Ese es mi coche! ¡Al ladrón!')

# ---- frases pedidas pelo usuario: esbarrao (esb), jogador sujo com a policia ou devendo (susp), mascara (masc), bairro pesado (bravo)
FRASES = dict(
    esb=((.85, 'Ei! Olha por onde anda!', 'Hey! Watch where you are going!', '¡Oye! ¡Mira por dónde caminas!'),
         (.7, 'Opa, foi mal... ou melhor, vê se presta atenção.', 'Oops, my bad... actually, pay attention.', 'Uy, perdón... o mejor dicho, presta atención.'),
         (.8, 'Qual é, a calçada é larga!', 'Come on, the sidewalk is wide!', '¡Vamos, la acera es ancha!'),
         (.75, 'Eita, desculpa aí... quer dizer, cuidado!', 'Whoa, sorry about that... I mean, be careful!', '¡Uy, disculpa... quiero decir, cuidado!'),
         (.85, 'Pô, tá cego, parceiro?', 'Man, are you blind, buddy?', 'Oye, ¿estás ciego, amigo?'),
         (.75, 'Que pressa toda é essa? Vai perder a hora?', "What's the rush? Are you running late?", '¿Por qué tanta prisa? ¿Llegas tarde?')),
    susp=((.6, 'Ei... eu te conheço de algum lugar? Melhor sair de perto.', "Hey... do I know you from somewhere? I'd better stay away.", 'Oye... ¿te conozco de algún lado? Mejor me alejo.'),
          (.65, 'Cuidado aí, cidadão... tô te achando meio suspeito.', 'Careful there, citizen... you look a little suspicious.', 'Cuidado, ciudadano... me pareces un poco sospechoso.'),
          (.9, 'Afasta! Não quero problema com gente do seu tipo.', "Back off! I don't want trouble with your kind.", '¡Aléjate! No quiero problemas con gente como tú.'),
          (.9, 'Tá olhando o quê? Passa reto!', 'What are you looking at? Keep walking!', '¿Qué estás mirando? ¡Sigue de largo!'),
          (.65, 'Olha só quem tá andando solto por aí... vou ficar de olho.', "Look who's walking around free... I'll keep an eye on you.", 'Mira quién anda suelto por ahí... te voy a vigilar.')),
    masc=((1.1, 'Ei, por que essa máscara?! Fica longe de mim!', 'Hey, why the mask?! Stay away from me!', '¡Oye, ¿por qué esa máscara?! ¡Aléjate de mí!'),
          (1.2, 'Que porra é essa?! Socorro!', 'What the fuck is this?! Help!', '¡¿Qué carajo es esto?! ¡Socorro!'),
          (1.1, 'Não chega perto! Eu vou chamar a polícia!', "Don't come near me! I'm going to call the police!", '¡No te acerques! ¡Voy a llamar a la policía!'),
          (1.2, 'Um ladrão! Alguém chama a viatura!', 'A thief! Somebody call the police!', '¡Un ladrón! ¡Que alguien llame a la patrulla!')),
    bravo=((.85, 'Tá querendo arrumar confusão hoje?', 'Are you looking for trouble today?', '¿Estás buscando problemas hoy?'),
           (1.0, 'Se encostar em mim de novo vai sobrar!', "Touch me again and you'll regret it!", '¡Si me tocas otra vez, te vas a arrepentir!'),
           (.95, 'Respeita o espaço, ô!', 'Respect my space, man!', '¡Respeta el espacio, eh!'),
           (.95, 'Acha que a rua é tua?', 'You think you own the street?', '¿Crees que la calle es tuya?')))
for k, L in FRASES.items():
    for i, (e, *t) in enumerate(L): fala('voz_%s_{v}_%d' % (k, i), CIV, e, *t)
fala('voz_esb_{v}_6', 'm1 m2', 1.0, 'Ô irmão, olha por onde anda, tá cego?', 'Hey bro, watch where you walk, are you blind?', 'Oye hermano, mira por dónde caminas, ¿estás ciego?')      # so homens
fala('voz_flagra_{v}', CIV, 1.1, 'Que porra é essa? O que pensa que está fazendo?', "What the fuck is this? What do you think you're doing?", '¿Qué mierda es esto? ¿Qué crees que estás haciendo?')
fala('voz_grita_liga_{v}', CIV, 1.1, 'Alguém liga pra polícia! Tão me roubando!', "Somebody call the police! I'm being robbed!", '¡Que alguien llame a la policía! ¡Me están robando!')
fala('voz_guarda_reforco_{v}', CIV, 1.1, 'Central, preciso de reforço! Levaram a minha arma!', 'Dispatch, I need backup! They took my gun!', '¡Central, necesito refuerzos! ¡Se llevaron mi arma!')
fala('voz_guarda_chama_{v}', CIV, 1.1, 'Guardas! Socorro! Pegaram a minha arma!', 'Guards! Help! They took my gun!', '¡Guardias! ¡Ayuda! ¡Me quitaron el arma!')
fala('voz_guarda_vem_{v}', CIV, 1.1, 'Parado aí! Tô chegando!', "Stop right there! I'm coming!", '¡Quieto ahí! ¡Ya voy!')
fala('voz_barulho_{v}', CIV, 1.0, 'Mas que barulho é esse?', 'What the hell is that noise?', '¿Pero qué ruido es ese?')
fala('voz_achou_{v}', CIV, 1.1, 'Que porra é essa? Socorro, polícia!', 'What the fuck is this? Help, police!', '¿Qué mierda es esto? ¡Auxilio, policía!')
for i, (e, *t) in enumerate((FRASES['esb'][0], FRASES['susp'][1], FRASES['susp'][3], FRASES['susp'][4])): fala('voz_policia_rua_{v}_%d' % i, POL, e, *t)

# motorista que atropela ou quase atropela alguem
for i, (e, *t) in enumerate((
        (1.15, 'Tá maluco?! Sai da frente, porra!', 'Are you crazy?! Get out of the way, damn it!', '¡¿Estás loco?! ¡Quítate del medio, carajo!'),
        (1.1, 'Olha a rua, seu idiota! Quer morrer?!', 'Watch the road, you idiot! Do you want to die?!', '¡Mira la calle, idiota! ¡¿Quieres morir?!'),
        (1.15, 'Caralho! De onde você saiu?! Tá cego?!', 'Holy shit! Where did you come from?! Are you blind?!', '¡Mierda! ¡¿De dónde saliste?! ¡¿Estás ciego?!'),
        (1.2, 'Filho da puta! Olha por onde anda!', 'Son of a bitch! Watch where you are going!', '¡Hijo de puta! ¡Mira por dónde caminas!'))): fala('voz_motorista_{v}_%d' % i, CIV, e, *t)

INI, FIM = 6561, 6562


def carrega():
    os.environ['ONNX_PROVIDER'] = 'CPUExecutionProvider'      # o Kokoro falha na placa de video
    global KOK, O, TOK, WH
    import onnxruntime as ort
    from tokenizers import Tokenizer
    from kokoro_onnx import Kokoro
    from faster_whisper import WhisperModel
    KOK = Kokoro(MD + 'kokoro-v1.0.onnx', MD + 'voices-v1.0.bin')
    so = ort.SessionOptions(); so.enable_mem_pattern = False; so.intra_op_num_threads = int(os.environ.get('NUCLEOS', '6'))
    ses = lambda n, gpu=False: ort.InferenceSession(MD + 'chatterbox/onnx/%s.onnx' % n, so, providers=(['DmlExecutionProvider'] if gpu else []) + ['CPUExecutionProvider'])
    O = {n: ses(n, n == 'conditional_decoder') for n in ('speech_encoder', 'embed_tokens', 'conditional_decoder')}      # a parte pesada vai na placa de video
    O['lm'] = ses('language_model' + (os.environ.get('LM') or '_q4'), bool(os.environ.get('GPU')))
    TOK = Tokenizer.from_file(MD + 'chatterbox/tokenizer.json')
    WH = {n: WhisperModel(MD + 'whisper-' + n, device='cpu', compute_type='int8', cpu_threads=so.intra_op_num_threads) for n in ('small', 'turbo')}


def referencia(tim, idi):
    p = '%s/cache/ref_%s_%s.wav' % (AQUI, tim, idi)
    if not os.path.exists(p):
        voz, semi = TIMBRE[tim]; semi = semi.get(idi, 0) if isinstance(semi, dict) else semi      # mulher: a referencia ja vai aguda e a fala sai natural, sem mexer no som depois
        x, sr = KOK.create(REF[idi], voice=voz[idi], speed=1.12, lang={'pt': 'pt-br', 'en': 'en-us', 'es': 'es-419'}[idi])
        if semi: x = librosa.effects.pitch_shift(np.asarray(x, np.float32), sr=sr, n_steps=semi)
        sf.write(p, x, sr)
    return librosa.load(p, sr=SR)[0][None, :SR * 10].astype(np.float32)


COND = {}
def gera(txt, idi, tim, emo, semente, temp=.8):
    if (tim, idi) not in COND: COND[tim, idi] = O['speech_encoder'].run(None, {'audio_values': referencia(tim, idi)})
    cond, ptok, xvec, pfeat = COND[tim, idi]
    rng = np.random.default_rng(semente)
    ids = np.array([TOK.encode('[%s]%s' % (idi, txt.lower() if os.environ.get('MIN') else txt)).ids], np.int64)
    pos = np.where(ids >= INI, 0, np.arange(ids.shape[1])[None] - 1).astype(np.int64)
    ex = np.array([emo], np.float32)
    e = np.concatenate((cond, O['embed_tokens'].run(None, {'input_ids': ids, 'position_ids': pos, 'exaggeration': ex})[0]), 1)
    ent = {i.name: i.type for i in O['lm'].get_inputs()}
    tp = np.float16 if any('float16' in t for n, t in ent.items() if n.startswith('past')) else np.float32
    te = np.float16 if 'float16' in ent['inputs_embeds'] else np.float32
    past = {n: np.zeros((1, 16, 0, 64), tp) for n in ent if n.startswith('past')}
    mask = np.ones(e.shape[:2], np.int64); toks = [INI]
    for i in range(int(60 + len(txt) * 3.2)):
        lg, *novo = O['lm'].run(None, dict(inputs_embeds=e.astype(te), attention_mask=mask, **past))
        g = lg[0, -1].astype(np.float64); u = np.unique(toks); g[u] = np.where(g[u] < 0, g[u] * 1.2, g[u] / 1.2)
        g /= temp; p = np.exp(g - g.max()); p /= p.sum(); p[p < .05 * p.max()] = 0; p /= p.sum()
        t = int(rng.choice(len(p), p=p)); toks.append(t)
        if t == FIM: break
        e = O['embed_tokens'].run(None, {'input_ids': np.array([[t]], np.int64), 'position_ids': np.array([[i + 1]], np.int64), 'exaggeration': ex})[0]
        mask = np.concatenate((mask, np.ones((1, 1), np.int64)), 1); past = dict(zip(past, novo))
    else: return None                                  # nao terminou a frase: descarta
    st = np.concatenate((ptok, np.array([[t for t in toks[1:-1] if t < INI]], np.int64)), 1)
    return np.squeeze(O['conditional_decoder'].run(None, {'speech_tokens': st, 'speaker_embeddings': xvec, 'speaker_features': pfeat})[0]).astype(np.float32)


def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    s = re.sub(r"[^a-z0-9 ]", ' ', s.replace("'", ''))
    for a, b in (('esta', 'ta'), ('para', 'pra'), ('fuder', 'foder')): s = re.sub(r'\b%s\b' % a, b, s)
    return ' '.join(s.split())


def confere(x, txt, idi, qual='small'):
    """Whisper ouve sem saber o texto. Devolve (acerto 0..1, ouvido, idioma detectado, certeza)."""
    y = np.pad(librosa.resample(x, orig_sr=SR, target_sr=16000), 8000)
    lng, prob = WH[qual].detect_language(y.astype(np.float32))[:2]
    segs, _ = WH[qual].transcribe(y, beam_size=5, language=idi, condition_on_previous_text=False)
    ouv = ' '.join(s.text.strip() for s in segs)
    return difflib.SequenceMatcher(None, norm(txt), norm(ouv)).ratio(), ouv, lng, round(float(prob), 2)


def telefone(x):
    """voz do outro lado da linha: so os medios, um pouco apertada e mais baixa"""
    from scipy.signal import butter, sosfilt
    y = sosfilt(butter(4, (380, 3200), 'band', fs=SR, output='sos'), x); y = np.tanh(y / (np.abs(y).max() + 1e-6) * 2.2); return (y * .42).astype(np.float32)


def tom(x):
    q = librosa.yin(librosa.resample(x, orig_sr=SR, target_sr=16000), fmin=70, fmax=420, sr=16000, frame_length=1024, hop_length=512); q = q[(q > 72) & (q < 410)]; return float(np.median(q)) if len(q) else 0


def limpa(x, emo):
    x = librosa.effects.trim(x, top_db=38, frame_length=1024, hop_length=256)[0]
    x = np.concatenate((np.zeros(600, np.float32), x, np.zeros(1800, np.float32)))
    x = x / (np.abs(x).max() + 1e-6)
    if emo >= .9: x = np.tanh(x * 1.2) / np.tanh(1.2)       # grito: mais presenca
    return x * .92


if __name__ == '__main__':
    so_idi = sys.argv[1].split(',') if len(sys.argv) > 1 else ['pt', 'en', 'es']; so_nome = sys.argv[2] if len(sys.argv) > 2 else ''
    J = AQUI + '/vozes_conferidas.json'; REL = json.load(open(J, encoding='utf-8')) if os.path.exists(J) else {}
    carrega(); t0 = time.time()
    for idi in so_idi:
        os.makedirs('%s/wav/%s' % (AQUI, idi), exist_ok=True)
        for nome, quem, emo, txts in F:
            for v in quem:
                n = nome.replace('{v}', v); p = '%s/wav/%s/%s.wav' % (AQUI, idi, n)
                if so_nome not in n or os.path.exists(p): continue
                txt = txts[idi].replace('{o}', 'o' if v[0] == 'm' else 'a')
                tim = {'m1': 'p1', 'm2': 'p2'}[v] if 'policia' in n else v
                melhor = None
                for k in range(8):
                    # se insistir em errar, baixa um pouco a emocao para a palavra sair clara
                    x = gera(txt, idi, tim, max(.4, emo - .08 * k), sum(map(ord, n)) * 31 + k * 7919, .8 if k < 4 else .65)
                    if x is None or len(x) < SR * .5: continue
                    x = limpa(x, emo); r = confere(x, txt, idi)
                    if r[0] < .97 or r[2] != idi: r = max(r, confere(x, txt, idi, 'turbo'))      # tira a duvida com o Whisper maior
                    seg = len(x) / SR; ritmo = len(txt) / seg
                    nota = r[0] - (max(0, .97 - r[3]) if r[2] == idi else .5) - (0 if 7 < ritmo < 26 else .25) - (max(0, 180 - tom(x)) / 150 if v[0] == 'f' else 0)      # mulher com voz grave tambem repete; certeza baixa do idioma = sotaque estrangeiro
                    if melhor is None or nota > melhor[0]: melhor = (nota, x, r, k)
                    if nota >= float(os.environ.get('EXIGE', .97)): break
                if melhor is None: print('FALHOU', idi, n, flush=True); continue
                nota, x, r, k = melhor
                if 'atendente' in n: x = telefone(x)
                sf.write(p, x, SR, subtype='PCM_16')
                REL['%s/%s' % (idi, n)] = {'texto': txt, 'whisper': r[1], 'acerto': round(r[0], 3), 'idioma': r[2], 'certeza': r[3], 'tentativa': k + 1, 'segundos': round(len(x) / SR, 2)}
                json.dump(REL, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                print('%5.0fs %s %s %.2f %s%s x%d | %s' % (time.time() - t0, idi, n, r[0], r[2], r[3], k + 1, r[1]), flush=True)
    print('vozes ok')
