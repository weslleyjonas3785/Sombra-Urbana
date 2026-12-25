# Lista de sistemas

Situação: ✅ pronto · 🟡 em parte · ⬜ falta. Caminhos de script a partir de `Ferramentas/`; de asset a partir de `Content/`.

## Prontos: onde mexer

| Quero mudar... | Script e lugar exato | Asset | Rodar | Testar (cena) |
|---|---|---|---|---|
| Quantos pedestres, carros, viaturas, policiais a pé | `cidade/3_povoar.py`: `N_*` no topo | `Cidade/` | `cidade\3_povoar.py -Editor` | `centro` |
| Quem aparece na rua | `cidade/3_povoar.py`: `HOMENS`, `MULHERES` | `Pessoas/Modelos` | igual | `pedestre` |
| Quem trabalha ou é cliente em cada local | `cidade/3_povoar.py`: seção `LOCAIS` | nível, pasta `Cidade/Pessoas nos locais` | igual | `pizzaria`, `loja`, `banco`, `museu` |
| Cores dos carros | `cidade/3_povoar.py`: `CORES` | `Cidade/Materiais` | igual | `centro` |
| Viatura (letreiro, giroflex) | `cidade/3_povoar.py`: bloco `if pol:` | `Mapa/Modelos/SM_giroflex` | igual | `viatura` |
| Carros estacionados | `cidade/3_povoar.py`: `parados` | nível, `Cidade/CarrosParados` | igual | `centro` |
| Velocidade dos carros | `cidade/3_povoar.py`: `vm` | `Cidade/BP_Carro` | igual | `frear` |
| Como o carro freia, faz curva, reaparece | `roubo/viatura.bp`: `EventTick`, `Olha`, `NaCurva` | `Cidade/BP_Carro` | `$env:SO='BP_Carro'` e `roubo\2_blueprints.py -Editor` | `frear` |
| Como o pedestre anda, para, desvia | `roubo/pessoa.bp`: `EventTick`, `Anda` | `Cidade/BP_Pedestre` | `$env:SO='BP_Pedestre'` e o mesmo script | `pedestre` |
| Caminho das calçadas e das faixas | `cidade/1_rotas.py` (Python comum; desenha `rotas.png`) | nível, `Cidade/Rotas` | depois `3_povoar.py` | `colisao.py` |
| Personagem do jogador | `personagens/ue_3_jogador.py`: `QUEM` | `ThirdPerson/Blueprints/BP_ThirdPersonCharacter` | `personagens\ue_3_jogador.py` | `rua_da_casa` |
| Movimentos do jogador | `personagens/ue_2_ajustar.py`: parte 3 (retarget) | `Pessoas/Jogador/ABP_Unarmed_RB` | `personagens\ue_2_ajustar.py` | `rua_da_casa` |
| Acrescentar personagem ou animação | arquivos em `personagens/original`, depois `ue_1_importar.py` | `Pessoas/` | `$env:PESSOAS_SO='Nome'` e `personagens\ue_1_importar.py` | `pedestre` |
| Prédio, loja, móveis, interior | `mapa/malha.py`: função com o nome do modelo (`loja`, `mesa`, `dentro_banco`, `dentro_museu`...) | `Mapa/Modelos/SM_*` | `$env:MAPA_SO='nome'` e `mapa\ue_2_modelos.py` | cena do local |
| Cores e materiais do mapa | `mapa/ue_1_materiais.py`: `INST`, `PAREDES`, `TOLDOS` | `Mapa/Materiais` | `mapa\ue_1_materiais.py` | qualquer |
| Traçado de ruas, onde fica cada local | `mapa/layout.py` gera `layout.json` | nível `Mapa/Ilhas` | refaz tudo: `ue_3`, `ue_4`, `ue_5`, `1_rotas`, `3_povoar` | `colisao.py` |
| Sol, céu, neblina, exposição | `mapa/ue_4_nivel.py`: seção `ceu e luz` (ou à mão no nível, pasta `Ceu`) | nível | | qualquer |

## Jogo (roubo, polícia, casas, carros, clima): onde mexer

O código do jogo está em textos `.bp` em `roubo/`. Abra só a função citada (`(fn Nome`). Depois de mudar: `$env:SO='BP_X'` e `roubo\2_blueprints.py -Editor` (só reescreve o que mudou). Teste com `testes\jogar.ps1 <roteiro>`.

