# Pedidos em andamento (lista de 28/12/2026)

Imagens em `Pedidos_imagens/`. Marcar [x] só depois de testado jogando e publicado.

## V15 (fechar)
- [ ] Policiais abrem a porta e saem da viatura; cerco atrás do carro; na prisão só quem conduz abre e fecha, os outros se afastam
- [ ] Broca gigante: só a ponta gira, faíscas e som
- [ ] Teto da delegacia piscando; porta do cofre abre para a direita sem encostar na parede
- [ ] Sair do carro sem colete; capuz sem piscar roupa de polícia; sentar no banco, não no chão
- [ ] Cabeça dos NPCs ainda sai do carro (`rua_carros`: sedã vermelho)
- [ ] Pneus tortos em alguns carros (`pneus`: picape vermelha)
- [ ] Não roubar através da parede: só por dentro da loja e de frente ao item (`parede`: "Abrir o cofre" do lado de fora)

## V16: trânsito e polícia
- [ ] Vários carros juntos, um dentro do outro (`rua_carros`)
- [ ] Carros não aparecem do nada nem viram do nada / fazem curva estranha
- [ ] Viram o jogador entrar no esconderijo: vão lá e algemam. Lixeira: levantam a tampa, tiram e algemam. Moita: apontam a arma e mandam sair; se não sair, chegam perto, tiram e algemam
- [ ] Não viram onde se escondeu: procuram e passam direto
- [ ] Fim da busca: não somem; vão até a viatura, abrem a porta, entram e saem dirigindo

## V17: bolso, cartão, notebook, sucata e bancada
- [ ] Chegar por trás de NPC (parado, em fila ou andando), sem modo roubo, E: animação andando e metendo a mão no bolso/bolsa; tira celular, dinheiro, cartão de crédito etc.
- [ ] Notebook no canto do balcão do receptador: põe o pendrive e o saldo roubado vai para a conta
- [ ] Site de compras: abaixo, "Cartão da vítima" com saldo; clicar seleciona e paga com ele; se faltar, completa com o do jogador
- [ ] 6 espaços separados "Sucata" (eletrônica, metálica, normal), ganhas ao arrombar cofre, alarme ou porta com ferramenta
- [ ] Bancada: materiais baratos e sucata para gazua, alicate, furadeira e chave de fenda improvisados, broca grande, maçarico e outros
- [ ] Maçarico abre cofre pequeno muito mais rápido

## V18: barulho e alarme
- [ ] Furadeira faz muito barulho, NPCs ouvem mais fácil
- [ ] Orelha vai ficando vermelha; no vermelho o NPC diz "Mas que barulho é esse?", vai até o barulho, abre a porta e, se vir o jogador, grita "Que porra é essa? Socorro, polícia!" e liga
- [ ] Porta dos fundos abre com chave de fenda, gazua ou furadeira; furadeira deixa quem passa desconfiado; quem vê o arrombamento corre e liga
- [ ] Defeito visual do alarme (negócio verde passando)

## V19: loja de roupas
- [ ] Círculo no chão; em cima dele, E: jogador de braços abertos, roupa troca em tempo real; "Comprar" embaixo sai do modo
- [ ] 4 categorias em sequência: TOUCA/MÁSCARA, CAMISA, CALÇA, SAPATO; cada uma abre modelos e cores com valor; escolher, volta e segue
- [ ] Touca aparece no personagem, mas nenhum NPC vê (só o jogador)
- [ ] Máscaras de palhaço etc., no estilo de Payday (desenho próprio)

## V20: mapa
- [ ] Trocar o mapa do jogo pelo da imagem `mapa_novo`
- [ ] M: marcadores em cima dos locais (casa, loja de armas, banco, pizzaria...)
- [ ] Minimapa redondo e menor

## V21: estabelecimentos e casas
- [ ] Paredes mais altas (câmera não bugar), salas e corredores maiores
- [ ] Mais estabelecimentos nos bairros; várias casas para roubar
- [ ] Itens com valor diferente por bairro; alguns cofres com 15% de chance de arma sem munição

## V22: casas e imobiliária
- [ ] Armário, baú e bancada vão direto para o lugar certo, com holograma antes da compra
- [ ] Limite padrão: 2 baús, ou 2 armários, ou 1 e 1; mais, só com outra casa
- [ ] Imobiliária: escolhe o padrão, mostra os bairros com uns 10 pontos verdes nas casas disponíveis; compra e marca no mapa com a cor da classe
- [ ] Baixa (vermelho, mais perigoso): como está, grátis no começo
- [ ] Média (amarelo, até 400 mil): sala, cozinha sem máquina, garagem, 2 armários e 2 baús
- [ ] Alta (azul, até 800 mil): sala, cozinha com máquina de água e comida, bancada, caixa eletrônico (só saque e depósito, não rouba), quarto com cama, garagem para 1 carro, 3 armários e 2 baús
- [ ] Elite (verde, média 1,2 milhão, varia pela proximidade de lojas/lotéricas): caixa eletrônico (só saque e depósito), 3 armários, 3 baús, bancada, sala, cozinha com máquina, garagem para 2 carros lado a lado, quarto com cama grande

# Pedidos de 29/12/2026 (a versão em que entram está entre colchetes)

