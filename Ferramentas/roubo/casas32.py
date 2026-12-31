# -*- coding: utf-8 -*-
"""CASAS POR DENTRO (V32). Dados das 24 casas que dao para roubar: 3 plantas, 6 temas, esconderijo, pagina de historia e itens raros.
3w2_interiores.py monta no nivel; patch em jogador.bp/hud.bp usa HIST, RAROS e TROFEUS. Sem a Unreal: python casas32.py confere moveis, passagens e alcance.
Metros, na casa de 14 x 10 (frente em -y). Parede: (x, y, lado para onde a peca olha S N E W)."""
import json, math, os
A = os.path.dirname(os.path.abspath(__file__)); Z = .16
RAROS = ['Relógio de bolso', 'Retrato da condessa', 'Cartucho dourado', 'Disco de ouro', 'Caderno da vovó', 'Bússola do capitão', 'Diamante azul', 'Moeda do Império', 'Máscara de bronze', 'Câmera de 1920']
HIST = [('O baile de 1962', [
  ('Hoje o prefeito dançou com a minha avó no salão do hotel.', 'No fim da noite ele deu a ela um relógio de bolso.', 'Ela nunca contou isso para o meu avô.'),
  ('Achei uma carta do prefeito dentro do álbum da família.', 'Ele pede o relógio de volta: a hora gravada é uma prova.', 'Prova de quê? A vovó só chora quando pergunto.'),
  ('O relógio parou às 23h40, a hora em que o hotel pegou fogo.', 'O prefeito disse que estava em casa. Ele mentiu.', 'Mandei o relógio para a casa de um primo.'),
  ('Guardei o relógio atrás do esconderijo desta casa.', 'Se você juntou as quatro páginas, já sabe a senha:', 'a hora em que tudo parou.')]),
 ('A condessa roubada', [
  ('O museu diz que o retrato da condessa queimou em 1985.', 'Eu restaurei aquela moldura. Não havia cinza de tinta.', 'Alguém trocou a tela antes do incêndio.'),
  ('Segui o caminhão do museu até uma casa de rico.', 'O dono paga por quadros que ninguém pode ver.', 'Ele chama a coleção de jardim secreto.'),
  ('Entrei na festa dele como garçom.', 'A condessa estava na parede do escritório, sorrindo.', 'Saí de lá com ela debaixo do avental.'),
  ('Não posso devolver sem ser preso, nem vender sem ser morto.', 'Ela ficou aqui, bem escondida.', 'A senha é o ano em que ela queimou.')]),
 ('O jogo proibido', [
  ('Em 1994 a fábrica fez só um cartucho dourado.', 'O jogo mostrava o mapa desta cidade, rua por rua.', 'A polícia mandou recolher tudo.'),
  ('Joguei a cópia ruim. Tem uma fase que não termina.', 'O herói entra em casas e procura quatro bilhetes.', 'Achei engraçado. Depois achei um bilhete na gaveta.'),
  ('O programador sumiu na semana do lançamento.', 'O último código dele diz: o tesouro é de verdade.', 'Estou olhando para a minha parede de outro jeito.'),
  ('O cartucho original está comigo, nesta casa.', 'Quem chegou até aqui jogou direito.', 'A senha é o ano da fábrica.')]),
 ('A última música', [
  ('Tocamos no bar do porto para nove pessoas.', 'Uma delas era dona de gravadora.', 'Ela pediu a última música de novo, três vezes.'),
  ('O disco vendeu um milhão. O nome na capa não é o nosso.', 'O empresário assinou tudo sozinho.', 'A banda acabou no estacionamento.'),
  ('Invadi o escritório dele pela janela.', 'Tirei da parede o disco de ouro que era nosso.', 'Deixei um violão quebrado no lugar.'),
  ('Os quatro da banda têm um pedaço desta história.', 'O disco está aqui até o dia do nosso último show.', 'A senha é o número de pessoas daquela noite.')]),
 ('A receita secreta', [
  ('A vovó dizia que o bolo dela derrubava presidentes.', 'Eu achava que era modo de falar.', 'Hoje um homem de terno veio comprar a receita.'),
  ('Ofereceram cem mil pela receita. Depois duzentos.', 'O caderno tem uma página colada em outra.', 'No meio delas há nomes, não ingredientes.'),
  ('A confeitaria era o ponto de encontro dos espiões.', 'Cada cobertura era um recado diferente.', 'Morango queria dizer: fuja hoje.'),
  ('Escondi o caderno. O bolo eu continuo fazendo.', 'Se veio pela receita, leve também o segredo.', 'A senha é a cobertura de quem precisa fugir.')]),
 ('A rota do porto', [
  ('O capitão entra sem farol na terça de lua nova.', 'As caixas de peixe pesam demais para ser peixe.', 'Pagam bem para eu não perguntar.'),
  ('Abri uma caixa. Dentro havia só uma bússola velha.', 'Ela não aponta para o norte.', 'O capitão quase me jogou no mar.'),
  ('A bússola aponta sempre para o farol antigo.', 'O avô dele afundou um navio cheio de prata ali.', 'Três homens já morreram procurando.'),
  ('Peguei a bússola e larguei o porto.', 'Se está lendo isto, eu já fui embora da cidade.', 'A senha é a noite em que o capitão chega.')])]
