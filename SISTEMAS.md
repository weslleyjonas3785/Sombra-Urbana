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
| Textura da touca (pedaço flutuando na frente do rosto = óculos ou fone da cabeça original) | `personagens/ver_touca.py -Editor` acha os soltos (`touca_solto.json`), `6_ladrao_texturas.py` (Python comum) apaga, `ue_6b_touca.py -Editor` traz | `Pessoas/Texturas/T_ladrao_head` | `risco10` |
| Cena do G (abaixar, mochila no chão, balaclava, levantar); a mochila fica sempre nas costas | `jogador.bp`: `Cena`, `PassoCena`, `PoeMochila`; poses `vira_bandido`, `desvira` em `personagens/ue_4_acoes.py` | `BP_Ladrao` | `mochila` |
| Roda de itens (segurar Tab usa, tocar abre a mochila; arrastar para os números 1 a 6) | `jogador.bp`: `RodaItens`, `Setor`, `UsaRoda`, `PoeRoda`, `SoltaRoda`, `EncheRoda` (casas em `Rd`); tela em `hud.bp`: `RodaIt`, `Inventario`; desenho em `roubo/roda.py`, traz com `roubo/3h_roda.py -Editor` | `BP_Ladrao`, `BP_MapaHUD` | `roda7` |
| Placa de colete (produto 35) | `jogador.bp`: `UsaRoda`, `Conclui` (17), `PPreco` | `BP_Ladrao` | `roda7` |
| Armas: tiro, dano, recarga, troca | `jogador.bp`: `Atira`, `Acertou`, `Recarrega`, `TrocaArma` | `BP_Ladrao` | `tiro` |
| Recarga da escopeta, cartucho por cartucho | movimentos e tempos em `personagens/ue_19_escopeta.py -Editor`; `jogador.bp`: `Cartuchos`; sons `recarga_cartucho`, `recarga_bomba` em `sons/2_efeitos.py` | `U_escopeta_*` em `Roubo/Anim/V6` | `escopeta11` |
| Encaixe da arma na mão | `roubo/1_encaixes.py`, `1b_pose_arma.py` | assets em `Roubo/` | `menu` |
| Apontar, render, mandar deitar (F) | `jogador.bp`: `Aponta`, `TodosNoChao` | `BP_Ladrao` | `loja` |
| Roda de respostas à polícia (segurar Q), prisão, multa | `jogador.bp`: `Roda`, `Responde`, `Ajoelha`, `Algemar`, `Prisao` | `BP_Ladrao` | `policia` |
| Vida, estamina, cair no "limbo" | `jogador.bp`: `Ferir`, `Limbo` | `BP_Ladrao` | `nado` |
| Nadar e se afogar | `jogador.bp`: `Agua`, `AguaEm` | `BP_Ladrao` | `nado` |
| Agachar (C), barulho, orelha | `jogador.bp`: `Agacha`, `Furtivo`, `AchaOuvinte`, `Escutado`; quem ouve em `pessoa.bp`: `Ouve`, `Estranha` | `BP_Ladrao`, `BP_Pedestre` | `furtivo` |
| Agachado sem arma (animação que o usuário mandou) | `personagens/fab_do_usuario/andar_agachado.fbx`, `personagens/ue_17_monta6.py` (`agachado`) | `Roubo/Anim/V6/A6_agacha*` | `passos6` |
| Quanto rende roubar quieto ou ser ouvido | `jogador.bp`: `Saque` | `BP_Ladrao` | `furtivo` |
| Espaços da mochila (15, 25, 45), quanto e em que forma cada coisa ocupa (4 = 2x2, 3 = 3x1, 2 = 2x1) | `jogador.bp`: `EspNome`, `EspTam`, `Arruma`, `TemLugar`, `Guarda`, `Conta`; tela em `hud.bp`: `Itens`, `Espacos` | `BP_Ladrao`, `BP_MapaHUD` | `itens7` |
| Foto de cada coisa na mochila | ordem em `hud.bp`: `FoNome`; `roubo/3j_fotos.py -Editor -Video` (modelo e ângulo; `$env:SO` só alguns), depois `roubo/fotos.py <pasta Saved/fotos_itens>` e `roubo/3h_roda.py -Editor` | `Roubo/Fx/T_Fotos` | `itens7` |
| Receptadores (2 em cada ilha, cada um na sua casa, longe das lojas; lugares em `roubo/receptadores.json`), balconista que vigia a porta de dentro, vaga da concessionária | `roubo/3i_extras.py -Editor` (depois de `3_becos.py` e `3_povoar.py`) | nível, pasta `Receptadores` | `recept13`, `recept7`, `balcao7` |
| Lojas de departamentos, lotéricas, imobiliária e desmanches novos (lugar) | `roubo/3k_lojas.py`: `NOVOS` (grava em `mapa/layout.json`); depois `3_povoar`, `3_becos`, `3p`, `3b`, `3c`, `3d`, `3e`, `3f`, `3i` | nível | `loja8`, `desm8` |
| Produtos, preços e o que cada loja vende (20 = departamentos, 21 = internet, mais caro) | `jogador.bp`: `PNome`, `PPreco`, `LjP`, `Extras`, `Preco`, `Paga` (internet = conta do banco; lojas = dinheiro vivo) | `BP_Ladrao` | `loja8` |
| Sacar e depositar: limites, horário, contagem, atendente | `jogador.bp`: `AbreBanco`, `BcLim`, `BcFaz`, `BcTudo`, `Dias`; tela em `hud.bp`: `Caixa`, `Contagem` | `BP_Ladrao`, `BP_MapaHUD` | `banco8` |
| Internet com 3 abas, entrega com campainha | `jogador.bp`: `PoeAba`, `NetClica`, `NetPede`, `AbreCaixa`; tela em `hud.bp`: `Net` | `BP_Ladrao`, `BP_MapaHUD` | `casa8` |
| Falas: quem está escondido (loja fechada) não fala; conversa só de dupla visível, sem parede no meio; som de fundo das lojas sem vozes | `pessoa.bp`: `Fala`, `Papo`, `Sumir`; `sons/2b_ambientes.py` | `BP_Pedestre`, `Roubo/Sons/amb_*` | `falas13` |
| Tela do receptador: escolher e VENDER, ou vender tudo da mochila (porta-malas não entra) | `hud.bp`: `Recept`, `Peca`; `jogador.bp`: `FazCompra` loja 3, `VendeSel`, `VendeTudo`, `SomaSel`; desenho: `roubo/recept_tela.py` + `3h_roda.py` | `BP_MapaHUD`, `Roubo/Fx/T_Recept` | `vende13` |
| Pendrive: computador de loja ou banco e notebook do receptador | `jogador.bp`: `Conclui` (18, 19), `DadosPen`, `PassaDados`; lugares em `roubo/3_becos.py` (`Computador`) e `3i_extras.py` | `BP_Ladrao`, nível | `pen8` |
| Bancada, armário e baú: escolher local, guardar, recolher | `jogador.bp`: `Posiciona`, `Fantasma`, `CriaMovel`, `AbreMovel`, `PassaP`, `VoltaP`, `RecolheMovel`; modelos em `roubo/0_modelos.py` | `BP_Ladrao` | `casa8` |
| Fabricar gazua e broca gigante | `jogador.bp`: `FazCompra` (18), `TenhoT`, `GastaT` | `BP_Ladrao` | `casa8` |
| Tela das lojas (lista, foto grande, Comprar, caixa das munições) | `hud.bp`: `LojaT`; linhas e textos: `jogador.bp`: `MontaLoja`, `LinhaL`, `LinhaP`, `PCur`, `PDesA`, `PDesB`; fotos: `roubo/3q_fotos_loja.py -Editor -Video`, `roubo/loja_tela.py`, `3h_roda.py` | `BP_MapaHUD`, `Roubo/Fx/T_LojaFotos` | `menu14` |
| Policiais abrem a porta e saem da viatura (os da direita usam a animação espelhada) | `policial.bp`: `Desce`, `PassoSai`, `FimSai`; `viatura.bp`: `Desembarca`, `Sai` | `BP_Policial`, `BP_Carro` | `sai15` |
| Cerco da polícia | Motorista e quem senta atrás dele ficam atrás da viatura apontando (`policial.bp`: `Cobre`, `PoeAbrigo`, `Abriga`); os outros avançam. Teste `prende15` |
| Prisão | Rendido: todos apontam menos quem algema (`Cerca`). Algemado: quem algemou conduz, abre a porta de trás, espera sentar e fecha (`Conduz`, `Gesto`; `jogador.bp`: `AbreP`); os outros se afastam (`Afasta`); o preso entra (`ComecaPreso`, `EntraPreso`, animação `A_m_entra_algemado`, feita com POSES=preso_carro em `personagens/ue_4_acoes.py`) |
| Porta do cofre | Espelhada, abre 90° para a direita e para a 12 cm da parede: `roubo/3m_cofre.py` e `roubo/3q_cofre_porta.py`. Teste `cofre15` |
| Capuz | `SKM_Touca`, só a cabeça: `personagens/6b_touca.py`. Teste `mascara15` |
| Assento dos carros | Altura do estofado em `BANCO` de `cidade/5_bancos.py`; o motorista só aparece já sentado (`viatura.bp`: `QuadroM`) |
| Broca gigante | Só a ponta gira: `modelos/9_broca.py` separa, `roubo/0b_broca.py` importa, `coisa.bp` (`Fura`, `Mexe`) anima; som `broca_loop`. Teste `broca15` |
| Portas das viaturas | `modelos/5_portas.py` (LINHA pol_*), sem porta-malas; depois `ue_5_portas.py` e `cidade/6_portas.py` |
| Letreiro PROCURADO piscando no alto da tela | `hud.bp`: `Letreiro`, `Faixa`; desenho: `roubo/procurado.py`, `3h_roda.py` | `BP_MapaHUD`, `Roubo/Fx/T_Procurado` | `roupa15` |
| Assaltar civil com E (sem precisar de arma): por trás ele não liga, de frente liga e descreve a roupa | `jogador.bp`: `Procura`, `Assalta`, `PassoAssalto`; `pessoa.bp`: `DaParaAssaltar`, `Rouba`; fala `voz_jogador_passa` | `BP_Ladrao`, `BP_Pedestre` | `assalta15` |
| Polícia conhece a roupa (`RoupaVista`) até trocar a camisa e a calça na loja 8 (sapato não conta); preso ou no hospital zera | `pessoa.bp`: `Reparou`, `Reconhece`; `viatura.bp`: `Vigia`; `jogador.bp`: `TrocaRoupa` (`TrocouCam`, `TrocouCal`), `PoeTouca` | `BP_Ladrao`, `BP_Pedestre`, `BP_Carro` | `roupa15` |
| Roupas do jogador em peças: camisas (produtos 56 a 61), calças (62 a 67), sapatos (68 a 71); `RoupaK` = camisa × 24 + calça × 4 + sapato | texturas: `personagens/20_roupas.py`, `ue_20_roupas.py -Editor`; material `M_Roupa`; lista `Roupas` em `roubo/2_blueprints.py`; abas da loja: `hud.bp` `Abas8`, `jogador.bp` `Prat`, `PoeAba8` | `Pessoas/Materiais/MI_roupa_*` | `roupa15`, `carro15` |
| Pacotes de munição: 60 balas (pistola, fuzil), 30 cartuchos | `jogador.bp`: `Pacote` | `BP_Ladrao` | `menu14` |
| Música de adrenalina do modo roubo | `jogador.bp`: `Musica`, `SomAdr`; arquivo: `sons/2c_musica.py`, `3_importar.py`, `4_volumes.py` | `BP_Ladrao`, `Sons/musica_adrenalina_loop` | `musica14` |
| Porta proibida de cara limpa: atendente manda sair; no banco o segurança manda voltar, aponta a arma e manda ajoelhar | `jogador.bp`: `Barra2`, `Proibe`, `Proibido` (tempos); `pessoa.bp`: `Manda`, `ViraPolicial`; `policial.bp`: `Ordena`; porta do banco: `roubo/3d_banco.py` | `BP_Ladrao`, `BP_Pedestre`, `BP_Policial` | `portas14`, `portas14b` |
| Balconista barra a porta de dentro e liga para a polícia | `jogador.bp`: `Barrado`; `pessoa.bp`: `Barra` | `BP_Ladrao`, `BP_Pedestre` | `balcao7` |
| Olho em cima de quem vê o modo roubo (branco → vermelho = celular) | `pessoa.bp`: `Avista` (tempo e distância); desenho em `hud.bp`: `OlhoDe`; ícone `roubo/icone_olho.png` | `BP_Pedestre`, `BP_MapaHUD` | `olho9` |
| Quantas viaturas e policiais vêm conforme a arma, frase ao 190, só uma pessoa liga | `jogador.bp`: `ChamaCom`, `MandaViatura`, `Perseguicao` (`Calibre`, `Frota`); `pessoa.bp`: `Ouve`, `Conta190` | `BP_Ladrao`, `BP_Pedestre` | `calibre9` |
| Vaga de cada viatura no local (não entram uma na outra) | `viatura.bp`: `AchaVaga`, `Ocupa`, `Atender` | `BP_Carro` | `vaga9` |
| Rendição: policiais abaixam a arma e abrem caminho, preso anda até a viatura | `policial.bp`: `Baixa`, `Afasta`, `Porta`; `jogador.bp`: `EscolhePol`, `Prisao` | `BP_Policial`, `BP_Ladrao` | `vaga9`, `policia` |
| Pulo no Espaço (agachado usa a animação do usuário) | `jogador.bp`: `Pula`; `personagens/fab_do_usuario/pular.fbx`, `ue_17_monta6.py` (`pulo`, `PARTE=p`); altura: `jump_z_velocity` em `roubo/2_blueprints.py` | `Roubo/Anim/V6/A6_pula`, `A6_pousa` | `pulo10` |
| Porta de aço das lojas à noite (não abre pela rua) | `mundo.bp`: `Confere`; `coisa.bp`: `PorFora`; `jogador.bp`: `Procura` (`LojaF`) | `BP_Mundo`, `BP_Coisa` | `noite10` |
| Nuvens que fecham o céu antes da chuva | `mundo.bp`: `Clima` (`Nublado`); `mapa/ue_8_ceu.py` | `BP_Mundo`, `M_Nuvens`, `MPC_Mundo` | `nuvem10` |
| Quantidade de pessoas de dia; à noite só guardas na rua | `cidade/3_povoar.py`: `N_*`, `Coruja`; no mapa pronto: `roubo/3l_gente.py`; quem some: `pessoa.bp`: `EventTick`, `Vigia` | mapa `Ilhas`, `BP_Pedestre` | `noite9` |
| Vozes gravadas (humanas) | texto: `sons/1_vozes.py` (`F`, `FRASES`); atuação e gravação: `sons/1b_vozes_humanas.py`; importar: `sons/3_importar.py` | `Roubo/Sons` | `ligacao`, `frases` |
| Viatura desconfia: giroflex e sirene antes de perseguir | `viatura.bp`: `Vigia`, `ApagaAlerta` | `BP_Carro` | `sirene7` |
| Bala não passa por parede, muro, árvore, pedra | `jogador.bp`: `Atira`; `policial.bp`: `Atira`; `testes/solidos.py -Editor` lista o que não tem colisão | `BP_Ladrao`, `BP_Policial` | `tiros7` |
| Pedestre não entra em outro | `pessoa.bp`: `VeJunto`, `Passo`, `Recicla` | `BP_Pedestre` | `gente7` |
| Dinheiro em maços de até 260 mil na mochila (saldo só aparece no notebook) | `jogador.bp`: `Macos`, `Conta`, `Guarda`; tela em `hud.bp`: `Inventario`, `Loja` | `BP_Ladrao`, `BP_MapaHUD` | `dinheiro` |
| Onde ficam os caixas eletrônicos e as registradoras, modelos, quanto rendem | `roubo/3b_caixas.py -Editor` | nível, pasta `Caixas` | `dinheiro` |
| Porta-malas: E atrás do carro, clique passa a coisa (60 espaços) | `jogador.bp`: `AchaCarro` (posição), `UsaBau`, `Passa`, `NoBau`; tela em `hud.bp`: `Bau`, `Espacos` | `BP_Ladrao`, `BP_MapaHUD` | `condominio` |
| Tampa do porta-malas (levanta; caçamba baixa; van abre as duas portas) | contorno em `modelos/5_portas.py`: `MALA` (ver: `5_portas_ver.py saida.png 0 <carros> t`), depois `ue_5_portas.py` e `cidade/6_portas.py`; `viatura.bp`: `Mala`, `MexePortas`; espera e fechar em `jogador.bp`: `MalaT`, `FechaMala` | `SM_<carro>_porta_M` ou `VE`/`VD` | `mala11` (`$env:SO_CARRO`) |
| Carro apreendido: polícia viu mexendo nele, ou morreu dentro. Comprado vai ao reboque; roubado volta ao dono; o que havia dentro some | `jogador.bp`: `MarcaCarro` (viram), `VeCarro` (largado longe), `Confisca` (leva; `Levou` 1 reboque, 2 dono), `PagaConta`, `Retira`; revista em `Algemar` e `policial.bp`: `RevistaBau`; texto em `hud.bp` | `BP_Ladrao`, `BP_Policial` | `apreende11` (`$env:CASO` preso, morto, roubado, naovisto, largado, despista), `reboque` |
| Delegacia e serviço de reboque (lugar, prédios, vagas) | `roubo/3_becos.py`: `DELEGACIA`, `patio()`, `delegacia()` | nível, pasta `Becos/Delegacia` | `reboque` |
| O que se perde ao morrer ou ser preso | `jogador.bp`: `Solta` | `BP_Ladrao` | `condominio`, `policia` |
| Condomínio (lugar, muro, casas) | `roubo/3_becos.py`: `SITIO`, `condominio()`; móveis e objetos das casas em `casa()` | nível, pasta `Becos/Condominio` | `condominio` |
| Moitas de esconder | regra em `jogador.bp`: `AchaMoita`; lugares em `roubo/3_becos.py` | `BP_Ladrao` | `furtivo` |
| Preços, lista e nomes dos produtos | `jogador.bp`: `PNome`, `PPreco`, `LojaIni`, `LojaFim` | `BP_Ladrao` | `casa` |
| Lojas, notebook, bancada, entrega na porta | `jogador.bp`: `MontaMenu`, `Compra`, `FazCompra`, `Entrega`, `PegaCaixa` | `BP_Ladrao` | `casa` |
| Salvar e continuar | `jogador.bp`: `SalvaJogo`, `CarregaJogo`; dados em `progresso.bp` | `BP_Ladrao` | `casa` |
| Efeito de bandagem, kit médico, comida e água | `jogador.bp`: `UsaRoda`, `Consome` | `BP_Ladrao` | `casa` |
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
| Revista (bolso da vítima, cofre, armário): quadrados com a foto de cada coisa, Shift + clique | `hud.bp`: `Loja`, `Achado`; `jogador.bp`: `Clica` (4), `PegaDoBolso`, `PegaTudo` | `BP_Ladrao` | `seguranca` |
| Câmera de segurança: alcance, tempo, alarme, tiro | `jogador.bp`: `Cameras`, `OlhaCam`; `coisa.bp`: `Gira`, `Quebra`; círculo em `hud.bp`: `Olho`; lugares em `roubo/3_becos.py`: `camera(` | `BP_Ladrao`, `BP_Coisa`, `BP_MapaHUD` | `seguranca` |
| Quem está de mãos ao alto se encolhe ao ouvir tiro | `pessoa.bp`: `Age` (2) | `BP_Pedestre` | `seguranca` |
| Símbolos do mapa (desmanche, condomínio) | desenho em `roubo/icones.py`; uso em `hud.bp`: `Lugares` | `BP_MapaHUD` | `menu` |
| Tela inicial (segue a hora e a chuva do jogo salvo), pausa, ajustes | `hud.bp`: `Inicio`, `Botao`; hora em `jogador.bp`: `HoraMenu`; cena animada em `menu/ue_2_menu.py` (`CENA`) | `BP_MapaHUD`, `BP_Ladrao` | `horas` |
| Mapa (M), nomes, valores, marcação | `hud.bp`: `Mapa`, `Lugares` | `BP_MapaHUD` | `menu` |
| Barras, avisos, orelha, vida | `hud.bp`: `Jogo`, `Orelha`, `VidaDe`, `Caixinha` | `BP_MapaHUD` | `furtivo` |
| Textos em inglês e espanhol | `roubo/idiomas.py` | `BP_MapaHUD` | `menu` |
| Fundos das lojas: corredor, salas, objetos nas mesas e caixas | paredes e móveis: `roubo/3_becos.py`: `anexo()`; objetos: `solta(` | nível, pasta `Becos` | `loja` |
| Interior das lojas: um ambiente por tipo (gôndolas, geladeiras, mesas, vitrines, cores, luzes) | `roubo/3p_lojas.py -Editor` (depois de `3_becos.py`, antes de `3b_caixas.py`): `TEMA` diz qual função monta cada tipo, `CASCA` as cores, `casca()` piso/paredes/forro. Peças: `modelos/ue_8_lojas.py` | nível, pasta `Interiores`; `/Game/Lojas` | `lojas14` |
| Porta de aço dos fundos, caixa de alarme com teclado, sirene, câmeras presas no teto | modelos: `modelos/1b_seguranca.py` + `roubo/0b_protecao.py -Editor`; lugares: `roubo/3_becos.py`: `protege()`, `camera()`, `alarme()` | `Roubo/Modelos`, nível | `loja`, `alarme14` |
| Desligar o alarme apaga também as câmeras (no banco, o computador certo) | `coisa.bp`: `Cala`, `CalaSe`; `jogador.bp`: `Conclui`; `assalto.bp`: `Computador`; a ligação câmera-caixa sai de `3_becos.py` | `BP_Coisa` | `alarme14` |
| Banco: porta dos funcionários, antessala, cofre gigante, mesa de dinheiro | `roubo/3_becos.py`: `anexo_banco`, `cofre_banco`; porta que gira em `coisa.bp` (Tipo 6) | nível, `BP_Coisa` | `banco` |
| Hospital: recepção até o balcão, dívida, bandagem e kit médico | `mapa/malha.py`: `hospital`, `dentro_hospital`; `roubo/3n_hospital.py -Editor`; `jogador.bp`: loja 26 em `MontaLoja`/`FazCompra`, `Divida`, `Solta` | pasta `Hospital` do mapa, `Mapa/Modelos/SM_hospital` | `hospital11` |
| Preso para ao chegar na viatura | `jogador.bp`: `Prisao` (fase 3), `PresoAnda`, `PresoT`; animação: `personagens/ue_4_acoes.py` com `$env:POSES='algema'` | `A_m_algemado_para` | `preso11` |
| Parede do cofre (furo redondo do tamanho da porta, sem brechas) | `mapa/malha.py`: `parede_redonda`, `dentro_banco`; refaz só o banco com `roubo/3m_cofre.py -Editor` | `Mapa/Modelos/SM_banco` | `frestas10`, `vao10` |
| Objetos encostados na mesa ou prateleira (rode sempre depois de mudar objetos) | `roubo/3c_assenta.py -Editor` | nível | `loja` |
| Alarme fechado ou aberto; aviso "só no modo roubo" | `coisa.bp`: `CaixaAlarme`; `jogador.bp`: `SoNoRoubo`, `Procura`, `AchaCarro` | `BP_Coisa`, `BP_Ladrao` | `loja` |
| Assalto ao banco: alarme, 2 minutos, reféns, busca da polícia | `roubo/assalto.bp`: `Conta` (tempos), `Rende`, `Morreu`, `Pula`; ações do jogador em `jogador.bp`: `Aborda`, `PortaBanco`, `Cerco` | `BP_Assalto`, `BP_Ladrao` | `assalto` |
| Segurança, funcionários, computadores e corredor do banco | `roubo/3d_banco.py -Editor` (depois de `3_povoar.py` e `3_becos.py`) | nível, pasta `Assalto` | `assalto` |
| Fome e sede (quanto gastam), comidas e bebidas da lanchonete | `jogador.bp`: `Vitais`, `Come`, `Extras`, `PNome`, `PPreco` | `BP_Ladrao` | `tela` |
| Colete leve, médio e pesado (1, 2, 3 barras) | `jogador.bp`: `Ganha`, `Ferir`, `PoeColete`; barras em `hud.bp`: `Corpo` | `BP_Ladrao`, `BP_MapaHUD` | `tela` |
| Lanches nas mesas e na mão, cores das barras da tela | `roubo/3e_lanches.py -Editor` (`CORES`, `junta`); mão em `roubo/pega.json` + `pega.py` | `Roubo/Modelos`, `Roubo/Fx/MI_barra_*`, nível pasta `Lanches` | `tela` |
| Mira que abre ao andar e atirar | `jogador.bp`: `MiraArma`, `Atira` (`Espalha`); tela em `hud.bp`: `Jogo` | `BP_Ladrao`, `BP_MapaHUD` | `tiro` |
| Minimapa e barras de vida, estamina, sede e fome | `hud.bp`: `Mini`, `Ponto`, `Corpo`, `Barra4`; ícones em `roubo/icones.py` | `BP_MapaHUD` | `tela` |
| Braço e mão esquerda na arma (onde segura, cotovelo, dedos) | `personagens/ue_14_maos_arma.py -Editor` (`PEGA`); depois `testes\jogar.ps1 braco_mede` e rode de novo com `$env:MEDIDA=1`; por fim `ue_19_escopeta.py` | `Roubo/Anim/A_mira_*`, `ABP_TP_*` | `braco11`, `mao` |
| Mira para cima e para baixo sem soltar a mão da arma | `personagens/ue_18_mira_cima.py -Editor` (`FR` = parte do giro de cada osso); rode sempre depois de `ue_14_maos_arma.py` | `Roubo/Anim/*_AO_CU_RB`, `*_AO_CD_RB`, `ABP_TP_*` (`PitchN`) | `cima10` |
| Tronco firme com arma; andar de lado e de costas sem virar a arma | `personagens/ue_12_mira.py -Editor`; `jogador.bp`: `Jogando` (`Firme`, `VelQ`, `Inclina`) | `BP_Ladrao` | `firme`, `pes` |
| Policial aponta a arma para o jogador | `policial.bp`: `MiraPol` | `BP_Policial` | `punho` |
| Algemar (até 1,5 m, com E, gasta uma algema) | `jogador.bp`: `Procura`, `Aborda`, `Conclui` (15); `pessoa.bp`: `Algema`; modelo: `personagens/ue_13_algemas.py -Editor` | `BP_Ladrao`, `BP_Pedestre` | `algemar` |
| Não sair do modo roubo com a polícia atrás | `jogador.bp`: `Jogando` ("com a policia atras") | `BP_Ladrao` | `trava` |
| Celular na mão de quem liga para a polícia | `roubo/3g_fone.py` (Python comum: posição) e `2_blueprints.py`; `pessoa.bp`: `PoeFone`, `LargaTelefone` | `BP_Pedestre` | `fone`, `ligacao` |
| Onde a partida nova começa (dentro da casa inicial, que já é do jogador) | `roubo/3f_inicio.py -Editor` (`DENTRO`); `jogador.bp`: `Clica` | nível, `BP_Ladrao` | `inicio` |
| O que o personagem novo tem (sem casa, 2 hambúrgueres, 3 refrigerantes, R$ 1.000) | `jogador.bp`: `Clica`, tela 0, caso 1; `Casas` | `BP_Ladrao` | `comeco7` |
| ESC (ou P): menu com configurações; ESC volta em todas as telas | `jogador.bp`: linha `teclas`, `EventTick` (`aEsc`), `MontaMenu` | `BP_Ladrao` | `v5` |
| Voltar no mesmo lugar, com o carro que estava usando | `jogador.bp`: `CarroComigo`, `VoltaCarro`, `SalvaJogo`, `CarregaJogo`; `progresso.bp` | `BP_Ladrao`, `BP_Progresso` | `volta` |
| Jogador sentado dirigindo, mãos girando o volante | pose: `$env:POSES='volante'` em `personagens/ue_4_acoes.py`; `viatura.bp`: `Pega`, `Dirige` | `BP_Carro` | `volante`, `cabecas` |
| Música da tela inicial | `sons/2c_musica.py`, depois `3_importar.py` (`$env:SO='musica'`) e `4_volumes.py` (volume); quem toca: `jogador.bp`: `MudaTela` | `Sons/musica_menu_loop` | `horas` |
| Carros na tela inicial (tirados a pedido) | fotos e trajeto em `menu/3a_fotos.py` e `menu/3_carros.py`, fora de uso | | |
| Cano da arma no alvo ao mirar | `jogador.bp`: `MiraArma`; giro e punho de cada arma: `YAW` em `roubo/2_blueprints.py` | `BP_Ladrao` | `pernas` |
| Mochilas (3 tamanhos), colete e guarda-chuvas: modelos | `personagens/ue_11_objetos.py -Editor` | `Roubo/Modelos` | `tela`, `chuvas` |
| Quem abre guarda-chuva | `pessoa.bp`: `MexeGC`, `AbreGC`; pose: `$env:POSES='guarda'` em `personagens/ue_4_acoes.py` | `BP_Pedestre` | `chuvas` |
| Céu: nuvens e estrelas | `mapa/ue_8_ceu.py -Editor` (`BASE`) | `Roubo/Fx/M_Nuvens` | `chuvas` |
| Altura de quem está sentado nos carros | `cidade/5_tetos.py` (Python comum) e `cidade/5_bancos.py -Editor` (`FOLGA`): grava `PosM`, `PosC`, `PosJ`, `Quadril` em cada carro, e `viatura.bp` aplica ao começar | nível | `cabeca10`, `carro` |
| Portas dos carros (abrem ao entrar e sair; 4 portas, menos picape78 e van) | contorno em `modelos/5_portas.py`: `LINHA` (Python comum; ver com `5_portas_ver.py saida.png`), depois `modelos/ue_5_portas.py -Editor` e `cidade/6_portas.py -Editor` (rodar de novo depois de `3_povoar.py`); `viatura.bp`: `Porta`, `MexePortas`, `MontaPortas`; hora de abrir e fechar em `jogador.bp`: `PassoCarro`, `CenaSair`, `EntraCarro` | `Modelos/<carro>/SM_<carro>_aberto`, `_porta_FE/FD/TE/TD` | `portas11` (`$env:SO_CARRO` so alguns) |
| Batida forte machuca e mata quem dirige | `viatura.bp`: `Pancada`; morte sentado em `jogador.bp`: `FerirPor` motivo 7 | `BP_Carro`, `BP_Ladrao` | `batida11` |
| Tiro no pneu fura e destrói (só o aro; carro arria, puxa e fica lento) | roda destruída em `modelos/ue_6_aros.py`, depois `cidade/6_portas.py`; `viatura.bp`: `PneuTiro`, `Fura`, `PoePneus`; mira em `jogador.bp`: `AchaPneu`; som `pneu_fura` | `SM_<carro>_aro` | `furos11` |
| Quantos tiros o carro aguenta | `jogador.bp`: `DanoCarro` (por arma, vida 100) | `BP_Ladrao` | `tirocarro11` |
| Pneus retos; so os da frente viram | `viatura.bp`: `GiraRodas` (angulo sempre do zero), `Dobrado` em `Dirige` (jogador) e `Move` (transito) | `BP_Carro` | `pneus11` |
| Pneu furado andando: mais lento, puxa para o lado do pneu que falta, faíscas (jogador e trânsito) | `viatura.bp`: `Fura`, `PoePneus` (`Puxa`), `Faiscas`, `Move` (desvio) | `BP_Carro`, `SM_fagulha` | `estrago11` |
| Carro mostra o estrago (amassado, risco, vidro trincado, fuligem) conforme `VidaC` | materiais em `modelos/ue_7_estrago.py -Editor` (rode depois de `ue_3_materiais`); `viatura.bp`: `Estrago`, `Batidos`, `Dados` | `M_ModeloBatido`, `M_ModeloVidroBatido` | `estrago11` |
| Pular do carro andando (mais de 9 km/h): pula, rola, levanta; dano pela velocidade; o carro segue sozinho | `jogador.bp`: `PulaCarro`, `QuedaF`; `viatura.bp`: `Solta`, `Solto`; movimento em `personagens/ue_17_monta6.py` (`PULA`, `PARTE=f`) | `A6_pula_carro` | `pula11` |
| Menos de 30 de vida: manca e não corre até a bandagem (+20) ou o kit (+60) | `jogador.bp`: `Manco` em `EventTick`, `PoeAnim`, `Conclui` (10 e 14); movimento em `ue_17_monta6.py`: `parte_f` (`PARTE=f`, depois `PARTE=c`) | `ABP_Ferido_RB`, `BS_Ferido_RB` | `ferido11` |
| Seta de GPS no mapa e no minimapa | `hud.bp`: `Seta`; desenho em `roubo/seta.py`, traz com `roubo/3h_roda.py -Editor` | `T_Seta` | `pula11` |
| Resolução, nitidez e cores | resolução por qualidade: `jogador.bp`: `AplicaAjustes`; nitidez e texturas: `Config/DefaultEngine.ini` (`SystemSettings`); cores: `mapa/ue_9_imagem.py -Editor` (rode depois de `ue_4_nivel.py`) | mapa `Ilhas` | `imagem11` |
| Entrar e sair do carro (animações do usuário) | `jogador.bp`: `CenaEntrar`, `CenaSair`, `PassoCarro`, `FimCenaCarro`; `EntraCarro`/`SaiCarro` são os instantâneos (prisão, morte, venda, explosão); `personagens/fab_do_usuario/entrar_carro.fbx`, `sair_carro.fbx` (`ue_16_mov6.py`) | `Roubo/Anim/V6/U_entrar_carro`, `U_sair_carro` | `entrar10` |
| Vozes naturais (nunca mudar o tom da gravação pronta: fica robótico) | `sons/1_vozes.py` (`TIMBRE` muda só a voz de referência); `sons/2_nitidez.py` só limpa o grave e iguala a altura | `Sons` | `ligacao` |
| Vozes mais altas, ouvidas de mais longe, e cidade mais baixa quando alguém fala | `sons/4_volumes.py` (`voz_`), `sons/3_importar.py` (`ALCANCE`; `$env:SO='NADA'` muda só o alcance), `jogador.bp`: `Vitais` (`Abafa`); `sons/5_clareza.py` mede a clareza com o Whisper | `Sons`, `BP_Ladrao` | `v5` |
| Becos, portas dos fundos, casas, cofre do banco, moitas, desmanche | `roubo/3_becos.py -Editor` | nível | `loja`, `banco`, `casa` |
| Cabelo sem passar do teto do carro (V15) | `cidade/5_tetos.py` (altura do teto) e `cidade/5c_cabelos.py` (altura do cabelo, `modelos/pronto/cabelos.json`), depois `cidade/5_bancos.py` | nível | `cabeca10`, `carros16` |
| Refeito o `BP_Carro` (viatura.bp)? | rode de novo `cidade/5_bancos.py`, `6_portas.py` e `8_semaforos.py`, senão perde banco, portas e sinais | nível | `carros16` |
| Área vermelha fixa e despistar | `jogador.bp`: `AreaC`, `AreaR`, `NaArea`, `Perseguicao`, `Despistou` | `BP_Ladrao` | `area16` |
| Escondido com a polícia vendo: ordem só na frente da lixeira, armas apontadas, puxam em 7 s | `jogador.bp`: `VeEsconde`, `ArrancaEsc`; `policial.bp`: `TiraEsc`, `Aponta` | `BP_Policial` | `esconde16` |
| Preso: algema, todos baixam a arma, escurece direto (sem ir à viatura) | `jogador.bp`: `Prisao` (`:2`); `policial.bp`: `Pensa`, `Cerca` | `BP_Ladrao` | `esconde16`, `apreende11` |
| Sangue, bala que se vê e gemido | `jogador.bp`: `Sangra`, `Tracante`; `sangue.bp`, `bala.bp`; modelos em `roubo/0c_sangue.py` | `BP_Sangue`, `BP_Bala` | `tiro16`, `sangue16` |
| Som do motor do jogador | `viatura.bp`: `MexeMotor`; `sons/4_volumes.py` | `Sons/motor_jog_loop` | `tiro16` (`$env:COM_SOM='1'`) |
| Dinheiro, ouro e joias do cofre do banco; tamanho dos notebooks | `roubo/3_becos.py`; só reencher: `roubo/3t_cofre_rico.py -Editor` | nível | `ouro16` |
| Receptador compra 3 barras de ouro por dia | `jogador.bp`: `PodeSel`, `VendeSel` (`OuroQ`, `OuroN`) | `BP_Ladrao` | `vende16` |
| Carrinho no mapa onde ele deixou o carro | `jogador.bp`: `CarroFora`; `hud.bp`: `CarroMapa`; desenho `roubo/carrinho.py` | `T_Carrinho` | `area16` |
| Loja assaltada reconhece camisa ou calça | `jogador.bp`: `AnotaLoja`, `VeLojaRec`; `pessoa.bp`: `LembraLoja` | `BP_Ladrao` | `loja16` |
| Mochila, 6 espaços fixos, arrastar para fora | `jogador.bp`: `Cabe`, `Rd`, `SoltaRoda`, `LargaGr`, `PegaLarg`; `hud.bp`: `Inventario`, `CaixaSlot` | `BP_Ladrao`, `BP_MapaHUD` | `mochila17` |
| Preços, comida, caixa por hora | `jogador.bp`: `PPreco`, `Come`; `coisa.bp`: `ValeHora` | `BP_Ladrao`, `BP_Coisa` | `precos17` |
| Sucata e receitas da bancada | `jogador.bp`: `SucataCofre`, `BcNome` | `BP_Ladrao` | `sucata17` |
| Missões do dia e reputação | `jogador.bp`: `CtSoma`, `CtPaga`, `RepMais` | `BP_Ladrao`, `BP_Progresso` | `missoes17` |
| Furto por trás (segurar X) e reação da vítima | `jogador.bp`: `AchaFurto`, `FurtoVai`; `pessoa.bp`: `Flagra`, `GritaLiga` | `BP_Ladrao`, `BP_Pedestre` | `furto17b`, `flagra17b` |
| Guarda de rua com e sem arma | `pessoa.bp`: `SemArma`, `Acode`; `jogador.bp`: `FurtaArma` | idem | `guarda17b`, `semarma17b` |
| Policiais voltam para a viatura e vão embora | `policial.bp`: `VaiEmbora`, `PassoEnt`; `viatura.bp`: `Tripula`, `Parte` | `BP_Policial`, `BP_Carro` | `volta17c` |
| Tempo de cada ferramenta | `jogador.bp`: comentário "ferramentas que abrem", `MelhorFerr`, `DicaFerr` | `BP_Ladrao` | `ferramentas18b` |
| Banco 8h às 19h, porta grande | `roubo/3d_banco.py`; `coisa.bp`: `AbreH`, `Levanta` | nível | `banco18` |
| Lotérica: funcionário abre, fila | `cidade/3_povoar.py` (`LOTERICA`), `roubo/3p_lojas.py` (`t_loterica`); `pessoa.bp`: `AbrePorta` | nível | `loterica18` |
| Sala do cofre da lotérica (dinheiro só no cofre) | `roubo/3s_sala.py`, depois de 3_becos, 3_povoar, 3p e 3b | nível | `sala18b` |
| Civis deitam ao render o segurança | `pessoa.bp`: `Ameaca`, `DeitaTodos` | `BP_Pedestre` | `deita18`, `guarda18` |
| Dormir em casa depois das 20h | `jogador.bp` | `BP_Ladrao` | `dorme18` |
| Eventos surpresa | `roubo/3r_eventos.py`; `jogador.bp` (`Ev*`) | nível, `BP_Ladrao` | `evento18` |
| Carros de luxo, calçadas, moitas | `cidade/9_luxo.py`, `cidade/10_calcada.py`, `roubo/3q_moitas.py` | nível | `luxo18`, `calcada18` |
| Pedras da Fab | `mapa/ue_6_pedras_fab.py`, depois de `ue_4_nivel.py`; arquivos em `mapa/pedras_fab` | `Mapa/PedrasFab` | `pedras17` |
| Ordem de montagem do mapa (V17) | `ue_3_mundo` (MAPA_PARTE=ruas), `10_calcada`, `3_becos`, `3_povoar`, `3p_lojas`, `3b_caixas`, `3s_sala`, `3d_banco`, `3i_extras`, `3o_delegacia`, `3n_hospital`, `3e_lanches`, `3m_cofre`, `3q_cofre_porta`, `3f_inicio`, `3c_assenta`, `3q_moitas`, `3r_eventos`, `9_luxo`, `5_bancos`, `6_portas`, `8_semaforos`, `7_arvores`, `ue_6_pedras_fab` | nível | |
| **Cidade nova (V17), ordem completa** | `mapa/layout.py`, `mapa/cava_calcada.py` (python comum), depois `ue_2_modelos`, `ue_3_mundo`, `ue_4_nivel`, `ue_4b_centro`, `ue_5b_mapa`, `ue_6_arvores`, `ue_6_pedras_fab`, `ue_9_imagem` e a ordem da linha de cima. Nunca `ue_5_jogo` | nível `Ilhas` | `mapa20b`, `lugares20b` |
| Grama que fura a calçada | `mapa/cava_calcada.py`: rebaixa o terreno debaixo das calçadas; rodar sempre depois de `layout.py` | `Terreno_*` | `calcada17` |
| Lojas e casas novas, forros altos, armas em cofres | `mapa/escala.py`, `mapa/ue_4b_centro.py`, `roubo/3_becos.py`, `roubo/3p_lojas.py` | nível | `lojas21`, `alturas21`, `cofres21` |
| Bater carteira, cartão da vítima, barulho, carros encomendados, marcadores do mapa | `pessoa.bp`, `jogador.bp`, `hud.bp` | `BP_Pedestre`, `BP_Ladrao` | `bolso20a`, `cartao20a`, `barulho20a`, `carros20a`, `mapa20a` |
| Andar das pessoas (curvas, meia-volta) | `pessoa.bp`: `Segue`, `Mirada`, `MeiaVolta`, `AndaAte` | `BP_Pedestre` | `andar17` |
| Vasculhar a lixeira (F) | `jogador.bp`: `NoLixo`, `Vasculha`, `AchaLixo`; `coisa.bp`: `VascDia` | `BP_Ladrao` | `lixo17` |
| Aba CRAFT do TAB | `hud.bp`: `AbasI`, `Criar`, `Receita`, `Pede`; receitas em `jogador.bp`: `BcNome` | `BP_MapaHUD` | `lixo17` |
| Pose agachado parado | `personagens/fab_do_usuario/agachado_pose_fem.fbx` (Female Crouch Pose); `ue_16_mov6` (PARTE16=u, SOU=agachado_pose_fem) e `ue_17_monta6` (PARTE=ag,p; `assenta` endireita a pose e põe os pés no chão) | `A6_agacha` | `agacha17`, `movimento15` |
| Tiroteio: pedestres correm, motoristas aceleram e atropelam (9 s depois do último tiro volta ao normal) | `jogador.bp`/`policial.bp`: `BalaEm`, `BalaPos`; `pessoa.bp`: `Panico`; `viatura.bp`: `SentePan`, `AtropelaP`, `Pan` | - | `tiroteio17` |
| Jogador parado na frente de um carro: buzina, espera 4,5 s, contorna e xinga (dá ré se estiver colado) | `viatura.bp`: `Encara`, `Contorna`, `Livre`; o carro muda de lado em `Move` (`ContX`, `Guina`) | - | `desvia17` |
| Casas que dá para roubar (24): porta nos fundos trancada e janelas de vidro | `mapa/malha.py`: `casa_roubo`; `roubo/3w_casas.py -Editor` (sempre depois de `3_becos.py`) | `Roubo/Modelos/SM_casa_roubo` | `casas17` |
| Camada invisível por baixo da cidade (menos rio, lago e mar); quem encostar nela volta para o último lugar seguro | `roubo/3x_limbo.py -Editor` (refazer se o terreno mudar); `jogador.bp`: `Limbo`, `NoLimbo` | `Mapa/Mundo/SM_Limbo_*` | `limbo17` |
| Falas do furto, guardas e barulho (`FtSons`, 7 tipos x 4 vozes x 3 idiomas) | `sons/1_vozes.py`, `pessoa.bp`: `DizF`; `roubo/3t_frase_nova.py` (depois de `3_povoar.py`); importar com `$env:SO='voz_'` e `sons/3_importar.py` + `4_volumes.py` | `/Game/Roubo/Sons` | `falas20` (`COM_SOM=1` para ouvir), `barulho20a` |
| Parar arrombamento ou roubo com E e continuar de onde parou | `roubo/jogador.bp` (Guardavel, Retoma, GuardaFeito, Cancela), `coisa.bp` (Feito, FeitoA), `hud.bp` (E Parar) | fica na própria porta ou cofre, só enquanto o jogo está aberto | `cancela21` |
| Velocidade: câmeras de segurança fora da malha de navegação (9 para 53 quadros por segundo) | `cidade/13_navegacao.py -Editor`, sempre por último quando refizer câmeras, lojas ou o mapa. Nada que se mexe sem parar pode ficar na navegação | - | `custo21` (tempos por quadro em CSV), `nav21` |
| Áreas verdes do Centro, lago leste e leste (55 casas, alameda, pracinha, árvores, bancos, postes) | `cidade/11_vazio.py` (mede), `12_verde.py` (plano, Python comum), `ue_12_verde.py -Editor` (refaz só a pasta `Verde`), depois `7_arvores.py`, `mapa/desenha.py` e `ue_5b_mapa.py`. Refazer se `3_becos.py` ou `ue_4_nivel.py` rodarem | `cidade/verde.json` | `verde21`, `fps21` |
| Provador (círculo nas 4 lojas de roupas) e máscaras | `roubo/3s_provador.py -Editor` (depois de mudar as lojas), `jogador.bp`: `AbreProva`, `ProvaCompra`, `PoeMasc`, `MascCarro`; `hud.bp`: `ProvaTela`; `personagens/21_mascaras.py` (modelo, textura e fotos; rodar depois de `loja_tela.py`) e `ue_21_mascaras.py` | `personagens/mascaras/` | `provador19` |
| Imobiliária (30 casas em 3 classes), interiores, garagens, negócios, oficinas | `cidade/imoveis.py` (NÃO usar `-novo` depois da versão 18: troca os endereços), `roubo/3u_casas.py -Editor` (sempre depois de `3_becos.py`/`3i_extras.py`), `roubo/planta22.py`; `jogador.bp`: `CompraIm`, `EntraCasa`, `Posic`, `PoeLugar`, `CompraNg`, `GoComeca`, `CqPasso` | `roubo/imoveis.json` | `casas22`, `moveis22`, `garagem22`, `salvo22`, `negocios22`, `golpe22` |
| Corpo some com a câmera colada na parede | `jogador.bp`: `CamCola` | - | `camera22` |
| Malha das rodas reta e sem peça de suspensão grudada (rodar de novo se importar roda) | `modelos/ue_9_rodas.py`, depois `modelos/ue_6_aros.py` e `cidade/6_portas.py` | `SM_<carro>_roda` | `rodas17`, `rodasperto17` |
| Rodas sempre retas no trânsito; só viram quando o jogador dobra | `viatura.bp`: `Move` (Dobrado 0) e `Dirige` | - | `rodas17` |
| TV LED de 50 polegadas, 6 espaços na mochila (3 x 2) | modelo em `mapa/malha.py`: `tv_led`; `roubo/3v_tv.py -Editor` cria e troca no mapa; tamanho em `jogador.bp`: `EspTam`; desenho em `roubo/fotos.py` (`des`) | `Roubo/Modelos/SM_tv_led` | `tv17` |
| Corrida do jogador sem arma | `personagens/fab_do_usuario/correr.fbx` (Standard Run); `ue_16_mov6` (SOU=correr), depois `ue_17_monta6` com PARTE=corre, b e c, uma rodada cada | `V6/Q_corre` | `movimento15` |
| Pagar multa, hospital e reboque com carteira, conta ou as duas | `jogador.bp`: `PagaConta` | `BP_Ladrao` | `hospital11`, `delegacia12` |

