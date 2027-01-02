# Pedidos em andamento (lista de 28/12/2026)

Imagens em `Pedidos_imagens/`. Marcar [x] só depois de testado jogando e publicado.

## V15 (fechar)
- [x] Policiais abrem a porta e saem da viatura; cerco atrás do carro; na prisão só quem conduz abre e fecha, os outros se afastam
- [x] Broca gigante: só a ponta gira, faíscas e som
- [x] Teto da delegacia piscando; porta do cofre abre para a direita sem encostar na parede
- [x] Sair do carro sem colete; capuz sem piscar roupa de polícia; sentar no banco, não no chão
- [x] Cabeça dos NPCs ainda sai do carro (`rua_carros`: sedã vermelho)
- [x] Pneus tortos em alguns carros (`pneus`: picape vermelha)
- [x] Não roubar através da parede: só por dentro da loja e de frente ao item (`parede`: "Abrir o cofre" do lado de fora)

## V16: trânsito e polícia
- [x] Vários carros juntos, um dentro do outro (`rua_carros`)
- [x] Carros não aparecem do nada nem viram do nada / fazem curva estranha
- [x] Viram o jogador entrar no esconderijo: vão lá e algemam. Lixeira: levantam a tampa, tiram e algemam. Moita: apontam a arma e mandam sair; se não sair, chegam perto, tiram e algemam
- [x] Não viram onde se escondeu: procuram e passam direto
- [x] [V17] Fim da busca: não somem; vão até a viatura, abrem a porta, entram e saem dirigindo

## V17: bolso, cartão, notebook, sucata e bancada
- [x] Chegar por trás de NPC (parado, em fila ou andando), sem modo roubo, E: animação andando e metendo a mão no bolso/bolsa; tira celular, dinheiro, cartão de crédito etc.
- [x] Notebook no canto do balcão do receptador: põe o pendrive e o saldo roubado vai para a conta
- [x] Site de compras: abaixo, "Cartão da vítima" com saldo; clicar seleciona e paga com ele; se faltar, completa com o do jogador
- [x] 6 espaços separados "Sucata" (eletrônica, metálica, normal), ganhas ao arrombar cofre, alarme ou porta com ferramenta
- [x] Bancada: materiais baratos e sucata para gazua, alicate, furadeira e chave de fenda improvisados, broca grande, maçarico e outros
- [x] Maçarico abre cofre pequeno muito mais rápido

## V18: barulho e alarme
- [x] Furadeira faz muito barulho, NPCs ouvem mais fácil
- [x] Orelha vai ficando vermelha; no vermelho o NPC diz "Mas que barulho é esse?", vai até o barulho, abre a porta e, se vir o jogador, grita "Que porra é essa? Socorro, polícia!" e liga
- [x] Porta dos fundos abre com chave de fenda, gazua ou furadeira; furadeira deixa quem passa desconfiado; quem vê o arrombamento corre e liga
- [x] Defeito visual do alarme (negócio verde passando)

## V19: loja de roupas
- [x] Círculo no chão; em cima dele, E: jogador de braços abertos, roupa troca em tempo real; "Comprar" embaixo sai do modo
- [x] 4 categorias em sequência: TOUCA/MÁSCARA, CAMISA, CALÇA, SAPATO; cada uma abre modelos e cores com valor; escolher, volta e segue
- [x] Touca aparece no personagem, mas nenhum NPC vê (só o jogador)
- [x] Máscaras de palhaço etc., no estilo de Payday (desenho próprio)

## V20: mapa
- [x] Trocar o mapa do jogo pelo da imagem `mapa_novo`
- [x] M: marcadores em cima dos locais (casa, loja de armas, banco, pizzaria...)
- [x] Minimapa redondo e menor

## V21: estabelecimentos e casas
- [x] Paredes mais altas (câmera não bugar), salas e corredores maiores
- [x] Mais estabelecimentos nos bairros; várias casas para roubar
- [x] Itens com valor diferente por bairro; alguns cofres com 15% de chance de arma sem munição