#            nome, conta (0 carros 1 roupas 2 imoveis 3 paginas 4 historias 5 raros), meta
TROFEUS = [('Pé na tábua', 0, 5), ('Dirigiu de tudo', 0, 13), ('Guarda-roupa novo', 1, 6), ('Estilo completo', 1, 16), ('Dono do bairro', 2, 5), ('Bisbilhoteiro', 3, 6), ('Primeira história', 4, 1), ('Histórias da cidade', 4, 6), ('Achado raro', 5, 1), ('Relíquias perdidas', 5, 10)]
CARROS = ['sedan2010', 'mazda3', 'sedan83', 'sedan80s', 'japones86', 'jipe_g', 'picape_jp', 'picape78', 'ranger', 'van', 'luxo_azul', 'luxo_laranja', 'luxo_jdm']
CARROS_N = ['Sedã moderno', 'Hatch esportivo', 'Sedã de 1983', 'Sedã dos anos 80', 'Cupê japonês', 'Jipe de luxo', 'Picape japonesa', 'Picape antiga', 'Picape cabine dupla', 'Van', 'Superesportivo azul', 'Superesportivo laranja', 'Esportivo japonês']

# ------------------------------------------------------------ plantas: paredes de dentro (eixo, posicao, de, ate, [portas (inicio, largura)])
PAREDES = [[('x', 2.4, -5, 5, [(-2.5, 1.0)]), ('y', 1.2, -7, 2.4, [(-.6, 1.0)])],
           [('x', 2.4, -5, 5, [(2.5, 1.0)]), ('y', .4, -7, 2.4, [(-4.2, 1.0), (.4, 1.0)]), ('x', -1.9, .4, 5, [])],
           [('x', 2.4, -5, 5, [(-3.2, 1.0)]), ('x', -1.9, -5, 5, [(-2.2, 1.0)]), ('y', 1.1, -7, -1.9, [(-3.9, 1.0)]), ('y', .6, -1.9, 2.4, [(.8, 1.0)])]]