## Sons, vozes, árvores, pés

| Quero mudar... | Script | Rodar |
|---|---|---|
| Uma fala (texto, emoção, voz) | `sons/1_vozes.py`: tabela de falas. Apague o `.wav` da fala antes | `sons\ambiente\Scripts\python.exe sons\1_vozes.py pt,en,es`, depois `sons\3_importar.py -Editor` |
| Efeitos (passos, tiros, sirene, vento...) | `sons/2_efeitos.py` | o script e depois `3_importar.py` |
| Volume dos sons | `sons/4_volumes.py -Editor`; volume geral em `jogador.bp`: `SomGeral` | teste `som` com `$env:COM_SOM=1` |
| Nenhuma árvore atravessa telhado ou parede | `cidade/7_arvores.py -Editor` (rodar por último, depois de `3_becos.py`; `SO_MEDE=1` só conta) | `testes/arvores.json` |
| Semáforos e carros que respeitam o sinal (furam com tiro, crime ou polícia por perto) | `cidade/8_semaforos_plano.py` (fora da Unreal) e `cidade/8_semaforos.py -Editor` (rodar depois de `3_povoar.py`, `3_becos.py` e `3o_delegacia.py`); `viatura.bp`: `PegaSinais`, `Sinal` | pasta `Semaforos` do mapa, `Mapa/Sinais`, `BP_Mundo`: `SinRota`, `SinDist`, `SinFase` | `sinal12`, `poste12` |
| Farol e lanterna à noite ou na chuva; à noite só 1 em 3 carros comuns | `modelos/8_farois.py` (posições); `viatura.bp`: `PoeFarol`, `Coruja` | `BP_Carro`, `Mapa/Sinais/M_FarolB`, `M_FarolV` | `noite12` |
| Tela do jogo: barras com porcentagem, bússola, hora e dia da semana, bairro, arma, modo roubo, caixa de avisos | `hud.bp`: `Corpo`, `BarraV`, `Bussola`, `Relogio`, `Mao`, `Mini`, `Dizer`, `Painel`; ícones: `roubo/hud_icones.py` + `3h_roda.py`; dia: `mundo.bp`: `DiaS` | `BP_MapaHUD`, `Roubo/Fx/T_Hud` | `tela12` |
| Delegacia: recepção, agente, multa que vira dívida | `mapa/malha.py`: `delegacia`; `roubo/3o_delegacia.py -Editor`; `jogador.bp`: loja 27, `DividaM`, `Solta` | pasta `Delegacia dentro` do mapa | `delegacia12` |
| Três polícias: guarda de bairro, normal e forte (escopeta ou fuzil) | `viatura.bp`: `Farda3`, `Fardas`; `policial.bp`: `Tipo`; `jogador.bp`: `MandaViatura`; troca no mapa: `roubo/3o_delegacia.py` | `BP_Carro`, `BP_Policial` | `policias12` |
| Árvores, palmeiras, moitas, balanço do vento | `mapa/arvores.py` e `mapa/ue_6_arvores.py -Editor` | |
| Pés no chão e joelho na calçada | `personagens/ue_5_pes.py -Editor` | |
| Poses e animações próprias (agachar, nadar, comer...) | `personagens/ue_4_acoes.py`: `$env:POSES='nome'` | |
| Andar, correr, agachar, mirar parado, correr armado, recarregar, morrer | arquivos do usuário em `personagens/fab_do_usuario/*.fbx`; traz com `ue_16_mov6.py -Editor` (`$env:PARTE16='u'`, `$env:SOU='nome'` só um); monta com `ue_17_monta6.py -Editor` (`$env:PARTE`: `a` monta, `d` morte, `b` liga nas tabelas, depois `c` em outra rodada); velocidades em `roubo/jogador.bp`: `vq` | teste `passos6`, `movimento` |
| Atropelado: cai, rola e levanta (4,85 s); morre atropelado | `ue_17_monta6.py` (`QUEDA`); `jogador.bp` e `pessoa.bp`: `Atropelado`, `CaidoAte`, `EmpQ` | teste `atropela` |
| Carro freia, buzina e o motorista xinga | `viatura.bp`: `Atropela`, `Bravo`, `Xingar`; frases em `sons/1_vozes.py` (`voz_motorista`) | teste `atropela` |
| Armas do jogo: pistola, escopeta, fuzil de assalto (a posição 3, submetralhadora, foi retirada; jogo salvo antigo recebe o fuzil) | `jogador.bp`: `NomeArma`, `PNome`, `IdLinha`, `CarregaJogo`; `2_blueprints.py`: `ARS` | teste `passos6`, `armas6` |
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
| 1 | Mundo e mapa | `01_mundo_e_mapa.md` | ✅ | Mapa com nomes, valores e marcação; lojas, banco, museu e casas com interior. |
| 2 | Dia, noite e chuva | `02_dia_noite_clima.md` | ✅ | Relógio, chuva, vento, lojas que fecham |
| 3 | Modo Roubo, alarme, portas | `03_roubo.md` | ✅ | |
| 4 | Loot e inventário | `04_loot_inventario.md` | ✅ | Mochila em quadrados (Tab), porta-malas e venda |
| 5 | NPCs | `05_npcs.md` | ✅ | |
| 6 | Polícia | `06_policia.md` | 🟡 | Vai ao último lugar em que você foi visto. Não persegue de carro |
| 7 | Receptador e dinheiro | `07_receptador_dinheiro.md` | ✅ | |
| 8 | Prisão, morte, dívidas | `08_prisao_morte_dividas.md` | 🟡 | Prisão, multa, delegacia e reboque. Sem dívida |
| 9 | Fome, sede, energia | `09_sobrevivencia.md` | ✅ | Fome e sede gastam devagar e mais ao correr |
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
| Freio ao parar de correr (não deslizar) | `roubo/2_blueprints.py`: `braking_deceleration_walking`, `ground_friction` | `BP_Ladrao` | `para22` |
| O que sai da lixeira (nunca dinheiro; sucata em 6 de 10) | `roubo/jogador.bp`: `AchaLixo` | `BP_Ladrao` | `lixo17` |
| Rampas dos becos onde o chão é mais baixo | depois de `3_becos.py`: `roubo/ue_mede_rampas.py` (mede, grava `rampas.json`) e `roubo/3y_rampas.py`; desenho em `mapa/malha.py` (`beco`) | `Roubo/Modelos/SM_beco_NN` | `rampas23`, `becos17` |
| Interior das casas da imobiliária (a 600 m de altura) invisível de longe | `roubo/3z_alto.py` (depois de `3u_casas.py`); `jogador.bp`: `IniciaIm`, `CriaMovel` | `Ilhas`, `BP_Ladrao` | `ceu24`, `alto24` |
| Casinha verde das casas compradas no mapa | `hud.bp`: `CasaMapa`, `CasaMini`; desenho em `roubo/casinha.py`, entra com `roubo/3h_roda.py` | `T_Casinha` | `mapa24` |
| Espaços no baú e no armário (toda arma 3, TV 6) | `jogador.bp`: `EspTam`, `PesoArma`; `hud.bp`: `Foto`, `FoDe`, `FoPara` | `BP_Ladrao`, `BP_MapaHUD` | `bau24` |
| Furtar em pé; vítima parada e jogador revistando (furto e assalto) | `jogador.bp`: `ComecaBusca`, `SoltaBusca`, `Encosta`, `PassoAssalto`; `pessoa.bp`: `Espera` | `BP_Ladrao`, `BP_Pedestre` | `furto24`, `busca25` |
| Bancos na calçada e pessoas que sentam (estado 19) | lugares: `roubo/3w_bancos.py -Editor` (depois de `10_calcada` e `3_becos`; marca `Assento`); `pessoa.bp`: `QuerSentar`, `Sentado`, `SaiDoBanco`; `jogador.bp`: `AchaAs`, `ReservaAs`; movimento `personagens/ue_23_senta.py` | pasta `Bancos`, `A6_senta*` | `bancos25` |
| Rodas da frente virando nas curvas (trânsito e viaturas pela curva do caminho; carro do jogador pelo volante) | `viatura.bp`: `Move` (`DobQ`, `Dobrado`), `Dirige`, `GiraRodas` | `BP_Carro` | `vira26`, `rodas17` |
| Salas dos fundos (tamanho, 1 cadeira, portas) e computador do pendrive | medidas: `roubo/3_becos.py` (`anexo`, `anexo_banco`); aplicar sem refazer os becos: `roubo/3y_salas.py` (pode repetir) | `SM_anexo*`, `Ilhas` | `salas27` |
| Notebook e tablet (modelos separados, com teclado) | `modelos/10_notebook.py`, `modelos/ue_10_notebook.py`; tamanho: `NOTE_ESC` em `3_becos.py` | `SM_notebook`, `SM_tablet` | `salas27` |
| O que o E pega: a coisa na frente do jogador, na direção da câmera | `jogador.bp`: `Procura` (`NotaD`) | `BP_Ladrao` | `salas27` |
| Pose de agachado feita à mão (substitui as do usuário) | `personagens/pose_agachada.py` (`python pose_agachada.py saida.png` desenha); `ue_17_monta6.py`: `agachado`, `pisa`, PARTE=ag,p | `A6_agacha`, `A6_agacha_anda` | `agacha27`, `agacha27b` |
| Revista das lixeiras e moitas no círculo vermelho (loja 55 m, banco 90 m) | `jogador.bp`: `MarcaArea`, `PegaEsc`, `EstaEm`, `AreaR`; `policial.bp`: `ProcuraEsc`, `RevE`; desenho em `hud.bp`: `Mini`, `Mapa` | `BP_Ladrao`, `BP_Policial`, `BP_MapaHUD` | `revista27`, `area16`, `esconde16` |
Se uma animação usada por um Blueprint for apagada e recriada, a função que a toca precisa ser recompilada (o `kit.py` só refaz o que mudou): grave por cima, como em `grava`.
## Página inicial (versão 28)
Igual a `Pedidos_imagens/pagina_inicial_v28.webp`, sem carros e helicóptero. Ordem: `menu/4_limpa.py` (apaga o que sai e mede a profundidade), `menu/5_camadas28.py` (fundo, personagem, mapas de movimento, título, botões, ícones e letras em 3 idiomas), `menu/ue_2_menu.py` (material M_Menu: movimento, noite, dia, entardecer e chuva) e `Inicio`/`BotaoM` em `roubo/hud.bp`. Nome novo de botão fixo: entrar em `LE` (5_camadas28) e em `MeNome`/`MeIc` (hud.bp), na mesma ordem. Teste: `jogar.ps1 menu28`.