| Quero mudar... | Arquivo e função | Blueprint (`SO`) | Roteiro de teste |
|---|---|---|---|
| Teclas | `roubo/jogador.bp`: linha `teclas` no topo | `BP_Ladrao` | `menu` |
| Câmera que gira sozinha para trás do jogador | `jogador.bp`: `Camera` | `BP_Ladrao` | `camera` |
| Modo roubo (segurar G): só a balaclava muda, a roupa fica | `jogador.bp`: `Jogando`, `BotaMascara`, `Veste`, `PoeTouca`; malha em `2_blueprints.py`: `touca(o)` | `BP_Ladrao`, `BP_Carro` | `capuz` |
| Cena do G (abaixar, mochila no chão, balaclava, levantar); a mochila fica sempre nas costas | `jogador.bp`: `Cena`, `PassoCena`, `PoeMochila`; poses `vira_bandido`, `desvira` em `personagens/ue_4_acoes.py` | `BP_Ladrao` | `mochila` |
| Slots 1 a 4 e arrastar no Tab | `jogador.bp`: `Escolhe`, `PoeRapido`, `UsaRapido`; tela em `hud.bp`: `Rapido`, `Inventario`; desenhos em `roubo/icones.py` | `BP_Ladrao`, `BP_MapaHUD` | `mochila` |
| Armas: tiro, dano, recarga, troca | `jogador.bp`: `Atira`, `Acertou`, `Recarrega`, `TrocaArma` | `BP_Ladrao` | `tiro` |
| Encaixe da arma na mão | `roubo/1_encaixes.py`, `1b_pose_arma.py` | assets em `Roubo/` | `menu` |
| Apontar, render, mandar deitar (F) | `jogador.bp`: `Aponta`, `TodosNoChao` | `BP_Ladrao` | `loja` |
| Roda de respostas à polícia (segurar Q), prisão, multa | `jogador.bp`: `Roda`, `Responde`, `Ajoelha`, `Algemar`, `Prisao` | `BP_Ladrao` | `policia` |
| Vida, estamina, cair no "limbo" | `jogador.bp`: `Ferir`, `Limbo` | `BP_Ladrao` | `nado` |
| Nadar e se afogar | `jogador.bp`: `Agua`, `AguaEm` | `BP_Ladrao` | `nado` |
| Agachar (C), barulho, orelha | `jogador.bp`: `Agacha`, `Furtivo`, `AchaOuvinte`, `Escutado`; quem ouve em `pessoa.bp`: `Ouve`, `Estranha` | `BP_Ladrao`, `BP_Pedestre` | `furtivo` |
| Quanto rende roubar quieto ou ser ouvido | `jogador.bp`: `Saque` | `BP_Ladrao` | `furtivo` |
| Espaços da mochila (15, 25, 45) e quanto cada coisa ocupa | `jogador.bp`: `Mochila`, `EspNome`, `EspTam`, `Guarda`, `Conta`; tela do Tab em `hud.bp`: `Inventario` | `BP_Ladrao`, `BP_MapaHUD` | `condominio` |
| Dinheiro em maços de até 260 mil na mochila (saldo só aparece no notebook) | `jogador.bp`: `Macos`, `Conta`, `Guarda`; tela em `hud.bp`: `Inventario`, `Loja` | `BP_Ladrao`, `BP_MapaHUD` | `dinheiro` |
| Onde ficam os caixas eletrônicos e as registradoras, modelos, quanto rendem | `roubo/3b_caixas.py -Editor` | nível, pasta `Caixas` | `dinheiro` |
| Porta-malas: E atrás do carro, clique passa a coisa (60 espaços) | `jogador.bp`: `AchaCarro` (posição), `UsaBau`, `Passa`, `NoBau`; tela em `hud.bp`: `Bau`, `Espacos` | `BP_Ladrao`, `BP_MapaHUD` | `condominio` |
| Carro apreendido na prisão, conta e retirada | `jogador.bp`: `Algemar` (`Revista`), `Apreende`, `PagaConta`, `Retira`; policial que revista em `policial.bp`: `RevistaBau` | `BP_Ladrao`, `BP_Policial` | `reboque` |
| Delegacia e serviço de reboque (lugar, prédios, vagas) | `roubo/3_becos.py`: `DELEGACIA`, `patio()`, `delegacia()` | nível, pasta `Becos/Delegacia` | `reboque` |
| O que se perde ao morrer ou ser preso | `jogador.bp`: `Solta` | `BP_Ladrao` | `condominio`, `policia` |
| Condomínio (lugar, muro, casas) | `roubo/3_becos.py`: `SITIO`, `condominio()`; móveis e objetos das casas em `casa()` | nível, pasta `Becos/Condominio` | `condominio` |
| Moitas de esconder | regra em `jogador.bp`: `AchaMoita`; lugares em `roubo/3_becos.py` | `BP_Ladrao` | `furtivo` |
| Preços, lista e nomes dos produtos | `jogador.bp`: `PNome`, `PPreco`, `LojaIni`, `LojaFim` | `BP_Ladrao` | `casa` |
| Lojas, notebook, bancada, entrega na porta | `jogador.bp`: `MontaMenu`, `Compra`, `FazCompra`, `Entrega`, `PegaCaixa` | `BP_Ladrao` | `casa` |
| Salvar e continuar | `jogador.bp`: `SalvaJogo`, `CarregaJogo`; dados em `progresso.bp` | `BP_Ladrao` | `casa` |
| Efeito de bandagem, kit médico, comida e água | `jogador.bp`: `UsaRapido`, `Consome` | `BP_Ladrao` | `casa` |
| Roubar carro: destravar por fora, E entra, fios dentro, dirigir, desmanche | `jogador.bp`: `UsaCarro`, `ComecaFios`, `LigaFio`, `ErraFio`, `VendeCarro` | `BP_Ladrao` | `carro` |
| Direção, batida, dano, explosão, atropelar | `viatura.bp`: `Dirige`, `Colide`, `Choque`, `Danifica`, `Explode`, `Atropela`, `Vale` | `BP_Carro` | `carro` |
| Viaturas atendendo chamado, abrir caminho | `viatura.bp`: `Atender`, `Chega`, `Desembarca`, `Olha` | `BP_Carro` | `policia` |
| Policial a pé: ordem, tiro, algema | `policial.bp`: `Encara`, `Pensa`, `Atira`, `Levar` | `BP_Policial` | `policia` |
| Pessoas: fugir, gritar, ligar para o 190 (digitar, chamar, atendente, fala) | `pessoa.bp`: `Vigia`, `Foge`, `Assaltado`, `Ameaca`; ligação: `EventTick`, estado 4 (`LigEt`) | `BP_Pedestre` | `ligacao` |
| Frases ao esbarrar, desconfiar (sujo com a polícia ou devendo), ver a máscara, bairro pesado | texto e voz: `sons/1_vozes.py` (`FRASES`); quando fala: `pessoa.bp`: `Esbarra`, `Susto`, `Frase`; quem é "sujo": `jogador.bp`: `Sujo`, `SujoAte` | `BP_Pedestre`, `BP_Ladrao` | `frases` |
| Pessoas na chuva e à noite | `pessoa.bp`: `Abriga`; `mundo.bp`: `Clima`, `Dorme` | `BP_Pedestre`, `BP_Mundo` | `noite` |
| Hora do dia, chuva, luzes, volta do dinheiro (20 min) | `mundo.bp`: `Ceu`, `Clima`, `Acende`, `Confere` | `BP_Mundo` | `noite` |
| Porta, alarme, cofre, caixa, lixeira, broca | `coisa.bp` (o número em `Tipo` diz o que é) | `BP_Coisa` | `loja`, `banco` |
| Caixa eletrônico e cofre: ferramenta e tempo da barra (maçarico, furadeira, gazua, chave). Registradora: sem ferramenta, 5 s | `jogador.bp`: `UsaCoisa` (3, 18, 19), `Arromba`; recolher o dinheiro: `Coleta`, `GuardaMaco`; o que tem dentro em `coisa.bp`: `Enche` | `BP_Coisa`, `BP_Ladrao` | `dinheiro` |
| Chave de cofre, vendedor que liga se parar de apontar | `jogador.bp`: `Arromba`; sorteio em `coisa.bp`: `Enche`; vendedor em `pessoa.bp`: `Age` (2) | `BP_Ladrao`, `BP_Coisa`, `BP_Pedestre` | `rob` |
| Lista do que tem dentro, Shift + clique | `jogador.bp`: `Clica` (4), `PegaDoBolso`, `PegaTudo` | `BP_Ladrao` | `seguranca` |
| Câmera de segurança: alcance, tempo, alarme, tiro | `jogador.bp`: `Cameras`, `OlhaCam`; `coisa.bp`: `Gira`, `Quebra`; círculo em `hud.bp`: `Olho`; lugares em `roubo/3_becos.py`: `camera(` | `BP_Ladrao`, `BP_Coisa`, `BP_MapaHUD` | `seguranca` |
| Quem está de mãos ao alto se encolhe ao ouvir tiro | `pessoa.bp`: `Age` (2) | `BP_Pedestre` | `seguranca` |
| Símbolos do mapa (desmanche, condomínio) | desenho em `roubo/icones.py`; uso em `hud.bp`: `Lugares` | `BP_MapaHUD` | `menu` |
| Tela inicial (segue a hora e a chuva do jogo salvo), pausa, ajustes | `hud.bp`: `Inicio`, `Botao`; hora em `jogador.bp`: `HoraMenu`; cena animada em `menu/ue_2_menu.py` (`CENA`) | `BP_MapaHUD`, `BP_Ladrao` | `horas` |
| Mapa (M), nomes, valores, marcação | `hud.bp`: `Mapa`, `Lugares` | `BP_MapaHUD` | `menu` |
| Barras, avisos, orelha, vida | `hud.bp`: `Jogo`, `Orelha`, `VidaDe`, `Caixinha` | `BP_MapaHUD` | `furtivo` |
| Textos em inglês e espanhol | `roubo/idiomas.py` | `BP_MapaHUD` | `menu` |
| Fundos das lojas: corredor, salas, objetos nas mesas e caixas | paredes e móveis: `roubo/3_becos.py`: `anexo()`; objetos: `solta(` | nível, pasta `Becos` | `loja` |
| Banco: porta dos funcionários, antessala, cofre gigante, mesa de dinheiro | `roubo/3_becos.py`: `anexo_banco`, `cofre_banco`; porta que gira em `coisa.bp` (Tipo 6) | nível, `BP_Coisa` | `banco` |
| Objetos encostados na mesa ou prateleira (rode sempre depois de mudar objetos) | `roubo/3c_assenta.py -Editor` | nível | `loja` |
| Alarme fechado ou aberto; aviso "só no modo roubo" | `coisa.bp`: `CaixaAlarme`; `jogador.bp`: `SoNoRoubo`, `Procura`, `AchaCarro` | `BP_Coisa`, `BP_Ladrao` | `loja` |
| Becos, portas dos fundos, casas, cofre do banco, moitas, desmanche | `roubo/3_becos.py -Editor` | nível | `loja`, `banco`, `casa` |