LUZES = [((-2.3, -1.9), (-2.3, 3.0), (4.7, 0)), ((-2.3, -2.1), (-4.3, 2.7), (.2, 2.7), (4.7, 0)), ((-4.4, -1.8), (-4.4, 3.2), (.2, -2.2), (.2, 2.7), (4.7, 0))]
# onde os moradores ficam em pe, em cada planta
PESSOAS = [((-2.7, -.3), (.2, 3.2), (-3.6, 2.4)), ((-3.2, -1.2), (1.2, 1.3), (-3.3, 3.9)), ((-3.0, -3.0), (.9, -1.5), (-3.4, 2.2))]
# lugares: na parede (x, y, lado) ou no meio do comodo (x, y, lado, 'm')
LUG = [dict(TV=(-4.4, 1.11, 'S'), SOFA=(-4.4, -1.6, 'N', 'm'), MESA=(-.3, -1.3, 'S', 'm'), COZ=(1.25, -4.76, 'N'), T1=(2.31, .15, 'W'), T2=(-6.76, 0, 'E'), CAMA=(-6.76, 3.0, 'E'), COM=(1.1, 4.76, 'S'), ARM1=(-2.2, 4.76, 'S'), ARM2=(-2.0, 1.29, 'N'), COFRE=(2.31, 2.2, 'W'), SG=(-1.4, 1.11, 'S'), CH=(-2.6, 3.0), P1=(-2.15, -4.76, 'N'), P2=(1.45, 1.29, 'N'), G1=(6.76, 3.6, 'W'), G2=(4.3, 4.76, 'S')),
       dict(TV=(-5.6, .31, 'S'), SOFA=(-5.5, -2.3, 'N', 'm'), MESA=(.2, -2.6, 'S', 'm'), COZ=(1.35, 4.76, 'S'), T1=(-.9, .31, 'S'), T2=(2.31, -1.0, 'W'), CAMA=(-6.76, 3.5, 'E'), COM=(-5.7, .49, 'N'), ARM1=(-1.99, 2.9, 'W'), ARM2=(-1.99, 1.7, 'W'), COFRE=(-1.81, 1.7, 'E'), SG=(2.31, 1.5, 'W'), CH=(.1, 2.6), P1=(-2.15, -4.76, 'N'), P2=(2.31, -3.6, 'W'), G1=(6.76, 3.6, 'W'), G2=(4.3, 4.76, 'S')),
       dict(TV=(-5.1, 1.01, 'S'), SOFA=(-5.1, -1.7, 'N', 'm'), MESA=(.2, -3.0, 'S', 'm'), COZ=(1.35, 4.76, 'S'), T1=(-1.99, -.15, 'W'), T2=(-6.76, -3.9, 'E'), CAMA=(-6.76, 3.85, 'E'), COM=(-5.2, 1.19, 'N'), ARM1=(-1.99, 4.1, 'W'), ARM2=(-1.99, 3.0, 'W'), COFRE=(-1.81, -.6, 'E'), SG=(-.4, .51, 'S'), CH=(.1, 2.6), P1=(-1.99, -3.6, 'W'), P2=(2.31, -1.0, 'W'), G1=(6.76, 3.6, 'W'), G2=(4.3, 4.76, 'S'))]