## Pasta `D:\Sombra Urbana`

O jogo instalado (`Jogo_instalado`) e o cache da Unreal (`Cache_da_Unreal`) ficam no D:, que é SSD. No C: há só atalhos de pasta (junções) apontando para lá: **não apagar nem renomear essa pasta**. Scripts: `Ferramentas/mover_para_E.ps1` e depois `Ferramentas/mover_para_D.ps1`. Em `_veio_do_C` (E:) sobrou só uma pasta de trabalho antiga.

## Versão 30
| O quê | Onde | Fica em | Teste |
|---|---|---|---|
| Câmeras sem teto vão para a parede mais perto (ou ganham poste) | `roubo/3y_cameras.py -Editor`, sempre depois de `3_becos.py` | `Ilhas` | `camera30` |
| Carros estacionados assentados no chão (4 pneus) | `cidade/14_assenta_carros.py -Editor`, depois de `3_povoar`, `9_luxo` ou de mudar rua e calçada | `Ilhas` | `parados30` |
| Trânsito: cada pneu segue o asfalto até 120 m do jogador | `viatura.bp`: `ChaoPneu`, `Move` | `BP_Carro` | `afunda30` |
| Obras do museu (12 quadros, vasos e taças) | pinturas `roubo/arte.py`; `3h_roda.py` (`SO=T_Quadros,T_Arte`); lugares e modelos `roubo/3x_arte.py -Editor` | `Ilhas`, pasta `Arte` | `arte30`, `fotos30` |
| Limite de obras por mochila (1, 2, 3), porta-malas, testemunha e carro descrito | `jogador.bp`: `CabeArte`, `OlhaArte`, `DescreveCarro`; `pessoa.bp`: `VeArte`; `viatura.bp`: `Vigia` | | `arte30` |
Figura nova usada em `.bp`: importe antes de compilar; se compilou antes, apague a função em `Saved/roubo_feito_*.json` e compile de novo.
Os testes rodam sem janela (`-RenderOffscreen`); com janela: `$env:COM_JANELA='1'`.