## Sons, vozes, árvores, pés

| Quero mudar... | Script | Rodar |
|---|---|---|
| Uma fala (texto, emoção, voz) | `sons/1_vozes.py`: tabela de falas. Apague o `.wav` da fala antes | `sons\ambiente\Scripts\python.exe sons\1_vozes.py pt,en,es`, depois `sons\3_importar.py -Editor` |
| Efeitos (passos, tiros, sirene, vento...) | `sons/2_efeitos.py` | o script e depois `3_importar.py` |
| Volume dos sons | `sons/4_volumes.py -Editor`; volume geral em `jogador.bp`: `SomGeral` | teste `som` com `$env:COM_SOM=1` |
| Árvores, palmeiras, moitas, balanço do vento | `mapa/arvores.py` e `mapa/ue_6_arvores.py -Editor` | |
| Pés no chão e joelho na calçada | `personagens/ue_5_pes.py -Editor` | |
| Poses e animações próprias (agachar, nadar, comer...) | `personagens/ue_4_acoes.py`: `$env:POSES='nome'` | |
| Movimentos do jogador sem arma e com arma (parado, andar, correr, agachar) | `personagens/ue_9_mocap.py -Editor`; velocidades em `roubo/jogador.bp`: `Jogando` (SetMaxWalkSpeed) | teste `movimento` |
| Chuva: brilho, vento, respingo, não molhar embaixo de telhado | `mapa/ue_7_chuva.py -Editor`; quem liga e move: `roubo/mundo.bp`: `Clima`, `Telhado` | teste `chuva` |
| Rodas dos carros do mapa depois de mudar `modelos/pronto/medidas.json` | `cidade/4_rodas.py -Editor` | teste `carro` |
| Som de fundo (rua, gente, restaurante, loja) | `sons/2b_ambientes.py` (rode depois de `2_efeitos.py`) | depois `3_importar.py` |
| Quem usa qual andar, conversa e jeito de parar | `personagens/ue_7_movimentos.py -Editor` | |
| Carros, viaturas e móveis: modelos, cores, colisão | `modelos/1_preparar.py`, `ue_2_importar.py`, `ue_3_materiais.py`, `ue_4_colisao.py -Editor` | |