# ------------------------------------------------------------ pecas: caminho e para onde fica a frente no modelo (- = -y, + = +y, x = +x)
D, S_, B_ = '/Game/Lojas/diner/SM_F14_%s/StaticMeshes/SM_F14_%s', '/Game/Lojas/mercado/Supermarket_All/StaticMeshes/SM_Supermarket_%s', '/Game/Lojas/padaria/SM_F15_%s/StaticMeshes/SM_F15_%s'
MOD, ROU = '/Game/Modelos/%s/SM_%s', '/Game/Roubo/Modelos/SM_%s'
d2 = lambda p, n: p % (n, n)
PECA = dict(mesa=(d2(MOD, 'mesa'), '-'), sofa=(d2(MOD, 'sofa'), '+'), cama=(d2(MOD, 'cama'), 'x'), comoda=(ROU % 'mesa_receptador', '-'), cozinha=(ROU % 'cozinha', '-'), pc=(ROU % 'escrivaninha', '-'), armario=(ROU % 'armario', '-'), cofre=(d2(MOD, 'cofre'), '-'),
            planta=(d2(B_, 'Plant_Aspidistra_Pot'), '+'), geladeira=(d2(D, 'Refrigerator_Round_Shoulder'), '+'), jukebox=(d2(D, 'Jukebox_Starlane_40'), '+'), banco_v=(d2(D, 'Bench_Booth_Red'), '+'), chiclete=(d2(D, 'Gumball_Machine_Red'), '+'), pratel=(d2(D, 'Shelf_Wall_Steel_Rail'), '+'),
            telefone=(d2(D, 'Payphone_Wall_Three_Slot'), '+'), neon=(d2(D, 'Clock_Wall_Neon'), '+'), cartaz1=(d2(D, 'Poster_Sock_Hop'), '+'), cartaz2=(d2(D, 'Poster_Milk_Shakes'), '+'), cartaz3=(d2(D, 'Poster_Fresh_Pie'), '+'), cabide=(d2(D, 'Coat_Rail_Hat_Coat'), '+'),
            relogio=(d2(B_, 'Clock_Wall_Brass_600'), '+'), trigo=(d2(B_, 'Print_Framed_Wheat'), '+'), paes=(d2(B_, 'Print_Framed_Loaves'), '+'), mesinha=(d2(B_, 'Table_Cafe_Marble_Iron'), '-'), cadeira=(d2(B_, 'Chair_Bentwood_Cane'), '+'), prat_m=(d2(B_, 'Shelf_Wall_Maple_1250'), '+'), cesto=(d2(B_, 'Basket_Floor_Round_Tall'), '+'),
            bolo=(d2(B_, 'Cake_Layer_Chocolate'), '+'), pbolo=(d2(B_, 'Cake_Stand_Porcelain'), '+'), flor=(d2(B_, 'Vase_Daisies'), '+'), pote1=(d2(B_, 'Jar_Glass_Flour'), '+'), pote2=(d2(B_, 'Jar_Glass_Grain'), '+'), farinha=(d2(B_, 'Sack_Flour_Open_Scoop'), '+'),
            caixas_a=(S_ % 'CardboardBoxes_A', '-'), caixas_b=(S_ % 'CardboardBoxes_B', '-'), engradado=(S_ % 'CrateStack_A', '-'), engradado2=(S_ % 'CrateStack_B', '-'), palete=(S_ % 'PalletStack_A', '-'), carrinho=(S_ % 'RollCage_A', '-'), escada=(S_ % 'StepLadder_A', '-'), vinho=(S_ % 'WineBottle_A', '-'), mural=(S_ % 'NoticeBoard_A', '-'),
            vitrine=(ROU % 'vitrine_luxo', '-'), adega=(ROU % 'adega', '-'), bau=(ROU % 'bau', '-'), pneus=(ROU % 'pneus', '-'), papelao=(ROU % 'papelao', '-'), ferramentas=(ROU % 'painel_ferramentas', '-'),
            tv=(ROU % 'tv_led', '-'), notebook=(d2(MOD, 'notebook'), '-'), celular=(d2(MOD, 'celular'), '-'), tablet=(d2(MOD, 'tablet'), '-'), colar=(d2(MOD, 'colar'), '-'), pulseira=(d2(MOD, 'pulseira'), '-'), mala=(d2(MOD, 'mala'), '-'), grana=(d2(MOD, 'grana'), '-'), micro=(ROU % 'microondas', '-'), livro=(d2(MOD, 'livro'), '-'), barra=(ROU % 'barras', '-'), furadeira=(d2(MOD, 'furadeira'), '-'),
            pistola=('/Game/Weapons/Pistol/Meshes/SM_Pistol', '-'), quadro=(ROU % 'quadro_4', '-'), vaso=(ROU % 'vaso_museu', '-'))
for k in range(12): PECA['quadro_%d' % k] = (ROU % ('quadro_%d' % k), '-')
MED = json.load(open(os.path.join(A, 'medidas32.json')))
def caixa(p):
    b = MED.get(PECA[p][0]); assert b or p == 'pistola', 'sem medida: ' + p; return [v / 100 for v in b] if b else [-.12, -.02, 0, .12, .02, .15]