## Versão 31
| O quê | Onde | Fica em | Teste |
|---|---|---|---|
| Bairro murado das mansões (muro, portão, rua, piscinas) | medidas em `cidade/mansoes.py` (rodar sozinho grava as 4 em `imoveis.json`); `cidade/15_mansoes.py -Editor`; mapa desenhado por `mapa/desenha.py` | `Ilhas`, pasta `Mansoes` | `bairro31` |
| Mansões: classe 4, imóveis 30 a 33 (casa geral 34 a 37) | interior em `roubo/planta22.py` P[4] e `3u_casas.py`; compra com móveis em `jogador.bp`: `CompraIm`, `Mobilia` | `Ilhas`, pasta `Imoveis` | `mansao31`, `casas22` |
| Quatro carros próprios (CarroMeu, Carro2, CarX) | `jogador.bp`: `NovoCarro`, `Troca2`, `PerdeCarro`, `PoeC2`, `VagaK` | | `garagem22`, `mansao31` |
| Carros de luxo: produtos 78 a 80, Numero 5 a 7 (`CarId`) | `modelos/5_portas.py`, `cidade/16_carros_luxo.py -Editor` e depois `5_bancos`, `6_portas`, `8_semaforos` | pasta `Moldes` | `luxo31` |
| Personalizar: cor, rodão, neon, aerofólio e motor | `jogador.bp`: `MontaOfi`, `FazOfi`; `viatura.bp`: `Personaliza` | painel na garagem da mansão (Tipo 35, Imovel 9) | `mansao31` |
| Dois carros não param um dentro do outro | `viatura.bp`: `JuntoC` | | `encosta31` |
Em `.bp`, dentro do próprio `BP_Carro`, `(@BP_Carro.X c)` lê o próprio carro: para ler outro, faça uma função (`NaRua`, `DistDe`).