## V22: casas e imobiliária
- [x] Armário, baú e bancada vão direto para o lugar certo, com holograma antes da compra
- [x] Limite padrão: 2 baús, ou 2 armários, ou 1 e 1; mais, só com outra casa
- [x] Imobiliária: escolhe o padrão, mostra os bairros com uns 10 pontos verdes nas casas disponíveis; compra e marca no mapa com a cor da classe
- [x] Baixa (vermelho, mais perigoso): como está, grátis no começo
- [x] Média (amarelo, até 400 mil): sala, cozinha sem máquina, garagem, 2 armários e 2 baús
- [x] Alta (azul, até 800 mil): sala, cozinha com máquina de água e comida, bancada, caixa eletrônico (só saque e depósito, não rouba), quarto com cama, garagem para 1 carro, 3 armários e 2 baús
- [x] Elite (verde, média 1,2 milhão, varia pela proximidade de lojas/lotéricas): caixa eletrônico (só saque e depósito), 3 armários, 3 baús, bancada, sala, cozinha com máquina, garagem para 2 carros lado a lado, quarto com cama grande

# Pedidos de 29/12/2026 (a versão em que entram está entre colchetes)

- [x] [V15] Motorista no meio do carro e com a cabeça para fora; pneus tortos (`motorista_meio`, `motorista_meio2`)
- [x] [V15] Luz do farol arrastando no chão debaixo do carro (`farol_chao`)
- [x] [V15] Pegar item através da parede (`parede_item`); animação de pegar: Picking Up Object.fbx
- [x] [V15] Trocar animações: agachado parado (Crouching Idle), agachado andando (Crouched Walking (1)), andar (Walking), correr (Fast Run)
- [x] [V15] Câmera livre no mouse: ao correr ela gira sozinha para um lado
- [x] [V15] Armário não agrupa itens iguais (`armario`)
- [x] [V15] Loja diz que abre às 6h e às 6:06 continua fechada (`loja_6h`)
- [x] [V15] Recarregar, comer, beber, bandagem: continua andando, só mais lento
- [x] [V15] Dentro de prédio ninguém abre guarda-chuva (`banco_noite`)
- [x] [V16] Área vermelha fixa no local do roubo, não segue o jogador; escondido dentro dela a polícia acha; precisa sair dela (`area_vermelha`)
- [x] [V16] Só pode se esconder se o policial não estiver vendo; se vir entrar na lixeira ou moita, manda sair; não saindo, tira e algema (na moita, só algema)
- [x] [V16] Correr da polícia: eles atiram
- [x] [V16] Levar tiro: mostra o impacto, sangra e o jogador geme
- [x] [V16] Som do motor ao dirigir (procurar sons de carro gratuitos)
- [x] [V16] De máscara dentro de estabelecimento: já ligam para a polícia
- [x] [V17] Mochila nova (`mochila_nova`): sem a roda; mochila e colete em quadros pequenos; fileira "Ferramentas"; grade só com o que foi roubado; sem a lista Gazuas/Furadeiras/Alicates/Brocas
- [x] [V17] 6 espaços um pouco afastados: 1 pistola, 2 fuzil, 3 e 4 água ou comida, 5 bandagem, 6 placas
- [x] [V17] Arrastar para fora da mochila joga o item no chão
- [x] [V17] Broca grande sai da venda, só fabricando
- [x] [V17] Comida: hambúrguer 28 (35% fome), sanduíche 40 (55%), pizza 70 (45%), batata frita 25 (15%), água 15 (60% sede), refrigerante 8 (25% sede), energético 70 (10% sede e 9 s correndo sem gastar estamina)
- [x] [V17] Ferragens: alicate corta-aço 100, furadeira 500, gazua 30, chave de fenda 35
- [x] [V17] Internet: alicate corta-aço 180, furadeira 700, gazua 60, chave de fenda 75, pendrive 200; o resto fica como está
- [x] [V17] Dinheiro das lojas pelo horário: uns 1000 ao abrir até 8000 no fim do dia, aleatório; valor dos itens sem exagero
- [x] [V18] Banco fecha 19h e abre 8h, com porta grande (`banco_noite`)
- [x] [V18] Lotérica diferente: balcões, caixas eletrônicos na lateral de dentro, filas com separação; na hora de abrir um funcionário chega, levanta a porta e vai ao balcão, depois as pessoas chegam aos poucos
- [x] [V18] Banco e lotérica: ao abordar o segurança, todos os civis deitam (Fallen Idle.fbx); guarda não algemado chama a polícia mais rápido
- [x] [V18] Tirar todas as moitas ao redor do banco; esconderijos só longe
- [x] [V18] Calçada ligando a rua à casa, na altura da rua, sem degrau; frente dos estabelecimentos toda calçada (`frente_calcada`)
- [x] [V18] Dormir na cama de casa a partir das 20h com E; acorda às 7h, gastando um pouco de comida e sede
- [x] [V19] Vozes ainda robotizadas em alguns NPCs; as boas estão lentas
- [x] [V16] Cofre do banco: tudo lá dentro é roubável; dinheiro até 1,5 milhão; muitas barras de ouro, joias etc.
- [x] [V16] Ouro: cada receptador compra no máximo 3 barras; o resto tem de ir para outros receptadores
- [x] [V16] Notebook da mesa do jogador e da mesa do receptador maiores (um deles está pequeno demais)
- [x] [V20] Mapa novo definitivo: `mapa_novo_2` (substitui `mapa_novo`). A seta do jogador tem de cair exatamente onde ele está: na rua mostra na rua, na calçada mostra na calçada