GIRO = {'S': 0, 'E': 90, 'N': 180, 'W': -90}
def giro(p, lado): q = PECA[p][1]; return {'-': GIRO[lado], '+': GIRO[lado] + 180, 'x': GIRO[lado] - 90}[q]
def gira(x, y, g): a = math.radians(g); c, s = round(math.cos(a), 9), round(math.sin(a), 9); return x * c - y * s, x * s + y * c
def ocupa(p, x, y, g, e=1.0):
    b = caixa(p); q = [gira(i * e, j * e, g) for i in (b[0], b[3]) for j in (b[1], b[4])]; return min(i for i, _ in q) + x, min(j for _, j in q) + y, max(i for i, _ in q) + x, max(j for _, j in q) + y
def encosta(p, lug, e=1.0, z=0.0, lado2=0.0):
    """(x, y, giro) da peca com as costas no lugar; lado2 = quanto anda ao longo da parede"""
    x, y, l = lug[:3]; g = giro(p, l); a = ocupa(p, 0, 0, g, e); mx, my = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
    if len(lug) > 3: return x - mx, y - my, g
    f = .012
    if l == 'S': return x - mx + lado2, y - a[3] - f, g
    if l == 'N': return x - mx + lado2, y - a[1] + f, g
    if l == 'E': return x - a[0] + f, y - my + lado2, g
    return x - a[2] - f, y - my + lado2, g