## Versão 32
- **Casas por dentro**: tudo sai de `roubo/casas32.py` (3 plantas, 6 temas, histórias, itens raros, troféus). `python casas32.py` confere sem a Unreal: móveis sobrepostos, portas livres e alcance a pé. Medidas dos móveis em `medidas32.json` (`ue_mede32.py`).
- `roubo/3w2_interiores.py` refaz só o recheio das 24 casas (pastas `Becos/Casa ...`), menos a casa e as três portas, e põe a estante de raros nos 4 interiores que se compram (pasta `Raros`). Pode repetir. Rodar depois de `3_becos.py` e `3w_casas.py`.
- `malha.casa_roubo(dentro)` aceita a planta; `parede_interna` e `piso_interno` são trocados por casa. Modelos `SM_casa_roubo_0/1/2`.
- BP_Coisa: tipo 40 página (Hist, Pag), 41 quadro ou tapete que esconde o cofre `Par`, 44 item raro na estante (Raro). Cofre com `Hist >= 0` só abre com as 4 páginas lidas. `Raro` = item raro que o cofre guarda.
- Aba ÁLBUM no Tab (`Album` em hud.bp) e tela 14 (`LeHist`). Listas salvas: CrT, RpT, RrT, HsT, TrT. Troféus dão reputação, nunca dinheiro.
- Figuras: `roubo/raros.py` e depois `3h_roda.py` com SO=T_Raros.
- Testes: `casas32`, `fotos32`, `hist32`.

