# -*- coding: utf-8 -*-
"""Tamanho dos estabelecimentos e valor por bairro. Usado pelos scripts de mapa/, cidade/ e roubo/ (python comum serve).
As medidas dos scripts continuam as da planta antiga da loja (14 x 11 m, frente em y -5,5). Cada lugar do layout.json tem 'f' (1 a 1,18): ida() leva um ponto da planta
para o tamanho real, crescendo para os lados e para o fundo, e a frente nao sai da calcada. Movel e parede crescem junto (cresce), so na largura e no fundo: nada fica mais alto."""
import math, unicodedata
FRENTE_Y = -5.5
H_LOJA, TETO = 5.6, 4.7           # laje e forro das lojas (eram 4,4 e 3,4)
H_CASA = 3.9                      # pe-direito das casas em que se entra (era 3)
H_ANEXO = 4.1                     # corredores e salas dos fundos (era 2,98)
SOBE = 1.2                        # quanto as luzes de dentro subiram


def f(l): return float(l.get('f', 1.0))
def eixo_y(l): return FRENTE_Y if l.get('tipo') == 'loja' else 0.0


def ida(l, x, y):
    k, c = f(l), eixo_y(l); return x * k, c + (y - c) * k


def vinda(l, x, y):
    k, c = f(l), eixo_y(l); return x / k, c + (y - c) / k


def centro(l):
    """onde fica a origem do modelo no mapa (m). A loja cresce a partir do meio dela; para a frente nao sair do lugar, o meio vai para o fundo. Todo ator do tamanho da planta tem de ficar aqui, e nao em l['x'], l['y']"""
    x, y = ida(l, 0.0, 0.0); c, s = math.cos(l['ang']), math.sin(l['ang']); return l['x'] + x * c - y * s, l['y'] + x * s + y * c


def fz(l):      # altura: casa cresce por igual, predio menos
    k = f(l); return 1.0 if l.get('tipo') == 'loja' else k if str(l.get('tipo', '')).startswith(('casa', 'mansao')) else 1 + (k - 1) * .4


def cresce(a, l):
    """aumenta um ator ja posto no nivel, so na largura e no fundo"""
    k = f(l)
    if k != 1.0: e = a.get_actor_scale3d(); e.x *= k; e.y *= k; a.set_actor_scale3d(e)
    return a


# quanto vale o que se rouba em cada bairro. Vermelho = area perigosa, paga mais (o mapa mostra em vermelho)
VALOR = {'Alto dos Pinheiros': 1.5, 'Bairro Europa': 1.4, 'Bairro do Lago': 1.15, 'Vila da Colina': 1.8, 'Costa Oeste': 1.65, 'Centro Historico': 1.3, 'Zona Industrial': .85, 'Vila da Sul': 1.7, 'Praia do Sul': 1.1,
         'Porto Novo': .9, 'Bairro do Parque': 1.75, 'Zona do Petroleo': 1.0, 'Jardim Floresta': .95, 'Distrito Comercial': 1.8, 'Baia Azul': 1.05}


def valor(bairro):
    n = ''.join(c for c in unicodedata.normalize('NFD', str(bairro or '')) if not unicodedata.combining(c)); return VALOR.get(n, 1.0)