# ------------------------------------------------------------ temas. moveis: (peca, lugar, escala, z, ao longo); rouba: (nome, peca, em cima de que lugar, ao longo, para a frente, valor, escala)
QN = ['Quadro: Pôr do sol no mar', 'Quadro: Serra azul', 'Quadro: Campo de trigo', 'Quadro: Noite na cidade', 'Quadro: Floresta', 'Quadro: Barco à vela', 'Quadro: Composição', 'Quadro: Círculos', 'Quadro: Ondas', 'Quadro: Frutas na mesa', 'Quadro: Deserto', 'Quadro: Inverno']
BASE = [('cozinha', 'COZ', 1, 0, 0), ('comoda', 'COM', 1, 0, 0), ('cama', 'CAMA', 1, 0, 0), ('mesa', 'MESA', 1, 0, 0)]
SALA = [('mesa', 'TV', 1, 0, 0), ('sofa', 'SOFA', 1, 0, 0)]
TEMAS = [
 dict(nome='familia', piso='madeira_clara', cor='parede_1', luz=(255, 232, 200), moveis=BASE + SALA + [('geladeira', 'T1', 1, 0, 0), ('planta', 'T2', .8, 0, 0), ('trigo', 'P1', 1.4, 1.3, -.3), ('paes', 'P1', 1.4, 1.3, .35), ('quadro_2', 'P2', .7, 1.3, 0), ('papelao', 'G2', 1, 0, 0)],
      rouba=[('TV', 'tv', 'TV', 0, 0, 900, 1), ('Notebook', 'notebook', 'MESA', .1, 0, 1200, 1.3), ('Celular', 'celular', 'MESA', -.5, .1, 600, 1), ('Dinheiro', 'grana', 'MESA', .5, -.15, 600, 1.5), ('Colar de perolas', 'colar', 'COM', -.3, 0, 2100, 1), ('Pulseira de ouro', 'pulseira', 'COM', .1, .1, 1400, 1.4), ('Micro-ondas', 'micro', 'COZ', .35, 0, 450, 1), ('Mala', 'mala', 'G1', 0, 0, 700, 1)], cofre=(1800, 4200)),
 dict(nome='colecionador', piso='marmore', cor='branco', luz=(255, 244, 226), moveis=BASE + [('sofa', 'SOFA', 1, 0, 0), ('comoda', 'TV', 1, 0, 0), ('adega', 'T1', 1, 0, 0), ('planta', 'T2', .9, 0, 0), ('vinho', 'COZ', 1, 'topo', .5), ('caixas_a', 'G2', 1, 0, 0)],
      rouba=[('Q', 'quadro_0', 'P1', 0, 0, 5200, .9), ('Vaso antigo', 'vaso', 'TV', -.35, 0, 3400, .7), ('Tablet', 'tablet', 'MESA', .2, 0, 800, 1), ('Dinheiro', 'grana', 'MESA', -.45, 0, 900, 1.5), ('Relógio de luxo', 'pulseira', 'COM', .3, .1, 1900, 1.4), ('Celular', 'celular', 'COM', -.4, .1, 700, 1), ('Mala', 'mala', 'G1', 0, 0, 900, 1)], cofre=(2800, 5200)),
 dict(nome='gamer', piso='piso_loja', cor='parede_noite', luz=(150, 170, 255), moveis=BASE + SALA + [('pc', 'T1', 1, 0, 0), ('chiclete', 'T2', 1, 0, 0), ('neon', 'P2', 1.2, 1.75, 0), ('cartaz1', 'P1', 1, 1.2, -.35), ('cartaz2', 'P1', 1, 1.2, .35), ('caixas_b', 'G2', 1, 0, 0)],
      rouba=[('TV', 'tv', 'TV', 0, 0, 1100, 1), ('Notebook', 'notebook', 'MESA', .35, 0, 1500, 1.3), ('Notebook', 'notebook', 'MESA', -.35, 0, 1300, 1.3), ('Tablet', 'tablet', 'COM', -.4, 0, 800, 1), ('Tablet', 'tablet', 'COM', .1, 0, 700, 1), ('Celular', 'celular', 'COM', .5, .1, 900, 1), ('Micro-ondas', 'micro', 'COZ', .35, 0, 450, 1)], cofre=(1200, 2600)),
 dict(nome='musico', piso='madeira', cor='parede_barro', luz=(255, 196, 140), moveis=BASE + [('sofa', 'SOFA', 1, 0, 0), ('banco_v', 'TV', 1, 0, 0), ('jukebox', 'T1', 1, 0, 0), ('chiclete', 'T2', 1, 0, 0), ('cartaz1', 'P1', 1, 1.2, -.4), ('cartaz3', 'P1', 1, 1.2, .4), ('telefone', 'P2', 1, 1.2, 0), ('engradado', 'G2', 1, 0, 0)],
      rouba=[('Notebook', 'notebook', 'MESA', .2, 0, 1000, 1.3), ('Dinheiro', 'grana', 'MESA', -.4, 0, 1100, 1.5), ('Celular', 'celular', 'COM', -.4, .1, 600, 1), ('Pulseira de ouro', 'pulseira', 'COM', 0, .1, 1700, 1.4), ('Colar de ouro', 'colar', 'COM', .45, 0, 2300, 1), ('Mala', 'mala', 'G1', 0, 0, 900, 1), ('Micro-ondas', 'micro', 'COZ', .35, 0, 450, 1)], cofre=(1500, 3600)),
 dict(nome='confeiteira', piso='madeira_clara', cor='parede_3', luz=(255, 224, 206), moveis=BASE + [('mesa', 'TV', 1, 0, 0), ('mesinha', 'T1', 1, 0, 0), ('cadeira', 'T2', 1, 0, 0), ('planta', 'SOFA', 1, 0, 0), ('prat_m', 'P1', 1, 1.5, 0), ('relogio', 'P2', 1, 1.8, 0), ('farinha', 'G2', 1, 0, .5), ('cesto', 'G2', 1, 0, -.4), ('pbolo', 'MESA', 1, 'topo', -.35), ('flor', 'T1', 1, 'topo', 0), ('pote1', 'TV', 1, 'topo', -.4), ('pote2', 'TV', 1, 'topo', -.2), ('bolo', 'TV', 1, 'topo', .35)],
      rouba=[('Celular', 'celular', 'MESA', .4, .1, 400, 1), ('Dinheiro', 'grana', 'MESA', .05, .1, 800, 1.5), ('Colar de perolas', 'colar', 'COM', -.45, 0, 2400, 1), ('Colar de brilhantes', 'colar', 'COM', 0, 0, 3600, 1), ('Pulseira de prata', 'pulseira', 'COM', .45, .1, 700, 1.4), ('Micro-ondas', 'micro', 'COZ', .35, 0, 450, 1), ('Mala', 'mala', 'G1', 0, 0, 600, 1)], cofre=(2000, 4600)),
 dict(nome='contrabandista', piso='concreto', cor='concreto', luz=(214, 226, 255), moveis=BASE + [('palete', 'TV', 1, 0, 0), ('engradado', 'T1', 1, 0, -.4), ('engradado2', 'T1', 1, 0, .35), ('caixas_a', 'T2', 1, 0, 0), ('mural', 'P1', 1.2, 1.25, 0), ('carrinho', 'G2', 1, 0, -.45), ('caixas_b', 'G2', 1, 0, .5)],
      rouba=[('Dinheiro', 'grana', 'MESA', -.45, 0, 1500, 1.8), ('Dinheiro', 'grana', 'MESA', 0, .1, 1200, 1.8), ('Pistola', 'pistola', 'MESA', .45, 0, 900, 1), ('Celular', 'celular', 'COM', -.5, .1, 500, 1), ('Celular', 'celular', 'COM', -.3, .1, 500, 1), ('Tablet', 'tablet', 'COM', .2, 0, 800, 1), ('Furadeira', 'furadeira', 'G1', 0, 0, 450, 1)], cofre=(2600, 5600))]