## Versão 33: cidade viva
Comando: `roubo/cidade.bp` (BP_Cidade, um só no mapa). Lugares: `roubo/vida33.py` calcula e grava `vida33.json`; `roubo/3v_vida.py` põe no mapa (pasta CidadeViva, pode repetir).
- **Rotina** (`pessoa.bp`, estados 20 andando por pontos, 21 no balcão, 22 no show): de manhã saem de casa e entram no trabalho; no fim da tarde, o contrário; o dia todo entram nas lojas, compram e saem de sacola (almoço enche os lugares de comida). Motoristas encostam (`viatura.bp`, PaE), compram e vão embora; dá para levar o carro com a chave dentro.
- **Movimento**: `MvT` = quanta gente por tipo de bairro (casas, comércio, trabalho, orla) e faixa de hora.
- **Policiamento**: `Calor` do bairro sobe a cada perseguição que começa nele e cai 1 por dia. A partir de 2: "(Policiamento reforçado)", mais viatura por perto e reação mais rápida.
- **Donos das lojas**: loja roubada 2 vezes (ou sorteio diário, a partir do nível 2) troca de dono: 1 preço 20% menor, 2 caixa em dobro, 3 segurança (vem uma viatura a mais e mais cedo). Faixa SOB NOVA DIREÇÃO na frente, aviso no mapa, e o dono novo não reconhece o jogador.
- **Pessoas novas**: turistas (nível 3 ou mais, orla e centro, câmera e mais dinheiro) e informante (um lugar por dia, R$ 400, marca no mapa o lugar mais cheio, um evento ou um item raro).
- **Só de noite**: show na praça (dias pares, 19h30 às 23h30, sem chuva), carga no porto (dias ímpares, 21h às 3h, 4 caixas e 2 vigias), racha (20h às 4h, R$ 500, dois rivais, às vezes a polícia aparece e o prêmio dobra).
- **Pesca**: na ponta dos píeres, E para jogar a linha e E quando fisgar. Das 4h às 8h vem peixe melhor.
- Testes: `rotina33`, `vaga33`, `cidade33`, `noite33`, `racha33`, `pesca33`.