## Publicar (GitHub e .exe)

| Quero mudar... | Arquivo | Rodar |
|---|---|---|
| Enviar uma atualização para quem joga | `publicar/publicar.py` | `Ferramentas\publicar.ps1 "o que mudou"` |
| Tela "Atualização em andamento" | `publicar/Lancador.cs` | o mesmo comando recompila |
| O que não vai para o repositório | `.gitignore` | |

## GDD, passo a passo

| # | Sistema | Ficha (`Docs/gdd/`) | Situação | O que existe / o que falta |
|---|---|---|---|---|
| 1 | Mundo e mapa | `01_mundo_e_mapa.md` | ✅ | Mapa com nomes, valores e marcação; lojas, banco, museu e casas com interior. Falta minimapa |
| 2 | Dia, noite e chuva | `02_dia_noite_clima.md` | ✅ | Relógio, chuva, vento, lojas que fecham |
| 3 | Modo Roubo, alarme, portas | `03_roubo.md` | ✅ | |
| 4 | Loot e inventário | `04_loot_inventario.md` | ✅ | Mochila em quadrados (Tab), porta-malas e venda |
| 5 | NPCs | `05_npcs.md` | ✅ | |
| 6 | Polícia | `06_policia.md` | 🟡 | Vai ao último lugar em que você foi visto. Não persegue de carro |
| 7 | Receptador e dinheiro | `07_receptador_dinheiro.md` | ✅ | |
| 8 | Prisão, morte, dívidas | `08_prisao_morte_dividas.md` | 🟡 | Prisão, multa, delegacia e reboque. Sem dívida |
| 9 | Fome, sede, energia | `09_sobrevivencia.md` | 🟡 | Comida e água recuperam. Não há fome obrigatória |
| 10 | Empregos | `10_empregos.md` | ⬜ | |
| 11 | Livros de habilidade | `11_livros_habilidade.md` | 🟡 | Só elétrica veicular |
| 12 | Lojas e equipamentos | `12_lojas_equipamentos.md` | ✅ | |
| 13 | Imóveis | `13_propriedades.md` | ✅ | 4 casas com garagem, notebook e bancada |
| 14 | Veículos | `14_veiculos.md` | 🟡 | Dirigir, roubar, vender, explodir, porta-malas |
| 15 | Preços e limites | `15_economia.md` | 🟡 | Preços em `jogador.bp` |
| 16 | Arquitetura sugerida | `16_arquitetura.md` | | Consulta ao criar sistema novo |

## Variáveis úteis
- `BP_Pedestre`: `Estado` (0 anda, 1 parado), `VelBase`, `Fator`, `Sentido`, `Lado`, `AnimAnda`, `AnimPara`, `Interno` (cliente de loja), `Rota`, `Dist`. Componentes `Corpo`, `Capsula`.
- `BP_Carro`: `Vel`, `VelAlvo`, `VelMax`, `Policia`, `Pintura`, `Rota`, `Dist`. Componentes `Carroceria`, `Roda1` a `Roda4`, `Giroflex`.
- Tags no nível: `Local` + tema (`pizza`, `banco`, `museu`...), `Bairro`, `RotaPedestre`, `RotaCarro`, `RotaInterna`.
- Animações em `Pessoas/Animacoes`: `A_m_*` e `A_f_*` (homem e mulher).