# quem mora com que tema: 4 casas para cada um, sempre com plantas diferentes nas 3 primeiras
def casas():
    q = [c for c in json.load(open(os.path.join(A, 'casas.json'), encoding='utf-8')) if c['casa'] < 0]; gr = [[] for _ in TEMAS]
    for i, c in enumerate(q): gr[i % 6].append(c)
    r = []
    for t, g in enumerate(gr):
        o = [g.pop(0)]      # as paginas seguem para a casa mais perto
        while g: k = min(g, key=lambda c: math.dist((c['x'], c['y']), (o[-1]['x'], o[-1]['y']))); g.remove(k); o.append(k)
        for p, c in enumerate(o): r.append(dict(c, tema=t, pag=p, planta=(p + t) % 3, chao=(p + t) % 2 == 1, raro=t if p == 3 else {(1, 0): 6, (3, 1): 7, (0, 2): 8, (5, 0): 9}.get((t, p), -1), quadro=(t * 4 + p) % 12))
    return r

def monta(c):
    """tudo o que a casa tem: moveis [(peca, x, y, z, giro, escala, colide)], coisas de roubar [(nome, peca, x, y, z, giro, escala, valor)], pagina, armarios, cofre, esconderijo"""
    t, L = TEMAS[c['tema']], LUG[c['planta']]; mv, ro, topo = [], [], {}
    for p, lg, e, z, s in t['moveis']:
        x, y, g = encosta(p, L[lg], e, 0, s); chao = z == 0
        if z == 'topo': b = topo[lg]; x, y, g = b[1] + gira(s, 0, b[4])[0], b[2] + gira(s, 0, b[4])[1], b[4]; z = b[3]
        elif chao: topo.setdefault(lg, (p, (lambda o: (o[0] + o[2]) / 2)(ocupa(p, x, y, g, e)), (lambda o: (o[1] + o[3]) / 2)(ocupa(p, x, y, g, e)), ALT.get(p, caixa(p)[5]) * e, GIRO[L[lg][2]]))
        mv.append((p, x, y, z + Z, g, e, chao))
    for n, p, lg, s, fr, v, e in t['rouba']:
        if n == 'Q': k = c['quadro']; x, y, g = encosta('quadro_%d' % k, L[lg], e); ro.append((QN[k], 'quadro_%d' % k, x, y, 1.05 + Z, g, e, v)); continue
        if lg not in topo: x, y, g = encosta(p, L[lg], e, 0, s); ro.append((n, p, x, y, Z, g, e, v)); continue
        b = topo[lg]; dx, dy = gira(s, -fr, b[4]); ro.append((n, p, b[1] + dx, b[2] + dy, b[3] + Z + .01, b[4] + (12 if e == 1.3 else 0), e, v))
    b = topo['COM']; dx, dy = gira(.72, 0, b[4]); pag = (b[1] + dx, b[2] + dy, b[3] + Z + .01, b[4] + 20)
    return dict(moveis=mv, rouba=ro, pagina=pag, armarios=[encosta('armario', L['ARM1']) + (True,), encosta('armario', L['ARM2']) + (False,)], cofre=encosta('cofre', L['COFRE']), lcofre=L['COFRE'], segredo=(L['CH'] if c['chao'] else L['SG']), tema=t)