### Jogo viciante e divertido (pedido de 29/12/2026: sempre ter o que fazer, e quem tem muito dinheiro sempre querer mais)
- [x] [V17] Contratos: 3 missões novas por dia (roubar tal coisa, golpe sem ser visto, golpe contra o relógio, entregar carro), com prêmio e sequência de dias
- [x] [V17] Reputação: sobe a cada golpe, contrato e fuga; cada nível libera algo e aumenta os prêmios; aviso grande ao subir
- [x] [V18] Eventos surpresa na cidade: carro-forte passando, entrega de joias, receptador pagando dobrado num item por algumas horas
- [x] [V20] Encomenda de carros: lista de modelos para roubar e entregar inteiros (quanto menos dano, mais paga)
- [x] [V22] Negócios para comprar (lava-jato, lanchonete, posto, oficina): rendem todo dia, têm melhorias caras e podem ser fiscalizados
- [x] [V22] Golpes grandes com preparação em etapas; coleções e conquistas; luxo caro (mansão, garagem, pintura e motor de carro)
- [x] [V16] Ao ser algemado, a câmera entra no policial e mostra ele por dentro
- [x] [V18] Carros de luxo nos bairros chiques: nas garagens das casas ricas ou parados na calçada (dá para roubar; valem mais)
- [x] [V16] Ao sair do carro que estava dirigindo, mostrar um desenho pequeno de carro no mapa, no lugar onde ele ficou
- [x] [V16] Loja que ele assaltou abordando lembra da roupa: se voltar com a mesma roupa, reconhecem e ligam para a polícia; trocando camisa e calça, não reconhecem
- [x] [V19] Fala de esbarrão na rua: "Ô irmão, olha por onde anda, tá cego?" (tom coloquial de exemplo; talvez mande a própria voz como modelo de ritmo e emoção)
- [x] [V19] Vozes: usar vozes próprias dos personagens, NUNCA a voz do usuário; copiar só o ritmo e a emoção dos áudios que ele mandou (6 exemplos), para ficar mais humano
- [x] [V17] Bater carteira: chegar por trás do NPC e roubar; se ele virar e vir, fala "Que porra é essa? O que pensa que está fazendo?" e grita para alguém ligar para a polícia
- [x] [V17] Guarda de rua: roubando por trás, há chance de pegar a arma dele. Se ele vir o roubo ou o capuz: com arma, saca e manda ajoelhar, senão atira; sem arma, liga pedindo reforço ou corre gritando e chamando os outros guardas de rua
- [x] [V18] Lotérica: salinha com cofre cheio de dinheiro (até 100 mil); só entra pela frente; render todos, pegar a chave da sala com o recepcionista e desligar o alarme no computador dele
- [x] [V18] Ferramentas: qualquer uma abre qualquer porta e cofre, só muda o tempo máximo: maçarico até 10 s, gazua até 25 s, chave de fenda até 30 s, alicate até 40 s (furadeira: 15 s, escolha minha). A broca gigante só abre o cofre do banco, e só ela abre ele
- [x] [V18] Alarme ligado: aciona assim que a porta abre e a polícia chega em até 1 min 30 s (lotérica e demais lugares com alarme). A sala da lotérica abre com a chave ou com ferramenta
- [x] [V16] Policial só manda sair da lixeira quando está na frente dela, não de longe
- [x] [V16] Ao ser algemado, não precisa ir até a viatura: mostra direto a tela de preso
- [x] [V16] Pagar a multa da polícia e a dívida do hospital também com o saldo da conta
- [x] [V16] Lixeira: policiais na frente dela apontando a arma até ele levantar as mãos; um vai e algema; depois todos baixam a arma
- [x] [V17] Sala do cofre da lotérica um pouco maior, com dinheiro somente dentro do cofre (até 100 mil)
- [x] [V17] Trocar as pedras (algumas sem textura) por pedras de um pacote grátis da Fab
- [x] [V20] Mapa novo passa na frente: trocar logo o mapa
- [x] [V17] Grama furando a calçada na frente da lotérica da Vila da Colina (imagem grama_calcada.webp): "fica atento nesses detalhes". Medir a cidade inteira.
- [x] [V17] NPCs robotizados ao andar: "não viram de forma humana, do nada eles dobram e entram nos lugares, corrige isso". Curva suave, virar o corpo aos poucos, nada de dobra seca.
- [x] [V17] Trocar a animação do personagem agachado por "Male Crouch Pose.fbx" (Mixamo).
- [x] [V17] Vasculhar o lixo e achar peças de eletrônicos e sucatas (para craftar gazua, chave de fenda e furadeira improvisadas etc.). No TAB, em cima, aba "CRAFT" mostrando o que pode ser craftado se tiver o material.
      Teclas na lixeira: F vasculha, E se esconde.
