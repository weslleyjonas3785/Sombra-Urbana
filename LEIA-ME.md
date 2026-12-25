# Sombra Urbana

Para jogar: abra o `SombraUrbana.exe` (ele se atualiza sozinho) ou abra `JogoDeRoubar.uproject` na Unreal 5.8 e aperte **Play**.

| Tecla | O que faz |
|---|---|
| W A S D + mouse | andar e olhar |
| Shift / Espaço / C | correr / pular / agachar (menos barulho) |
| Segurar G | virar bandido (veste a balaclava) ou voltar ao normal |
| E | usar, abrir, pegar, assaltar |
| Segurar botão direito / esquerdo / R | mirar / atirar / recarregar |
| F | mandar todos deitarem |
| Segurar Q | responder à polícia |
| 1 / 2 / 3 / 4 | pistola / arma longa / comida ou bebida / curativo |
| Tab | abrir ou fechar a mochila; arraste as coisas para os slots 1 a 4 |
| E atrás do carro | abrir o porta-malas; clique passa cada coisa |
| E no caixa eletrônico ou cofre | no modo roubo, arrombar com maçarico, furadeira ou gazua |
| E na registradora | no modo roubo, pegar o dinheiro (5 s, sem ferramenta) |
| Shift + clique | pegar na hora um item de cofre, armário ou vítima |
| M | mapa: dois cliques marcam, botão direito desmarca |
| P | pausa, salvar e configurações |

## Pedir mudanças ao Claude

Abra uma conversa **nesta pasta** e peça normalmente. Ele lê o `CLAUDE.md` sozinho e usa a lista em `SISTEMAS.md` para ir direto ao arquivo certo. A mesma lista mostra o que já está pronto do GDD e o que falta.

## Personagens

São do pacote Microsoft Rocketbox (licença MIT, pode usar em jogo comercial; mantenha o aviso em `Ferramentas/personagens/original/LICENSE-Rocketbox.md`).

## Onde está cada coisa (Content/Mapa)

- `Ilhas`: o nível. No Outliner, cada bairro tem sua pasta (Construcoes e Locais).
- `Modelos`: prédios, casas, lojas, árvores, guindastes, barcos.
- `Mundo`: terreno, ruas, calçadas, pontes, píeres, mar.
- `Materiais` e `Texturas`.
- `Jogo`: mapa da tecla M (`BP_MapaHUD`) e resgate do mar (`BP_ResgateDoMar`).

Os locais (lojas, museu, banco, posto...) têm a tag `Local` e uma segunda tag com o tipo. O ponto central de cada bairro tem a tag `Bairro`.

## Refazer o mapa por script (opcional)

Os scripts em `Ferramentas/mapa` geraram tudo, nesta ordem: `layout.py`, `texturas.py`, `ue_1` a `ue_5`.

**Cuidado:** `ue_4_nivel.py` recria o nível `Ilhas` do zero e apaga o que foi mudado à mão. Depois dele é preciso rodar `ue_5_jogo.py` no editor aberto, apagando antes os `BP_*` de `Content/Mapa/Jogo`.