ALT = dict(pc=.76, cozinha=.92, adega=2.3, geladeira=1.75, cadeira=.46, comoda=.84, prat_m=.03)

if __name__ == '__main__':
    ruim = 0; q = casas(); print(len(q), [(c['nome'], TEMAS[c['tema']]['nome'], c['planta'], 'chao' if c['chao'] else 'quadro', c['raro']) for c in q])
    for pl in range(3):
        for t in range(6):
            c = dict(tema=t, planta=pl, chao=False, quadro=0, raro=-1, pag=0); m = monta(c); cx = [(p,) + ocupa(p, x, y, g, e) for p, x, y, z, g, e, co in m['moveis'] if co]
            cx += [('armario',) + ocupa('armario', *a[:3]) for a in m['armarios']] + [('cofre',) + ocupa('cofre', *m['cofre'])] + [(p,) + ocupa(p, x, y, g, e) for n, p, x, y, z, g, e, v in m['rouba'] if z == Z]
            par = []
            for ei, k, a, b, vs in PAREDES[pl]:
                q0 = a
                for v, l in vs + [(b, 0)]: par.append((k - .075, q0, k + .075, v) if ei == 'x' else (q0, k - .075, v, k + .075)); q0 = v + l
            for i, a in enumerate(cx):
                if a[1] < -6.79 or a[3] > 6.79 or a[2] < -4.79 or a[4] > 4.79: print('FORA', pl, t, a); ruim += 1
                for b in [('parede',) + w for w in par] + cx[i + 1:]:
                    if min(a[3], b[3]) - max(a[1], b[1]) > .02 and min(a[4], b[4]) - max(a[2], b[2]) > .02: print('SOBREPOE', pl, t, a[0], b[0], [round(v, 2) for v in a[1:] + b[1:]]); ruim += 1
            G, P, R = {}, .1, .36      # anda pela casa: da porta da frente ate perto de tudo, com o corpo de 36 cm de raio
            obs = [w[1:] for w in cx] + par; liv = lambda x, y: -6.78 + R < x < 6.78 - R and -4.78 + R < y < 4.78 - R and not any(a - R < x < c_ + R and b - R < y < d + R for a, b, c_, d in obs)
            fila = [(-35, -44)]; vis = {fila[0]}
            if not liv(-3.5, -4.4): print('PORTA TAPADA', pl, t); ruim += 1
            while fila:
                i, j = fila.pop()
                for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if (a, b) not in vis and liv(a * P, b * P): vis.add((a, b)); fila.append((a, b))
            alvo = [(n, x, y) for n, p, x, y, z, g, e, v in m['rouba']] + [('pagina', *m['pagina'][:2]), ('arm1', *m['armarios'][0][:2]), ('arm2', *m['armarios'][1][:2]), ('cofre', *m['cofre'][:2]), ('SG', *LUG[pl]['SG'][:2]), ('CH', *LUG[pl]['CH']), ('fundos', -.85, 4.3), ('garagem', 4.7, -3.9)]
            for n, x, y in alvo:
                d = min(math.dist((i * P, j * P), (x, y)) for i, j in vis)
                if d > (1.0 if n not in ('fundos', 'garagem') else .3): print('LONGE', pl, t, n, round(d, 2)); ruim += 1
            for x, y in PESSOAS[pl]:
                if not liv(x, y): print('PESSOA PRESA', pl, t, x, y); ruim += 1
            sx, sy = LUG[pl]['CH']
            for a in cx:
                if min(a[3], sx + .4) - max(a[1], sx - .4) > 0 and min(a[4], sy + .4) - max(a[2], sy - .4) > 0: print('ALCAPAO TAPADO', pl, t, a[0]); ruim += 1
    print('problemas', ruim)