## Versão 34
- **`roubo/3w_oficina.py`** (pasta `Oficina`, pode repetir; rodar sempre depois de `3_becos.py`): prédio da oficina clandestina com círculo e mecânico (BP_Coisa tipo 49), 11 máquinas de bebidas, garagem do receptador trancada, gramado parado dos condomínios (M_Gramado) e as 82 lixeiras viradas para o beco (só a `Malha` gira; o ator já olhava para o lado certo).
- **Vender carro**: parar no círculo, E desce do carro, falar com o mecânico (`UsaCoisa` 49, `VendeCarro`).
- **Escolher a ferramenta**: segurar E na porta ou no cofre (`FsOn`, `FsAb`, `FsSel`, `FsPasso`; lista desenhada por `FsLista` em hud.bp); toque curto usa a última escolhida.
- **Provador**: quinta aba com as mochilas média e grande; os botões compram de verdade.
- **Andar agachado**: passo feito à mão em `personagens/pose_agachada.py` e `ue_17_monta6.py` (`A6_agacha_anda`, `_p` pistola, `_f` fuzil); velocidade da animação = velocidade / 165.
- Testes: `roupa34`, `ferr34`, `oficina34`, `maquina34`, `agacha27b`.

## V35 — portão, muro e condomínios
- **Portão** (`coisa.bp` Tipo 48, `Portao`/`AbrePortao`): corre para o lado 8,6 m; fecha sozinho 9 s depois quando não há ninguém a 6 m. Abre só com carro de morador (`BP_Carro.Morador`, tag `Morador` nos carros parados de `3x_condominios.py`) por dentro, com E (`jogador.bp` `PertoPortao`, `PoK`), ou para a polícia quando o jogador é procurado.
- **Muro** (`jogador.bp` `AchaMuro`, `Agarra`, `Escala`, `Muro`; poses em `personagens/pose_muro.py`, gravadas por `ue_17_monta6.py` com `PARTE=muro`): ESPAÇO de frente para um muro de 1,2 a 3,2 m agarra; S solta; ESPAÇO sobe e passa. Vale para qualquer muro de topo plano com lugar livre em cima. As curvas de `Muro` e de `pose_muro.py` têm que ser iguais.
- **Condomínios novos**: `roubo/condo35.py` (onde ficam) e `roubo/3x_condominios.py` (constrói; pode repetir; `SO_VER=1` só lista o que sai do terreno). Depois dele: `mapa/desenha.py`, `mapa/ue_5b_mapa.py`, `3y_cameras.py`, `3v_vida.py`, `cidade/13_navegacao.py`. As casas são cópias das 24 casas de roubar e não entram em `casas.json`.
- Testes: `muro35`, `portao35`, `condo35t`.