- [ ] [V15] Motorista no meio do carro e com a cabeça para fora; pneus tortos (`motorista_meio`, `motorista_meio2`)
- [ ] [V15] Luz do farol arrastando no chão debaixo do carro (`farol_chao`)
- [ ] [V15] Pegar item através da parede (`parede_item`); animação de pegar: Picking Up Object.fbx
- [ ] [V15] Trocar animações: agachado parado (Crouching Idle), agachado andando (Crouched Walking (1)), andar (Walking), correr (Fast Run)
- [ ] [V15] Câmera livre no mouse: ao correr ela gira sozinha para um lado
- [ ] [V15] Armário não agrupa itens iguais (`armario`)
- [ ] [V15] Loja diz que abre às 6h e às 6:06 continua fechada (`loja_6h`)
- [ ] [V15] Recarregar, comer, beber, bandagem: continua andando, só mais lento
- [ ] [V15] Dentro de prédio ninguém abre guarda-chuva (`banco_noite`)
- [ ] [V16] Área vermelha fixa no local do roubo, não segue o jogador; escondido dentro dela a polícia acha; precisa sair dela (`area_vermelha`)
- [ ] [V16] Só pode se esconder se o policial não estiver vendo; se vir entrar na lixeira ou moita, manda sair; não saindo, tira e algema (na moita, só algema)
- [ ] [V16] Correr da polícia: eles atiram
- [ ] [V16] Levar tiro: mostra o impacto, sangra e o jogador geme
- [ ] [V16] Som do motor ao dirigir (procurar sons de carro gratuitos)
- [ ] [V16] De máscara dentro de estabelecimento: já ligam para a polícia
- [ ] [V17] Mochila nova (`mochila_nova`): sem a roda; mochila e colete em quadros pequenos; fileira "Ferramentas"; grade só com o que foi roubado; sem a lista Gazuas/Furadeiras/Alicates/Brocas
- [ ] [V17] 6 espaços um pouco afastados: 1 pistola, 2 fuzil, 3 e 4 água ou comida, 5 bandagem, 6 placas
- [ ] [V17] Arrastar para fora da mochila joga o item no chão
- [ ] [V17] Broca grande sai da venda, só fabricando
- [ ] [V17] Comida: hambúrguer 28 (35% fome), sanduíche 40 (55%), pizza 70 (45%), batata frita 25 (15%), água 15 (60% sede), refrigerante 8 (25% sede), energético 70 (10% sede e 9 s correndo sem gastar estamina)
- [ ] [V17] Ferragens: alicate corta-aço 100, furadeira 500, gazua 30, chave de fenda 35
- [ ] [V17] Internet: alicate corta-aço 180, furadeira 700, gazua 60, chave de fenda 75, pendrive 200; o resto fica como está
- [ ] [V17] Dinheiro das lojas pelo horário: uns 1000 ao abrir até 8000 no fim do dia, aleatório; valor dos itens sem exagero
- [ ] [V18] Banco fecha 19h e abre 8h, com porta grande (`banco_noite`)
- [ ] [V18] Lotérica diferente: balcões, caixas eletrônicos na lateral de dentro, filas com separação; na hora de abrir um funcionário chega, levanta a porta e vai ao balcão, depois as pessoas chegam aos poucos
- [ ] [V18] Banco e lotérica: ao abordar o segurança, todos os civis deitam (Fallen Idle.fbx); guarda não algemado chama a polícia mais rápido
- [ ] [V18] Tirar todas as moitas ao redor do banco; esconderijos só longe
- [ ] [V18] Calçada ligando a rua à casa, na altura da rua, sem degrau; frente dos estabelecimentos toda calçada (`frente_calcada`)
- [ ] [V18] Dormir na cama de casa a partir das 20h com E; acorda às 7h, gastando um pouco de comida e sede
- [ ] [V19] Vozes ainda robotizadas em alguns NPCs; as boas estão lentas
- [ ] [V16] Cofre do banco: tudo lá dentro é roubável; dinheiro até 1,5 milhão; muitas barras de ouro, joias etc.
- [ ] [V16] Ouro: cada receptador compra no máximo 3 barras; o resto tem de ir para outros receptadores
- [ ] [V16] Notebook da mesa do jogador e da mesa do receptador maiores (um deles está pequeno demais)
- [ ] [V20] Mapa novo definitivo: `mapa_novo_2` (substitui `mapa_novo`). A seta do jogador tem de cair exatamente onde ele está: na rua mostra na rua, na calçada mostra na calçada

### Jogo viciante e divertido (pedido de 29/12/2026: sempre ter o que fazer, e quem tem muito dinheiro sempre querer mais)
- [ ] [V17] Contratos: 3 missões novas por dia (roubar tal coisa, golpe sem ser visto, golpe contra o relógio, entregar carro), com prêmio e sequência de dias
- [ ] [V17] Reputação: sobe a cada golpe, contrato e fuga; cada nível libera algo e aumenta os prêmios; aviso grande ao subir
- [ ] [V18] Eventos surpresa na cidade: carro-forte passando, entrega de joias, receptador pagando dobrado num item por algumas horas
- [ ] [V20] Encomenda de carros: lista de modelos para roubar e entregar inteiros (quanto menos dano, mais paga)
- [ ] [V22] Negócios para comprar (lava-jato, lanchonete, posto, oficina): rendem todo dia, têm melhorias caras e podem ser fiscalizados
- [ ] [V22] Golpes grandes com preparação em etapas; coleções e conquistas; luxo caro (mansão, garagem, pintura e motor de carro)
- [ ] [V16] Ao ser algemado, a câmera entra no policial e mostra ele por dentro
- [ ] [V18] Carros de luxo nos bairros chiques: nas garagens das casas ricas ou parados na calçada (dá para roubar; valem mais)
- [ ] [V16] Ao sair do carro que estava dirigindo, mostrar um desenho pequeno de carro no mapa, no lugar onde ele ficou