- [x] [V17] Tiroteio: os NPCs correm e quem está nos carros acelera, atropelando quem estiver na frente.
- [x] [V17] Corrida do personagem: usar "Standard Run.fbx" (Mixamo).
- [x] [V17] Trocar a TV de tubo por uma LED de 50 polegadas, ocupando 6 espaços na mochila.
- [x] [V17] Agachado parado: o personagem tem que tocar no chão (pés e mão).
- [x] [V17] Pneus dos veículos ainda tortos: deixar retos (medir roda por roda em todos os modelos, parados, andando e no trânsito).
- [x] [V17] Jogador parado na frente de um carro: buzina; se ele não sair, o carro desvia e sai xingando.
- [x] [V17] Casas que dá para roubar: porta nos fundos e janelas transparentes.
- [x] [V17] Camada de colisão por baixo do mapa inteiro (menos rio, lago e mar) para ninguém cair no limbo. Foto: jogador caiu por baixo do Bairro Europa.
- [x] [V17] Pneus: usuário viu um carro passar com os pneus tortos DURANTE o meu teste, depois da correção. O teste rodas17 não pegou: achar o que ele não mede e corrigir.
- [x] [V17] Vender só 2 mochilas, média e grande: a pequena o jogador já tem.
- [x] [V20] Falas que ainda faltam gravar: usar frases curtas (ex.: no esbarrão, "Ei!"), para não demorar
- [x] [V21] Preencher as áreas verdes vazias do mapa (Centro e em volta do lago leste), para ficar como na imagem do usuário
- [x] [V21] (achado nos testes) Jogo lento: câmeras de segurança refaziam a navegação a cada quadro
- [x] [V21] Poder cancelar enquanto arromba ou rouba: "se for arrombando cofre e tá fazendo barulho, cancelo e espero o ouvido baixar, depois continua de onde parou; se for porta, a polícia ou alguém chegar e ver, posso cancelar e fugir"
- [x] [V22] Quando o personagem corre e para, ele desliza: corrigir
- [x] [V22] Agachado parado: usar "Female Crouch Pose.fbx" (Mixamo) no lugar da pose de um joelho no chão
- [x] [V22] Lixeiras: sem dinheiro, e nem sempre têm sucata
- [x] [V23] Rampas dos becos com a ponta no ar (ex.: loja de roupas da Vila da Colina): conferir todas e corrigir
- [x] [V24] Três peças soltas no céu perto da Orla: descobrir e corrigir (conferir a cidade toda)
- [x] [V24] Aba CRAFT: tirar broca gigante, maçarico e placa de colete; ficam gazua, chave de fenda, alicate e furadeira improvisada, feitas na mão, sem bancada
- [x] [V24] Casa comprada aparece no mapa como uma casinha de cor diferente
- [x] [V24] Baús e armários: cada coisa ocupa os seus espaços ("tv, 6 slots, arma, 3 slots, etc...")
- [x] [V24] Não precisa se abaixar para roubar alguém sem ninguém ver
- [x] [V25] De vez em quando NPCs andando sozinhos, indo sentar em banco de praça e etc.
- [x] [V25] "quando tiver roubando, ele fica parado, e o player faz o movimento de procurar"
- [x] [V26] "quando o veículo dobrar, os pneus dianteiros têm que virar para o lado" (carro do jogador, trânsito e viaturas)
- [x] [V27] "deixa os notebooks maiores" (notebooks de roubar em cima das mesas, foto)
- [x] [V27] Salas com dinheiro na mesa maiores (não consegue pegar alguns); mesa com 1 cadeira só, para não atrapalhar
- [x] [V27] "aplica uma animação de agachado que não fique estranho. essa que mandei tá estranho" (trocar a Female Crouch Pose por uma natural, parado e andando)
- [x] [V27] Roubou e foi descoberto: círculo vermelho no local, como antes. Para não ser pego tem que se esconder FORA do círculo: os policiais procuram em todas as lixeiras e moitas dentro da área vermelha. O mesmo para o banco
- [x] [V27] "o computador do pendrive tá do lado contrário, vira ele"
- [x] [V28] Página inicial igual à imagem `pagina_inicial_v28.webp`: "quero assim (apaga os carros e helicóptero, mas mantém tudo) (deixa da forma com aquele movimento suave que nem o atual"
- [x] [V28] Página inicial acompanha a hora: noite quando é noite, dia quando é dia, e chuva quando chove
- [x] [V28] Página inicial: personagem mais claro, visível (print do usuário, de dia)
- [x] [V29] Cartão de crédito com figura de cartão de verdade (hoje aparece a de documentos)
- [x] [V29] Defeito achado no teste: depois do receptador, abrir a mochila com o mouse fora dela largava um item no chão
- [x] Levar para o E: o que o jogo ocupava no C: (jogo instalado e cache da Unreal), para liberar espaço
- [x] Passar o jogo instalado e o cache da Unreal do E: (HD) para o D: (SSD)
- [x] [V30] Câmera do museu flutuando no nada: prender na parede (conferir todas)
- [x] [V30] Carros afundados no asfalto: pneus com colisão no asfalto, sem afundar
- [x] [V30] Museu: obras de arte precisam ser levadas no carro, sem ninguém ver, senão dão a descrição do carro para a polícia; mochila pequena leva 1 quadro ou jarro por vez, a grande até 3 (média: 2)
- [x] [V31] Bairro circular de mansões fechado por muros: mansões enormes com piscina, garagem grande, máquina de comida/água, caixa eletrônico (mesma regra dos outros), 5 armários liberados e 3 baús, bancada etc. Preço: 5 milhões cada
- [x] [V31] Na garagem da mansão, personalizar os carros: mudar a cor, colocar rodão, neon embaixo, peças etc.
- [x] [V31] Pegar assets grátis de peças personalizáveis e de veículos de luxo (tipo Ferrari, Lamborghini)
Direção do jogo (31/12/2026): três pilares, roubar, administrar o próprio império e viver na cidade. Melhor 15 atividades bem feitas, com variações e imprevistos, do que 100 repetitivas; não preencher cada metro.
- [x] [V32] Casas com interiores exploráveis e diferentes entre si: algumas com objetos valiosos, segredos e histórias
- [x] [V32] Objetivos que não dependem de dinheiro: carros, roupas, propriedades, troféus e itens raros
- [x] [V33] NPCs com rotina: ir trabalhar, fazer compras, passear, dirigir, frequentar estabelecimentos
- [x] [V33] Cidade muda com o progresso: mais policiamento em algumas áreas, lojas trocam de dono, NPCs novos, atividades novas, eventos só de noite, regiões mais movimentadas em certos horários
- [x] [V31] (achado nos testes) dois carros do trânsito às vezes ficam um dentro do outro quando param: medir e corrigir.
- [x] [V31] Decidido: mansões no miolo da estrada redonda do sudoeste (centro 213, 858 m; livre ~140 x 100 m). Usuário aprovou baixar do Sketchfab (GLB, CC-BY): 7ad3bfb2bd7449c19698fc7d0592a601, 6e6ba576a294439c8b94f17e042f3945 (Han66st), 0770b1eb9bdf420d8fa1202a46b552ec (dsm350), 6dd4ae19c454414d9eed2bc524515d78 (DanielZhabotinsky), 286627b6ee2a4c09ad3e008713f2daa6 e 61834dfc0ef444e8a41e10477dd5318c (DevPoly3D). Guardar em Ferramentas/modelos/original.
- [x] [V31] Testemunha da obra de arte: descreve o carro mas não pegou o telefone em 9 s no arte30: rever.
- [x] [V34] "ta ridiculo a posição andando agachado, corrige isso logo"
- [x] [V34] Desmanche vira "Oficina clandestina", como uma loja, com funcionário dentro: paro em cima do círculo dentro da oficina, falo com o NPC e ele paga pelo carro
- [x] [V34] Arrombar: apertar e segurar E para escolher com o que usar (gazua, chave de fenda, furadeira etc.)
- [x] [V34] Loja de roupas não está comprando (botão Comprar do PROVADOR); mochilas média e grande vendidas somente aqui ou na internet
- [x] [V34] Lixeiras estão do lado errado: desvirar todas
- [x] [V34] Grama do condomínio está mexendo: deixar parada
- [x] [V35] Portão na entrada do condomínio: só abre com carro de morador roubado, E no carro pelo lado de dentro (controle)
- [x] [V35] Pular no muro e agarrar: S solta, ESPAÇO sobe e pula para o outro lado
- [x] [V35] Mais condomínios pelo mapa
- [x] [V34] Energético na pizzaria e hamburgueria; máquina de bebidas no canto de dentro (água, refrigerante, suco, energético)
- [x] [V34] Casa do receptador: só abre a porta da casa, não a da garagem
- [x] [V36] Muro: usar "Climbing.fbx" para subir e "Hard Landing.fbx" para aterrissar (Mixamo, D:\Downloads)
- [x] [V36] Muro: ao agarrar, as mãos certinhas no canto de cima do muro
- [x] [V36] Portas de garagem das casas abrem para cima; nas casas que não são do jogador, só abrem por dentro, no carro, com E (como nos condomínios)
- [x] [V37] Andando agachado ele fica jogando o braço: corrigir
- [x] [V37] Muro: ele não segura no muro para pular (foto: mãos no ar, abaixo da beirada, corpo de lado)
- [x] [V37] Mochilas média e grande viram bolsas de viagem (duffel) iguais à imagem; na compra dá para escolher outras cores
- [x] [V37] Pistola errada na mão; ao mirar agachado ele levanta: não é para levantar
- [x] [V37] Duas portas para o mesmo cômodo: deixar uma
- [x] [V37] Direção ruim nas curvas: mais fluida e dobrar melhor
- [x] [V38] Carro bugando nas coisas: travou no poste. Corrigir batida em tudo (poste, muro, árvore, carro)
- [x] [V39] Pistola atravessa a mão (agachado, arma baixa): corrigir
- [x] [V39] Lixeira: o lado 1 (da pichação) virado para a parede; colocar também containers verdes (Fab grátis)
- [x] [V39] Carro com a porta aberta mostra preto dentro: mostrar os bancos
- [x] [V39] Carro deslizando quando dobra: fluido, sem escorregar
- [x] [V39] Pegar arma mesmo já tendo uma igual, se houver espaço na mochila
- [x] [V39] Sucata só na lixeira, de nenhuma outra forma
- [x] [V39] Coisas aleatórias dentro das lojinhas, não as mesmas nos mesmos lugares
- [x] [V39] Cardápio: pizza com foto de hambúrguer (pôr uma fatia de pizza); "Sanduíche" vira "Misto quente"
- [x] [V40] "o carro que comprei ta aparecendo em todas as garagens das minhas casas, coloca so na que eu comprei e pronto, nao aparece em outra"
- [x] [V40] "estou tentando abrir o porta malas do meu carro e nao deixa, corrige isso tambem" (aviso "Suas coisas estão no porta-malas do outro carro."): cada carro com o seu porta-malas (imagem v40_portamalas)
- [x] [V41, feito na 40] "o carro na curva ainda parece deslizar, procura na Fab um sistema de dirigir veiculo e aplica em todos os carros"
      [V41] "mas so quero o sistema de direção dele e de dirigir sem erro, nao quero os carros dele"