## V36 — animações do muro e garagens

- **Muro**: a subida é "Climbing" e a queda é "Hard Landing" (Mixamo, mandadas pelo usuário; cópias em `personagens/fab_do_usuario/muro_sobe.fbx` e `muro_pousa.fbx`). Para mexer: `ue_16_mov6.py` com `PARTE16=u SOU=muro_sobe,muro_pousa` importa; `ue_17_monta6.py` com `PARTE=tira36` grava `pose_tirada36.json`; `pose_muro.py saida.png` desenha fora da Unreal; `PARTE=muro` grava `A6_pendura`, `A6_sobe_muro` (2,1333 s) e `A6_pousa_muro` (1,5 s). As curvas R e F e a duração têm que ser iguais em `pose_muro.py` e em `jogador.bp` (`Muro`).
- As mãos vão na beirada de cima (o chapéu do muro), achada por um segundo raio em `AchaMuro`. `PuloF` 6 = caindo, 7 = levantando. `MuroCam` leva a câmera para o lado, senão o muro cola nela e o corpo some (`CamCola`).
- **Garagens** (`roubo/3z_garagens.py`, pode repetir, rodar sempre depois de `3_becos.py`, `3w*.py` e `3x_condominios.py`): porta = `BP_Coisa` tipo 48 com Classe 9 (função `Garagem`): sobe e deita no teto; só abre por dentro com carro de morador e E; fecha sozinha. Carro de morador em 32 garagens; nas 16 casas de condomínio com carro na frente a porta fica fechada. As 4 casas antigas do jogador são tipo 2 com Classe 9: abrem com E, a pé.
- As casas de enfeite (sem interior) têm a garagem desenhada na parede e não abrem.
- Um poste do condomínio mudou de lugar (`3_becos.py`, `condominio()`): ficava na frente de uma garagem.
- Testes: `muro36`, `garagem36` (`PASSO36=1` faz todas as casas; `SO36=1,20` só essas).

## V37 — mira agachada, bolsas, curvas

- **Membros** (`personagens/pose_agachada.py` `alcanca`): o giro em volta do osso sai do eixo da dobradiça. Antes o braço ou a canela dava meia volta por um quadro ("jogando o braço"). Depois de mexer em poses, conferir o salto entre quadros.
- **Agachado com arma** (`personagens/pose_mira.py`, gravado por `ue_17_monta6.py` com `PARTE=mira`; `jogador.bp` `MiraAg`): pernas do agachado com braços e mãos da mira em pé (`testes/braco_jogo.json`, feito pelo teste `braco_mede`). `A6_ag_*` parado, `A6_agf_*` de frente, `A6_agl_*` de lado; o quadro é escolhido pela altura da câmera e pelo passo. Vale também para recarregar.
- **Muro** (`AchaMuro`, `OlhaMuro`, `TentaMuro`): procura na frente do corpo, na da câmera e a 45 graus para cada lado, e de novo no ar.
- **Bolsas** (`personagens/ue_24_bolsas.py`): `SM_mochila_m` e `SM_mochila_g`; a cor é o material 0 (`M_bolsa_0` a `7`, `CorMoc`). `MochCor` é salva (-1 = de fábrica); `CorP` = cor escolhida na loja; `Cores37` em `hud.bp` desenha os quadradinhos. Trocar só a cor custa R$ 80 no provador.
- **Fundos das lojas**: sem a "Porta da copa"; banco e museu com uma porta por sala (`3_becos.py`, `3y_salas.py`).
- **Direção** (`viatura.bp` `Dirige`): `GirW` = giro em rad/s, limitado pela geometria devagar e pela aderência rápido; vira em volta do eixo de trás; freio de mão fecha a curva; a câmera acompanha com atraso (`CamF`).
- Fotos da loja e da mochila: a primeira foto de cada vez sai vazia; ao usar `SO`, ponha antes um item que não importa.
- Testes: `mira37`, `braco37`, `muro37`, `bolsa37`, `porta37`, `curva37`.

## V38 — batida do carro

- `viatura.bp` `Esbarra`/`EsbarraD`/`Raspa` (chamadas por `Dirige`): encostado por dentro, `Empu` tira o carro um pouco a cada quadro (antes ficava preso, sem ir nem voltar); de lado, raspa e continua; só a ponta num poste ou tronco, escorrega para o lado se houver lugar; de frente, `Choque` como antes.
- `Entala`/`Livra`: se ele tentou ir e voltar encostando nas coisas e não andou 60 cm, o carro escorrega devagar para o lado livre (carro entalado entre parede e poste).
- Testes: `canto38` (`PT38=x,y,z`), `bate38` (`SO38=poste,palmeira` escolhe as coisas) e `solto38` (dirige ao acaso; `SEM38` muda o sorteio).
## V39 — pistola, lixeiras, bancos, mercadoria sorteada

- Pistola: `encaixes.json` "pistola" (do jogador, escolhido por foto com `punho39`) e "pistola_pol" (da polícia, pose diferente). `personagens/pose_mira.py` agora copia também a 2ª e a 3ª junta dos dedos.
- Lixeiras (`BP_Coisa` Tipo 4): `LixVira` = meia-volta do modelo no BeginPlay (pichação na parede). O Tick não chama mais `Mexe` no Tipo 4: ele zerava o giro posto no editor. Container verde = `SM_Supermarket_Dumpster_A`, um por beco, mesmo Tipo 4. Quem põe tudo: `roubo/3ab_sorteio.py` (rodar de novo depois de `3_becos.py`).
- Mercadoria sorteada (`coisa.bp` `Sorteia`): `Sorte` 1 pequena, 2 colar, 3 grande, 4 vitrine da joalheria; listas `SoNome/SoMalha/SoMin/SoMax/SoEsc`; 1 em cada 4 lugares fica vazio. Sorteia ao começar, quando volta depois do roubo e a cada dia do jogo (`mundo.bp` `Confere`, só longe do jogador). O dinheiro do caixa não entra.
- Carros: `modelos/ue_10_cabine.py` clareia vidro e bancos; a ranger tem `M_ModeloRanger` (máscara `ranger_vidro.png`). `LuzC` = luz do teto com porta aberta. Depois dele, rodar `ue_7_estrago.py`.
- Curva (`viatura.bp` `Dirige`): `Dobrado` sai da curva que o carro faz de verdade, a câmera acompanha mais depressa e a direção volta ao centro em 0,2 s.
- Arma repetida: `jogador.bp` `ArmaRep` (3 espaços, vira mercadoria). Sucata só em `AchaLixo`.
- Comida: `roubo/0g_lanches39.py` (`SM_pizza_fatia`, `SM_misto`). A primeira foto de `3j_fotos.py`/`3q_fotos_loja.py` sai vazia: pôr antes em SO um item qualquer.
- Testes: `arma39`, `punho39`, `coisa39`, `sorteio39`, `malha39`, `giro39`, `bancos39`.
## V40: uma garagem por carro, um porta-malas por carro
- `CarLar[Numero]` (jogador e progresso): 0 sem garagem, ou 1 + vaga + 4 x casa (casas 0 a 3 = antigas; 4 em diante = `ImC`). `EscolheLar` escolhe ao comprar (casa do jogador mais perto com vaga livre) e não muda mais quando ele compra outra casa. Só muda se ele mesmo guardar o carro em outra casa dele (`MudaLar`, chamado por `GuardaGar` e `AnotaLar` ao salvar). Antes, `PoeMeuCarro` levava o carro para a casa mais perto do jogador.
- Porta-malas: cada `BP_Carro` tem `MalaN`/`MalaV`. O que está em uso fica em `BauNome`/`BauValor` e `TrocaBau` troca um pelo outro. Carro roubado perde as coisas ao sumir, explodir ou ser levado; carro comprado guarda tudo no jogo salvo (`SmC`, `SmN`, `SmV`, `BauDe`).
- Teste: `garagem40`.
- Direção: o corpo do carro vira a curva inteira no mesmo quadro (antes um `RInterpTo` virava só uma parte e a traseira escorregava, pior com mais quadros por segundo); só a inclinação da rua continua suave. Curva rápida um pouco mais aberta. Empurrão ao encostar em poste mais lento (240 cm/s). Testes: `giro40`, `toca40`, `longe40` (porta-malas de várias distâncias).
- Fab, 01/01/2027: os sistemas grátis achados (MsxWheeledComponent, DataDrivenVehicle, Cinematic Car Rig Lite) não trazem direção pronta: os dois primeiros só ajustam a física Chaos, o terceiro é para filmagem. Nada foi baixado.
