# -*- coding: utf-8 -*-
"""IDIOMAS da tela: portugues | ingles | espanhol, uma frase por linha. O jogo e escrito em portugues; hud.bp (Tr) troca na hora de desenhar.
Frase nova no jogo: acrescente aqui e rode 2_blueprints.py com $env:SO='hud'. Espacos nas pontas contam (use _ no lugar deles).
As falas gravadas ficam em sons/1_vozes.py."""
T = '''
Arrombar a porta reforçada|Break the reinforced door|Forzar la puerta reforzada
Arrombar a porta|Break the door open|Forzar la puerta
Abrir o cadeado|Open the padlock|Abrir el candado
Abrir a sala do cofre|Open the vault room|Abrir la sala de la caja fuerte
Abrir a porta do corredor|Open the corridor door|Abrir la puerta del pasillo
Abrir o armário trancado|Open the locked cabinet|Abrir el armario cerrado
Desligar o alarme no computador|Disable the alarm on the computer|Desactivar la alarma en el ordenador
com a chave: na hora|with the key: instantly|con la llave: al instante
precisa de uma ferramenta|you need a tool|necesitas una herramienta
Precisa de uma ferramenta: gazua, chave de fenda, alicate, furadeira ou maçarico|You need a tool: lockpick, screwdriver, bolt cutter, drill or blowtorch|Necesitas una herramienta: ganzúa, destornillador, cizalla, taladro o soplete
Chave da sala do cofre|Vault room key|Llave de la sala de la caja fuerte
+ Chave da sala do cofre desta lotérica|+ Vault room key of this lottery shop|+ Llave de la sala de la caja fuerte de esta lotería
Revistar o recepcionista|Search the receptionist|Registrar al recepcionista
Gazua|Lockpick|Ganzúa
Gazua (portas e cofres: até 25 s)|Lockpick (doors and safes: up to 25 s)|Ganzúa (puertas y cajas: hasta 25 s)
Furadeira (portas e cofres: até 15 s)|Drill (doors and safes: up to 15 s)|Taladro (puertas y cajas: hasta 15 s)
Alicate (portas e cofres: até 40 s)|Bolt cutter (doors and safes: up to 40 s)|Cizalla (puertas y cajas: hasta 40 s)
Maçarico (portas e cofres: até 10 s)|Blowtorch (doors and safes: up to 10 s)|Soplete (puertas y cajas: hasta 10 s)
Chave de fenda (portas e cofres: até 30 s)|Screwdriver (doors and safes: up to 30 s)|Destornillador (puertas y cajas: hasta 30 s)
Broca gigante (só o cofre do banco)|Giant drill (bank vault only)|Broca gigante (solo la bóveda del banco)
Abre porta e cofre comum|Opens doors and common safes|Abre puertas y cajas comunes
em até 25 segundos.|in up to 25 seconds.|en hasta 25 segundos.
em até 15 segundos.|in up to 15 seconds.|en hasta 15 segundos.
em até 40 segundos.|in up to 40 seconds.|en hasta 40 segundos.
em até 10 segundos.|in up to 10 seconds.|en hasta 10 segundos.
do banco. Só serve lá.|of the bank. Only works there.|del banco. Solo sirve allí.
Abre tudo em até 30 segundos.|Opens it in up to 30 seconds.|Abre en hasta 30 segundos.
Duas viram uma gazua.|Two make a lockpick.|Dos hacen una ganzúa.
Dormir até as 7h e salvar|Sleep until 7am and save|Dormir hasta las 7h y guardar
Fechado: abre às 8h|Closed: opens at 8am|Cerrado: abre a las 8h
Fechado. O horário é das 8h às 19h|Closed. Opening hours are 8am to 7pm|Cerrado. El horario es de 8h a 19h
Ainda é cedo para dormir. Volte depois das 20h|It is too early to sleep. Come back after 8pm|Aún es temprano para dormir. Vuelve después de las 20h
Não dá para dormir com a polícia atrás de você|You can't sleep with the police after you|No puedes dormir con la policía detrás de ti
7h da manhã: você dormiu e o jogo foi salvo|7am: you slept and the game was saved|7 de la mañana: dormiste y el juego se guardó
Malote do carro-forte: R$ |Armored truck cash: R$ |Dinero del camión blindado: R$ 
. A polícia foi avisada!|. The police have been called!|. ¡La policía fue avisada!
EVENTO: um carro-forte está passando pela cidade. Veja no mapa|EVENT: an armored truck is crossing the city. Check the map|EVENTO: un camión blindado cruza la ciudad. Mira el mapa
EVENTO: a joalheria recebeu uma entrega de joias. Veja no mapa|EVENT: the jewelry store got a delivery. Check the map|EVENTO: la joyería recibió una entrega. Mira el mapa
EVENTO: um receptador paga o dobro por: |EVENT: a fence is paying double for: |EVENTO: un perista paga el doble por: 
O carro-forte foi embora|The armored truck is gone|El camión blindado se fue
A entrega de joias já foi guardada|The jewelry delivery has been put away|La entrega de joyas ya fue guardada
O receptador parou de pagar o dobro|The fence stopped paying double|El perista dejó de pagar el doble
CARRO-FORTE|ARMORED TRUCK|CAMIÓN BLINDADO
ENTREGA DE JOIAS|JEWELRY DELIVERY|ENTREGA DE JOYAS
PAGA O DOBRO|PAYS DOUBLE|PAGA EL DOBLE
Você despistou a polícia, mas ela conhece a sua roupa: troque a camisa e a calça na loja|You lost the police, but they know your outfit: change shirt and pants at the store|Despistaste a la policía, pero conoce tu ropa: cambia camisa y pantalón en la tienda
A polícia conhece a sua roupa: troque a camisa e a calça|The police know your outfit: change your shirt and pants|La policía conoce tu ropa: cambia la camisa y el pantalón
A polícia ainda reconhece você: troque a calça|The police still recognize you: change your pants|La policía aún te reconoce: cambia el pantalón
A polícia ainda reconhece você: troque a camisa|The police still recognize you: change your shirt|La policía aún te reconoce: cambia la camisa
Falta trocar a calça: a polícia ainda reconhece você|Change your pants too: the police still recognize you|Falta cambiar el pantalón: la policía aún te reconoce
Falta trocar a camisa: a polícia ainda reconhece você|Change your shirt too: the police still recognize you|Falta cambiar la camisa: la policía aún te reconoce
Troque a camisa e a calça para a polícia não reconhecer você|Change shirt and pants so the police won't recognize you|Cambia camisa y pantalón para que la policía no te reconozca
Clique na peça para vestir|Click an item to try it on|Haz clic en una prenda para probarla
Experimentar roupas|Try on clothes|Probarse ropa
Sair sem comprar|Leave without buying|Salir sin comprar
PROVADOR|FITTING ROOM|PROBADOR
Touca/Máscara|Hood/Mask|Pasamontañas/Máscara
Escolher|Choose|Elegir
Touca nova! Ela aparece quando você liga o modo roubo (G)|New hood! It shows when you turn on robbery mode (G)|¡Pasamontañas nuevo! Aparece al activar el modo robo (G)
Touca preta|Black balaclava|Pasamontañas negro
Touca vermelha|Red balaclava|Pasamontañas rojo
Máscara de palhaço|Clown mask|Máscara de payaso
Máscara de caveira|Skull mask|Máscara de calavera
Máscara de demônio|Demon mask|Máscara de demonio
Máscara de coelho|Rabbit mask|Máscara de conejo
Clássica, de lã.|Classic, made of wool.|Clásico, de lana.
De lã, bem chamativa.|Wool, very flashy.|De lana, muy llamativo.
Sorriso de circo.|Circus smile.|Sonrisa de circo.
Osso velho e um dente de ouro.|Old bone and a gold tooth.|Hueso viejo y un diente de oro.
Chifres e presas.|Horns and fangs.|Cuernos y colmillos.
Orelhas grandes, uma dobrada.|Big ears, one folded.|Orejas grandes, una doblada.
Cobre o rosto todo.|Covers the whole face.|Cubre toda la cara.
Aparece no modo roubo.|Shows in robbery mode.|Aparece en el modo robo.
Camisas|Shirts|Camisas
Calças|Pants|Pantalones
Sapatos|Shoes|Zapatos
Mochilas|Backpacks|Mochilas
PEGAR TUDO   (E)|TAKE ALL   (E)|TOMAR TODO   (E)
Camisa azul|Blue shirt|Camisa azul
Camisa branca|White shirt|Camisa blanca
Camisa xadrez|Plaid shirt|Camisa a cuadros
Camisa preta|Black shirt|Camisa negra
Camisa verde-militar|Army green shirt|Camisa verde militar
Camisa listrada|Striped shirt|Camisa a rayas
Jeans escuro|Dark jeans|Vaquero oscuro
Calça bege|Beige pants|Pantalón beige
Jeans azul|Blue jeans|Vaquero azul
Calça preta|Black pants|Pantalón negro
Calça marrom|Brown pants|Pantalón marrón
Calça social cinza|Gray dress pants|Pantalón de vestir gris
Sapato preto|Black shoes|Zapatos negros
Sapato marrom|Brown shoes|Zapatos marrones
Sapato branco|White shoes|Zapatos blancos
Sapato vinho|Burgundy shoes|Zapatos burdeos
Azul-clara, de botão.|Light blue, button-up.|Azul claro, con botones.
Branca, de botão.|White, button-up.|Blanca, con botones.
Xadrez vermelha.|Red plaid.|A cuadros rojos.
Toda preta.|All black.|Toda negra.
Verde-militar.|Army green.|Verde militar.
Branca com listras azuis.|White with blue stripes.|Blanca con rayas azules.
Jeans azul-escuro.|Dark blue jeans.|Vaquero azul oscuro.
De sarja, clara.|Light twill.|De sarga, claro.
Jeans azul clássico.|Classic blue jeans.|Vaquero azul clásico.
De sarja, marrom.|Brown twill.|De sarga, marrón.
Cinza, de corte social.|Gray, formal cut.|Gris, de corte formal.
De couro preto.|Black leather.|De cuero negro.
De couro marrom.|Brown leather.|De cuero marrón.
De couro branco.|White leather.|De cuero blanco.
De couro vinho.|Burgundy leather.|De cuero burdeos.
Combina com tudo.|Goes with everything.|Combina con todo.
Leve e confortável.|Light and comfortable.|Ligero y cómodo.
Bom com calça clara.|Good with light pants.|Bueno con pantalón claro.
Leve, bom para o calor.|Light, good for the heat.|Ligero, bueno para el calor.
Pacote com 60 balas|Pack of 60 rounds|Paquete de 60 balas
Pacote com 30 cartuchos|Pack of 30 shells|Paquete de 30 cartuchos
E   Assaltar|E   Mug|E   Asaltar
vestindo|wearing|puesta
Roupa nova! A polícia não reconhece mais você|New outfit! The police no longer recognize you|¡Ropa nueva! La policía ya no te reconoce
Roupa nova! A antiga ficou na loja|New outfit! The old one stayed at the store|¡Ropa nueva! La vieja quedó en la tienda
A POLÍCIA FOI CHAMADA e sabe como você está vestido!|THE POLICE WERE CALLED and know what you are wearing!|¡LLAMARON A LA POLICÍA y sabe cómo vas vestido!
Um policial está olhando a sua roupa: saia da vista dele|An officer is staring at your outfit: get out of sight|Un policía está mirando tu ropa: sal de su vista
Uma viatura reconheceu a sua roupa: saia da vista dela|A patrol car recognized your outfit: get out of sight|Una patrulla reconoció tu ropa: sal de su vista
Discreta, para o dia a dia.|Discreet, for every day.|Discreta, para el día a día.
Leve, boa para o calor.|Light, good for the heat.|Ligera, buena para el calor.
Chama um pouco a atenção.|Draws a bit of attention.|Llama un poco la atención.
Some bem no escuro.|Blends into the dark.|Se pierde en la oscuridad.
Resistente, de trabalho.|Tough work clothes.|Resistente, de trabajo.
Para parecer gente séria.|To look respectable.|Para parecer gente seria.
Munição para pistola|Pistol ammo|Munición de pistola
Cartucho de escopeta|Shotgun shells|Cartuchos de escopeta
Munição para fuzil|Rifle ammo|Munición de fusil
Munição guardada: +|Ammo stored: +|Munición guardada: +
MUNIÇÕES|AMMO|MUNICIONES
Clique para comprar|Click to buy|Clic para comprar
Pressione ESC para sair|Press ESC to leave|Pulsa ESC para salir
Comprar|Buy|Comprar
Pagar|Pay|Pagar
Fazer|Make|Hacer
Recolher|Pick up|Recoger
Você tem:_|You have:_|Tienes:_
comprado|owned|comprado
é sua|yours|es tuya
Fazer gazua|Make lockpick|Hacer ganzúa
Fazer broca gigante|Make giant drill|Hacer broca gigante
Recolher a bancada|Pick up the workbench|Recoger el banco
Guarda a bancada na mochila|Puts it in your backpack|Lo guarda en la mochila
Precisa de 2 chaves de fenda|Needs 2 screwdrivers|Necesita 2 destornilladores
1 furadeira, 3 chaves e 4 alicates|1 drill, 3 drivers and 4 cutters|1 taladro, 3 llaves y 4 cizallas
Pagar a multa|Pay the fine|Pagar la multa
Pagar a dívida do hospital|Pay the hospital debt|Pagar la deuda del hospital
Pague para levar o carro|Pay to take your car|Paga para llevarte el coche
de volta.|back.|de vuelta.
Casa com garagem,|House with garage,|Casa con garaje,
cama e notebook.|bed and laptop.|cama y portátil.
Balconista: Ei! Sai daí agora, senão eu vou chamar a polícia!|Clerk: Hey! Get out of there now, or I'm calling the police!|Dependiente: ¡Eh! ¡Sal de ahí ahora, o llamo a la policía!
Segurança: Ei, você! Área restrita! Volta agora!|Guard: Hey, you! Restricted area! Go back now!|Guardia: ¡Eh, tú! ¡Zona restringida! ¡Regresa ahora!
DE JOELHOS!  Segure Q para responder|ON YOUR KNEES!  Hold Q to answer|¡DE RODILLAS!  Mantén Q para responder
Só funcionários podem entrar aqui|Staff only|Solo empleados
Abre portas, armários e cofres,|Opens doors, cabinets and safes,|Abre puertas, armarios y cajas,
mas demora mais.|but takes longer.|pero tarda más.
Para caixas eletrônicos, cofres|For ATMs, small safes|Para cajeros, cajas pequeñas
pequenos e portas reforçadas.|and reinforced doors.|y puertas reforzadas.
Corta cadeados em segundos.|Cuts padlocks in seconds.|Corta candados en segundos.
A única que fura o cofre|The only one that drills|La única que perfora
enorme do banco.|the huge bank vault.|la enorme bóveda del banco.
Servem para criar ferramentas|Used to craft tools|Sirven para crear herramientas
na bancada.|at the workbench.|en el banco de trabajo.
Uma arma básica, confiável|A basic, reliable weapon|Un arma básica, fiable
para situações de emergência.|for emergencies.|para emergencias.
Muito forte de perto,|Very strong up close,|Muy fuerte de cerca,
fraca de longe.|weak at a distance.|débil de lejos.
Tiro rápido e muito dano,|Fast fire and high damage,|Disparo rápido y mucho daño,
até de longe.|even at a distance.|incluso de lejos.
Dois pentes para cada arma.|Two magazines per weapon.|Dos cargadores por arma.
Protege pouco: aguenta|Light protection: takes|Protege poco: aguanta
alguns tiros.|a few shots.|algunos tiros.
Cura 20% da vida.|Heals 20% health.|Cura 20% de la vida.
Mata um pouco da fome.|Eases some hunger.|Quita un poco el hambre.
Mata a sede.|Quenches thirst.|Quita la sed.
Mata um pouco da sede|Eases some thirst|Quita un poco la sed
e da fome.|and hunger.|y el hambre.
Ensina a fazer ligação|Teaches you to|Enseña a puentear
direta em carros.|hotwire cars.|coches.
Móvel para criar gazua|Furniture to craft lockpicks|Mueble para crear ganzúas
e broca gigante.|and giant drills.|y brocas gigantes.
Simples e econômico.|Simple and economical.|Simple y económico.
Forte e boa para carga.|Strong, good for cargo.|Fuerte y buena para carga.
Baixo e muito rápido.|Low and very fast.|Bajo y muy rápido.
Grande, forte e confortável.|Big, strong and comfortable.|Grande, fuerte y cómodo.
Leva mais coisas|Carries more|Lleva más cosas
que a pequena.|than the small one.|que la pequeña.
A maior de todas:|The biggest one:|La mayor de todas:
cabe até uma TV.|even a TV fits.|cabe hasta una TV.
Cura 60% da vida.|Heals 60% health.|Cura 60% de la vida.
O mais rápido para abrir|The fastest way to open|El más rápido para abrir
caixas e cofres.|ATMs and safes.|cajeros y cajas.
Abre um cofre pequeno.|Opens a small safe.|Abre una caja pequeña.
Prendem quem se rendeu.|Restrain whoever surrendered.|Sujetan a quien se rindió.
Cada uma serve uma vez.|Each works once.|Cada una sirve una vez.
Mata metade da fome.|Eases half your hunger.|Quita la mitad del hambre.
O que mais mata a fome.|The most filling food.|Lo que más quita el hambre.
Mata bem a sede.|Quenches thirst well.|Quita bien la sed.
Mata a sede e um pouco|Quenches thirst and eases|Quita la sed y un poco
da fome.|hunger a little.|el hambre.
Mata um pouco da sede.|Eases some thirst.|Quita un poco la sed.
Protege bem: aguenta|Good protection: takes|Protege bien: aguanta
o dobro do leve.|twice the light one.|el doble del ligero.
A maior proteção|The best protection|La mayor protección
que existe.|there is.|que existe.
Conserta uma barra|Repairs one bar|Repara una barra
do seu colete.|of your vest.|de tu chaleco.
Com duas você faz|With two you make|Con dos haces
uma gazua na bancada.|a lockpick at the workbench.|una ganzúa en el banco.
Invade computadores e leva|Hacks computers and takes|Invade computadoras y lleva
o dinheiro da conta da loja.|the shop's account money.|el dinero de la tienda.
Guarda suas coisas em casa.|Stores your things at home.|Guarda tus cosas en casa.
Depois de ler, a gazua|After reading, the lockpick|Tras leerlo, la ganzúa
abre tudo mais rápido.|opens everything faster.|abre todo más rápido.
Depois de ler, seus passos|After reading, your steps|Tras leerlo, tus pasos
fazem menos barulho.|make less noise.|hacen menos ruido.
Dois pentes: 24 balas|Two magazines: 24 pistol|Dos cargadores: 24 balas
de pistola.|rounds.|de pistola.
12 cartuchos vermelhos|12 red shells|12 cartuchos rojos
para a escopeta.|for the shotgun.|para la escopeta.
Dois pentes: 60 balas|Two magazines: 60 rifle|Dos cargadores: 60 balas
de fuzil.|rounds.|de fusil.
Vender tudo da mochila|Sell everything in the backpack|Vender todo lo de la mochila
MERCADO NEGRO|BLACK MARKET|MERCADO NEGRO
VENDAS|SALES|VENTAS
VENDER___R$_|SELL___R$_|VENDER___R$_
Vendido: R$_|Sold: R$_|Vendido: R$_
Clique nas coisas para escolher o que vender|Click items to choose what to sell|Haz clic en las cosas para elegir qué vender
Você não trouxe nada na mochila para vender|You brought nothing in your backpack to sell|No trajiste nada en la mochila para vender
ESC ou botão direito: volta|ESC or right click: back|ESC o clic derecho: volver
Falar com o agente|Talk to the officer|Hablar con el agente
DELEGACIA DE POLÍCIA|POLICE STATION|COMISARÍA
Pagar a multa   R$_|Pay the fine   R$_|Pagar la multa   R$_
Você não tem multa para pagar|You have no fine to pay|No tienes ninguna multa que pagar
Multa paga|Fine paid|Multa pagada
Você saiu sem nada. Pague a multa ao agente, dentro da delegacia: R$_|You left with nothing. Pay the fine to the officer inside the police station: R$_|Saliste sin nada. Paga la multa al agente, dentro de la comisaría: R$_
(Área perigosa)|(Dangerous area)|(Zona peligrosa)
(Área tranquila)|(Quiet area)|(Zona tranquila)
Segunda-feira|Monday|Lunes
Terça-feira|Tuesday|Martes
Quarta-feira|Wednesday|Miércoles
Quinta-feira|Thursday|Jueves
Sexta-feira|Friday|Viernes
Sábado|Saturday|Sábado
Domingo|Sunday|Domingo
Fazer gazua:|Make lockpick:|Hacer ganzúa:
2 chaves de fenda|2 screwdrivers|2 destornilladores
Fazer broca gigante, que abre cofre de banco|Make giant drill, opens bank vaults|Hacer broca gigante, abre bóvedas de banco
precisa: 1 furadeira|needs: 1 drill|necesita: 1 taladro
3 chaves de fenda|3 screwdrivers|3 destornilladores
4 alicates|4 bolt cutters|4 cizallas
Recolher a bancada para a mochila|Pick up the workbench|Recoger el banco de trabajo
Invadindo a conta do estabelecimento|Hacking the shop's account|Hackeando la cuenta del local
Precisa de um pendrive. A loja de departamentos vende.|You need a flash drive. The department store sells them.|Necesitas un pendrive. Lo venden en los grandes almacenes.
Passando o dinheiro para a sua conta|Moving the money to your account|Pasando el dinero a tu cuenta
Traga um pendrive com dados: invada o computador de uma loja ou de um banco|Bring a flash drive with data: hack a shop's or bank's computer|Trae un pendrive con datos: hackea la computadora de una tienda o banco
Saldo insuficiente no banco. Deposite no banco, na lotérica ou no caixa eletrônico|Not enough in the bank. Deposit at the bank, lottery shop or ATM|Saldo insuficiente. Deposita en el banco, la lotería o el cajero
Dinheiro insuficiente na mochila. Saque no banco, na lotérica ou no caixa eletrônico|Not enough cash. Withdraw at the bank, lottery shop or ATM|Efectivo insuficiente. Retira en el banco, la lotería o el cajero
Faltam chaves de fenda: a gazua leva 2|Not enough screwdrivers: a lockpick takes 2|Faltan destornilladores: la ganzúa lleva 2
Você fez uma gazua|You made a lockpick|Hiciste una ganzúa
Falta material: 1 furadeira, 3 chaves de fenda e 4 alicates|Missing material: 1 drill, 3 screwdrivers and 4 bolt cutters|Falta material: 1 taladro, 3 destornilladores y 4 cizallas
Você montou uma broca gigante|You built a giant drill|Montaste una broca gigante
(todas as armas)|(all weapons)|(todas las armas)
já é seu|already yours|ya es tuyo
já é sua|already yours|ya es tuya
IMOBILIÁRIA|REAL ESTATE|INMOBILIARIA
LOJA DE DEPARTAMENTOS|DEPARTMENT STORE|GRANDES ALMACENES
LOTÉRICA|LOTTERY SHOP|LOTERÍA
CAIXA ELETRÔNICO|ATM|CAJERO AUTOMÁTICO
Na carteira: R$_|In your wallet: R$_|En la cartera: R$_
Saldo da conta: R$_|Bank balance: R$_|Saldo de la cuenta: R$_
Saldo no banco:|Bank balance:|Saldo en el banco:
Casa com garagem, cama e notebook|House with garage, bed and laptop|Casa con garaje, cama y portátil
Entregue na garagem da sua casa|Delivered to your garage|Entregado en tu garaje
Clique para comprar. O que é da loja de departamentos chega na porta de casa|Click to buy. Department store items arrive at your door|Haz clic para comprar. Lo de los almacenes llega a tu puerta
E ou ESC: fecha|E or ESC: close|E o ESC: cerrar
Oi, tudo bom? Em que posso lhe ajudar?|Hi, how are you? How can I help you?|Hola, ¿qué tal? ¿En qué puedo ayudarle?
Na mochila:|In backpack:|En la mochila:
No banco:|In the bank:|En el banco:
CONFIRMAR SAQUE|CONFIRM WITHDRAWAL|CONFIRMAR RETIRO
CONFIRMAR DEPÓSITO|CONFIRM DEPOSIT|CONFIRMAR DEPÓSITO
SACAR|WITHDRAW|RETIRAR
DEPOSITAR|DEPOSIT|DEPOSITAR
TUDO|ALL|TODO
LIMPAR|CLEAR|BORRAR
Aqui não há limite. Atendimento das 6h às 19h|No limit here. Open from 6h to 19h|Aquí no hay límite. Atención de 6h a 19h
Limite de depósito por dia: R$ 15.000. Ainda pode:|Daily deposit limit: R$ 15,000. Still allowed:|Límite de depósito diario: R$ 15.000. Aún puedes:
Limite de depósito a cada 2 horas: R$ 5.000. Ainda pode:|Deposit limit every 2 hours: R$ 5,000. Still allowed:|Límite de depósito cada 2 horas: R$ 5.000. Aún puedes:
O limite volta em|The limit resets in|El límite vuelve en
Limite volta em|Limit resets in|Límite vuelve en
Depósito liberado em|Deposits open in|Depósito disponible en
Digite o valor no teclado e confirme|Type the amount and confirm|Escribe el valor y confirma
Digite o valor primeiro|Type the amount first|Escribe el valor primero
Você não tem esse valor no banco|You don't have that much in the bank|No tienes ese valor en el banco
Você não tem esse valor na mochila|You don't have that much on you|No tienes ese valor en la mochila
Passa do limite daqui. Agora dá para depositar até R$|Over the limit here. You can deposit up to R$|Supera el límite. Ahora puedes depositar hasta R$
Você sacou R$|You withdrew R$|Retiraste R$
Você depositou R$|You deposited R$|Depositaste R$
O atendimento é só de dia, das 6h às 19h. À noite, use o caixa eletrônico|Service is only by day, 6h to 19h. At night, use an ATM|La atención es solo de día, de 6h a 19h. De noche, usa el cajero
Você já tem ou já pediu isto|You already have or ordered this|Ya lo tienes o ya lo pediste
Não coube tudo na mochila. Libere espaço e pegue o resto na calçada|Not everything fit. Free some space and get the rest on the sidewalk|No cupo todo. Libera espacio y recoge el resto en la acera
Tire a máscara primeiro|Take the mask off first|Quítate la máscara primero
Escolher local|Choose spot|Elegir lugar
Clique: colocar|Click: place|Clic: colocar
R: girar|R: rotate|R: girar
Botão direito: cancelar|Right click: cancel|Clic derecho: cancelar
Colocado! Chegue perto e aperte E para usar|Placed! Get close and press E to use it|¡Colocado! Acércate y pulsa E para usarlo
Aqui não dá. Precisa ser no chão livre, dentro da sua casa|Not here. It must be free floor inside your house|Aquí no. Debe ser suelo libre dentro de tu casa
R: recolher (vazio)|R: pick up (empty)|R: recoger (vacío)
Tire tudo de dentro antes de recolher|Empty it before picking it up|Vacíalo antes de recogerlo
Não cabe na mochila: precisa de 4 espaços juntos|Doesn't fit: needs 4 slots together|No cabe: necesita 4 espacios juntos
Recolhido para a mochila|Picked up|Recogido en la mochila
Dinheiro se guarda no banco, na lotérica ou no caixa eletrônico|Keep money at the bank, the lottery shop or an ATM|El dinero se guarda en el banco, la lotería o el cajero
Não cabe aqui|Doesn't fit here|No cabe aquí
Conta invadida! Leve o pendrive ao notebook do receptador|Account hacked! Take the flash drive to the fence's laptop|¡Cuenta hackeada! Lleva el pendrive al portátil del comprador
caíram na sua conta. O pendrive está vazio de novo|landed in your account. The flash drive is empty again|entraron en tu cuenta. El pendrive está vacío otra vez
Você leu o livro: a gazua abre tudo mais rápido|You read the book: lockpicks work faster|Leíste el libro: la ganzúa abre más rápido
Você leu o livro: agora seus passos fazem menos barulho|You read the book: your steps are quieter now|Leíste el libro: tus pasos hacen menos ruido
Abra a mochila (Tab) e clique nele para escolher o local|Open the backpack (Tab) and click it to choose the spot|Abre la mochila (Tab) y haz clic en él para elegir el lugar
Usar o caixa eletrônico|Use the ATM|Usar el cajero
Invadir o computador (pendrive)|Hack the computer (flash drive)|Hackear la computadora (pendrive)
Colocar o pendrive no notebook|Plug the flash drive into the laptop|Conectar el pendrive al portátil
Abrir o baú|Open the chest|Abrir el baúl
Pendrive com dados|Flash drive with data|Pendrive con datos
Pendrive|Flash drive|Pendrive
Chave de fenda|Screwdriver|Destornillador
Armário|Wardrobe|Armario
Baú|Chest|Baúl
Aberta para compras|Open for shopping|Abierta para compras
Algemas (prender quem se rendeu)|Handcuffs (restrain someone who surrendered)|Esposas (inmovilizar a quien se rindió)
Algemas|Handcuffs|Esposas
Hambúrguer|Burger|Hamburguesa
X-bacon|Bacon burger|Hamburguesa con tocino
Batata frita|French fries|Papas fritas
Refrigerante|Soda|Refresco
Suco natural|Fresh juice|Jugo natural
Suco|Juice|Jugo
Café|Coffee|Café
Colete leve (1 barra)|Light vest (1 bar)|Chaleco ligero (1 barra)
Colete médio (2 barras)|Medium vest (2 bars)|Chaleco medio (2 barras)
Colete pesado (3 barras)|Heavy vest (3 bars)|Chaleco pesado (3 barras)
Colete médio|Medium vest|Chaleco medio
Colete pesado|Heavy vest|Chaleco pesado
O QUE VAI QUERER?|WHAT WILL YOU HAVE?|¿QUÉ VA A PEDIR?
Algemar|Handcuff|Esposar
Algemando|Handcuffing|Esposando
A polícia está atrás de você. Despiste antes de tirar a máscara|The police are after you. Lose them before taking off the mask|La policía te persigue. Despístala antes de quitarte la máscara
Chegue mais perto para algemar|Get closer to handcuff|Acércate más para esposar
Pessoa algemada. Aperte E para revistar|Person handcuffed. Press E to search|Persona esposada. Pulsa E para registrar
A pessoa escapou. A algema continua com você|They got away. You still have the handcuffs|Se escapó. Las esposas siguen contigo
Revistar o funcionário|Search the employee|Registrar al empleado
Procurar o alarme no computador|Look for the alarm on the computer|Buscar la alarma en el ordenador
Procurando o alarme no computador|Looking for the alarm on the computer|Buscando la alarma en el ordenador
Abrir a porta trancada (chave do corredor)|Open the locked door (corridor key)|Abrir la puerta cerrada (llave del pasillo)
Porta trancada. Reviste os funcionários: um deles tem a chave|Locked. Search the employees: one of them has the key|Puerta cerrada. Registra a los empleados: uno tiene la llave
Furando a fechadura (com a chave é na hora)|Drilling the lock (the key is instant)|Taladrando la cerradura (con la llave es al instante)
+ Chave do corredor: abre a porta que leva ao cofre|+ Corridor key: opens the door to the vault|+ Llave del pasillo: abre la puerta que lleva a la bóveda
+ Pistola do segurança e 24 balas|+ Guard's pistol and 24 rounds|+ Pistola del guardia y 24 balas
Segurança algemado: você pegou o celular e a pistola dele|Guard handcuffed: you took his phone and pistol|Guardia esposado: tomaste su teléfono y su pistola
A porta do cofre foi aberta, seja rápido|The vault door is open, be quick|La puerta de la bóveda está abierta, date prisa
ASSALTO! Quebre as câmeras e desligue o alarme em um dos computadores|HEIST! Break the cameras and turn off the alarm on one of the computers|¡ASALTO! Rompe las cámaras y apaga la alarma en uno de los ordenadores
Você matou alguém: acionaram o alarme e vem muita polícia!|You killed someone: the alarm went off and lots of police are coming!|Mataste a alguien: activaron la alarma y viene mucha policía
Alarme desligado! Reviste os funcionários: um deles tem a chave do corredor|Alarm off! Search the employees: one has the corridor key|¡Alarma apagada! Registra a los empleados: uno tiene la llave del pasillo
O alarme não é neste computador. Tente outro|The alarm is not on this computer. Try another|La alarma no está en este ordenador. Prueba otro
O alarme estava ligado! A polícia foi chamada|The alarm was on! The police were called|¡La alarma estaba encendida! Llamaron a la policía
Broca furando. Volte e mantenha a arma apontada para os reféns!|Drill running. Go back and keep your gun on the hostages!|Taladro en marcha. ¡Vuelve y apunta a los rehenes!
Um refém está ligando para a polícia! Aponte a arma para ele|A hostage is calling the police! Aim at them|¡Un rehén llama a la policía! Apúntale
Um funcionário apertou o alarme! Fuja|An employee hit the alarm! Run|¡Un empleado activó la alarma! Huye
O alarme disparou! Você tem 1 minuto para fugir e se esconder|The alarm went off! You have 1 minute to escape and hide|¡Sonó la alarma! Tienes 1 minuto para huir y esconderte
Reféns sob controle: mantenha a arma apontada|Hostages under control: keep aiming|Rehenes bajo control: sigue apuntando
O alarme toca em_|Alarm goes off in_|La alarma suena en_
FUJA E SE ESCONDA|RUN AND HIDE|HUYE Y ESCÓNDETE
A polícia chega em_|Police arrive in_|La policía llega en_
Polícia procurando_|Police searching_|Policía buscando_
Você está com sede. Compre uma bebida numa lanchonete|You are thirsty. Buy a drink at a diner|Tienes sed. Compra una bebida en una cafetería
Você está com fome. Compre um lanche numa lanchonete|You are hungry. Buy food at a diner|Tienes hambre. Compra comida en una cafetería
Sem munição para esta arma. A loja de armas vende.|No ammo for this weapon. The gun shop sells it.|Sin munición para esta arma. La armería la vende.
O colete foi destruído!|Your vest was destroyed!|¡El chaleco quedó destruido!
Chave do corredor|Corridor key|Llave del pasillo
Pistola do segurança|Guard's pistol|Pistola del guardia
SOMBRA URBANA|URBAN SHADOW|SOMBRA URBANA
Você precisa estar no modo roubo: segure G|You need to be in robbery mode: hold G|Necesitas estar en modo robo: mantén G
só no modo roubo: segure G|robbery mode only: hold G|solo en modo robo: mantén G
Roubar o carro|Steal the car|Robar el coche
Loja fechada: abre às 6h|Shop closed: opens at 6 a.m.|Tienda cerrada: abre a las 6 h
Loja fechada à noite. Volte de dia ou entre pelos fundos, no modo roubo|Closed at night. Come back by day or use the back door in robbery mode|Cerrada de noche. Vuelve de día o entra por detrás en modo robo
Levantar a porta de aço|Lift the steel shutter|Levantar la persiana metálica
Continuar|Continue|Continuar
Arrombar o caixa eletrônico|Break into the ATM|Forzar el cajero automático
Pegar o dinheiro da registradora|Take the money from the register|Tomar el dinero de la caja registradora
Abrindo com a chave|Opening with the key|Abriendo con la llave
+ Chave de cofre: abre um cofre pequeno sem ferramenta|+ Safe key: opens a small safe without tools|+ Llave de caja fuerte: abre una caja pequeña sin herramientas
Chave de cofre|Safe key|Llave de caja fuerte
Arrombando o caixa eletrônico|Breaking into the ATM|Forzando el cajero automático
Pegar o dinheiro|Take the cash|Tomar el dinero
Abrir o cofre|Open the safe|Abrir la caja fuerte
Abrindo o cofre|Opening the safe|Abriendo la caja fuerte
Guardando o dinheiro na mochila|Putting the cash in the backpack|Guardando el dinero en la mochila
Precisa de gazua, furadeira ou maçarico. A loja de ferragens vende.|You need a lockpick, drill or blowtorch. The hardware store sells them.|Necesitas ganzúa, taladro o soplete. La ferretería los vende.
Maçarico (o mais rápido para caixas e cofres)|Blowtorch (fastest for ATMs and safes)|Soplete (el más rápido para cajeros y cajas)
Maçarico|Blowtorch|Soplete
Gazua (abre quase tudo, mas demora)|Lockpick (opens almost anything, but slowly)|Ganzúa (abre casi todo, pero tarda)
Furadeira (caixa, cofre pequeno e porta reforçada)|Drill (ATMs, small safes and reinforced doors)|Taladro (cajeros, cajas pequeñas y puertas reforzadas)
Dinheiro na mochila: R$_|Cash in the backpack: R$_|Dinero en la mochila: R$_
No banco: R$_|In the bank: R$_|En el banco: R$_
Pegando|Picking up|Recogiendo
A polícia viu você entrar na lixeira!|The police saw you get in the dumpster!|¡La policía te vio entrar al contenedor!
A polícia viu você entrar na moita!|The police saw you hide in the bush!|¡La policía te vio esconderte en el arbusto!
Os policiais tiraram você da lixeira!|The officers pulled you out of the dumpster!|¡Los policías te sacaron del contenedor!
Os policiais acharam você na moita!|The officers found you in the bush!|¡Los policías te encontraron en el arbusto!
SAI DAÍ, EU TÔ TE VENDO!  E para sair da lixeira|GET OUT OF THERE, I CAN SEE YOU!  E to leave the dumpster|¡SAL DE AHÍ, TE ESTOY VIENDO!  E para salir del contenedor
Este receptador só compra 3 barras de ouro por dia. Leve as outras a outro receptador|This fence only buys 3 gold bars a day. Take the rest to another fence|Este comprador solo acepta 3 lingotes de oro al día. Lleva los demás a otro comprador
Escondido na moita|Hidden in the bush|Escondido en el arbusto
Ouviram você! Aponte a arma antes que liguem para a polícia|They heard you! Aim your gun before they call the police|¡Te oyeron! Apunta el arma antes de que llamen a la policía
Ouviram você: saque -40%|They heard you: loot -40%|Te oyeron: botín -40%
Furtivo: saque +40%|Stealthy: loot +40%|Sigiloso: botín +40%
Criar partida (apaga o jogo salvo)|New game (erases the saved game)|Crear partida (borra la partida guardada)
Criar partida|New game|Crear partida
Configurações|Settings|Configuración
CONFIGURAÇÕES|SETTINGS|CONFIGURACIÓN
Créditos|Credits|Créditos
CRÉDITOS|CREDITS|CRÉDITOS
Sair|Quit|Salir
Volume:__|Volume:__|Volumen:__
Sensibilidade do mouse:__|Mouse sensitivity:__|Sensibilidad del ratón:__
Qualidade da imagem:__|Image quality:__|Calidad de imagen:__
Muito alta|Very high|Muy alta
Baixa|Low|Baja
Média|Medium|Media
Tela cheia:__|Full screen:__|Pantalla completa:__
Sim|Yes|Sí
Não|No|No
Voltar|Back|Volver
PAUSA|PAUSED|PAUSA
Salvar jogo|Save game|Guardar partida
Salvar e ir para a tela inicial|Save and go to the title screen|Guardar e ir a la pantalla inicial
BOLSO DA VÍTIMA|VICTIM'S POCKETS|BOLSILLO DE LA VÍCTIMA
Ferramentas e brocas|Tools and drills|Herramientas y brocas
Armas, munição e colete|Weapons, ammo and vest|Armas, munición y chaleco
Livros e bancada|Books and workbench|Libros y banco de trabajo
Farmácia e mercado|Pharmacy and groceries|Farmacia y mercado
Minha conta no banco|My bank account|Mi cuenta bancaria
Depositar todo o dinheiro da carteira___R$_|Deposit all the cash___R$_|Depositar todo el dinero___R$_
Sacar R$ 500|Withdraw R$ 500|Retirar R$ 500
Sacar tudo___R$_|Withdraw everything___R$_|Retirar todo___R$_
___é sua|___is yours|___es tuya
2 gazuas___1 peça___(você tem_|2 lockpicks___1 part___(you have_|2 ganzúas___1 pieza___(tienes_
_peças)|_parts)|_piezas)
Alicate corta-aço___4 peças|Bolt cutter___4 parts|Cizalla___4 piezas
Furadeira___10 peças|Drill___10 parts|Taladro___10 piezas
Broca gigante___40 peças|Giant drill___40 parts|Broca gigante___40 piezas
___comprado|___owned|___comprado
___tem_|___you have_|___tienes_
Você está na sua casa, com comida, bebida e R$ 1.000. Há lugares para roubar aqui perto.   M: mapa   G: modo roubo   ESC: menu|You are at home with food, drinks and R$ 1,000. There are places to rob nearby.   M: map   G: robbery mode   ESC: menu|Estás en tu casa, con comida, bebida y R$ 1.000. Hay lugares para robar cerca.   M: mapa   G: modo robo   ESC: menú
Bem-vindo de volta.   M: mapa   G: modo roubo   ESC: menu|Welcome back.   M: map   G: robbery mode   ESC: menu|Bienvenido de nuevo.   M: mapa   G: modo robo   ESC: menú
Clique ou 1 a 5: pega um______E: pega tudo______botão direito: sai|Click or 1 to 5: take one______E: take all______right button: close|Clic o 1 a 5: toma uno______E: toma todo______botón derecho: salir
Seu dinheiro: R$_|Your money: R$_|Tu dinero: R$_
Clique para escolher______E ou botão direito: volta|Click to choose______E or right button: back|Clic para elegir______E o botón derecho: volver
___chuva|___rain|___lluvia
Mochila_|Backpack_|Mochila_
Gazuas_|Lockpicks_|Ganzúas_
___Furadeiras_|___Drills_|___Taladros_
___Alicates_|___Cutters_|___Cizallas_
___Brocas_|___Giant drills_|___Brocas_
MODO ROUBO: segure Tab para escolher arma ou item. F manda deitar no chão|ROBBERY MODE: hold Tab to pick a weapon or item. F orders everyone down|MODO ROBO: mantén Tab para elegir arma u objeto. F ordena tirarse al suelo
MODO ROUBO|ROBBERY MODE|MODO ROBO
Recarregando...|Reloading...|Recargando...
Bandagem|Bandage|Vendaje
Sem bandagem nem kit médico. As farmácias vendem.|No bandage or medkit. Pharmacies sell them.|Sin vendaje ni botiquín. Las farmacias los venden.
Não vai nesse espaço. 1 pistola, 2 arma longa, 3 comida ou água, 4 curativo|It doesn't go there. 1 pistol, 2 long gun, 3 food or water, 4 healing|No va en ese espacio. 1 pistola, 2 arma larga, 3 comida o agua, 4 cura
Arraste uma coisa para um número da roda      Tab ou botão direito: fecha|Drag an item to a number on the wheel      Tab or right click: close|Arrastra algo a un número de la rueda      Tab o clic derecho: cerrar
Na roda só vão armas, comida, bebida, curativos e placas de colete|Only weapons, food, drinks, medical items and vest plates go on the wheel|En la rueda solo van armas, comida, bebida, curas y placas de chaleco
Clique para usar      Solte o Tab para fechar|Click to use      Release Tab to close|Clic para usar      Suelta Tab para cerrar
Placa de colete (conserta 1 barra)|Vest plate (repairs 1 bar)|Placa de chaleco (repara 1 barra)
Placa de colete|Vest plate|Placa de chaleco
Placa colocada: o colete ganhou uma barra|Plate fitted: your vest gained one bar|Placa colocada: el chaleco ganó una barra
Colocando a placa no colete|Fitting the plate into the vest|Poniendo la placa en el chaleco
Você está sem colete. A placa só conserta o colete que está no corpo|You have no vest. Plates only repair the vest you are wearing|No llevas chaleco. La placa solo repara el chaleco puesto
Seu colete já está inteiro|Your vest is already intact|Tu chaleco ya está entero
 da roda está vazio. Toque no Tab e arraste algo para ele| on the wheel is empty. Tap Tab and drag something onto it| de la rueda está vacío. Toca Tab y arrastra algo ahí
Número |Number |Número 
SELECIONE|SELECT|SELECCIONA
VAZIO|EMPTY|VACÍO
Usando o kit médico|Using the medkit|Usando el botiquín
Kit médico (+60% de vida)|First aid kit (+60% health)|Botiquín (+60% de vida)
Kit médico|Medkit|Botiquín
MOCHILA|BACKPACK|MOCHILA
Mochila pequena|Small backpack|Mochila pequeña
Mochila média|Medium backpack|Mochila mediana
Mochila grande|Large backpack|Mochila grande
Sem colete|No vest|Sin chaleco
Pistola (vazio)|Pistol (empty)|Pistola (vacío)
Arma longa (vazio)|Long gun (empty)|Arma larga (vacío)
Comida ou água (vazio)|Food or water (empty)|Comida o agua (vacío)
Curativo (vazio)|Healing (empty)|Cura (vacío)
Alicate corta-aço|Bolt cutter|Cizalla
Broca gigante|Giant drill bit|Broca gigante
Peças de metal|Metal parts|Piezas de metal
Comida/água|Food/water|Comida/agua
Broca furando o cofre|Drilling the vault|Perforando la bóveda
%___vale R$_|%___worth R$_|%___vale R$_
Pare em cima do círculo, desça e fale com o mecânico|Stop on the circle, get out and talk to the mechanic|Para encima del círculo, baja y habla con el mecánico
E___Vender o carro ao mecânico: R$_|E___Sell the car to the mechanic: R$_|E___Vender el coche al mecánico: R$_
Falar com o mecânico|Talk to the mechanic|Hablar con el mecánico
Mecânico: pare o carro em cima do círculo, desça e fale comigo que eu pago|Mechanic: stop the car on the circle, get out and talk to me and I'll pay|Mecánico: para el coche encima del círculo, baja y habla conmigo que te pago
segure E: escolher|hold E: choose|mantén E: elegir
Escolha a ferramenta|Choose the tool|Elige la herramienta
Mova o mouse ou aperte 1 a 5, depois solte E|Move the mouse or press 1 to 5, then release E|Mueve el ratón o pulsa 1 a 5 y suelta E
Você não tem essa ferramenta|You don't have that tool|No tienes esa herramienta
você não tem|you don't have it|no la tienes
Escolha uma peça diferente da sua antes de comprar|Pick an item different from yours before buying|Elige una prenda distinta de la tuya antes de comprar
MÁQUINA DE BEBIDAS|DRINKS MACHINE|MÁQUINA DE BEBIDAS
Comprar bebidas|Buy drinks|Comprar bebidas
Alguém está ligando para a polícia!|Someone is calling the police!|¡Alguien está llamando a la policía!
FUJA DA VISTA|GET OUT OF SIGHT|DESAPARECE DE SU VISTA
SAIA DA ÁREA VERMELHA|LEAVE THE RED AREA|SAL DE LA ZONA ROJA
Você está dentro da área vermelha: a polícia vai revistar aqui!|You are inside the red area: the police will search here!|Estás dentro de la zona roja: ¡la policía va a registrar aquí!
PROCURADO|WANTED|BUSCADO
SE RENDER|SURRENDER|RENDIRSE
SE NEGAR|REFUSE|NEGARSE
MANDAR SE FUDER|TELL THEM TO FUCK OFF|MANDARLOS A LA MIERDA
Mova o mouse e solte Q|Move the mouse and release Q|Mueve el ratón y suelta Q
MÃOS AO ALTO!__Segure Q para responder|HANDS UP!__Hold Q to answer|¡MANOS ARRIBA!__Mantén Q para responder
VOCÊ FOI PRESO|YOU WERE ARRESTED|FUISTE ARRESTADO
VOCÊ FOI BALEADO|YOU WERE SHOT|TE DISPARARON
VOCÊ SE AFOGOU|YOU DROWNED|TE AHOGASTE
VOCÊ FOI ATROPELADO|YOU WERE RUN OVER|TE ATROPELARON
VOCÊ MORREU NA BATIDA|YOU DIED IN THE CRASH|MORISTE EN EL CHOQUE
VOCÊ CAIU DO CARRO|YOU FELL OUT OF THE CAR|TE CAÍSTE DEL COCHE
VOCÊ EXPLODIU|YOU BLEW UP|EXPLOTASTE
Multa: R$_|Fine: R$_|Multa: R$_
Hospital e multa: R$_|Hospital and fine: R$_|Hospital y multa: R$_
Você resistiu: multa maior|You resisted: higher fine|Te resististe: multa mayor
Você se rendeu: multa menor|You surrendered: lower fine|Te rendiste: multa menor
LIGAÇÃO DIRETA|HOTWIRE|PUENTE ELÉCTRICO
Clique num fio da esquerda e na ponta da mesma cor. Errou, o alarme dispara.|Click a wire on the left and the end of the same color. One mistake sets off the alarm.|Clic en un cable de la izquierda y en la punta del mismo color. Si fallas, suena la alarma.
Dois cliques: marcar______Botão direito na marca: apagar______M: fechar|Double click: set marker______Right click on marker: remove______M: close|Doble clic: marcar______Botón derecho en la marca: borrar______M: cerrar
Compra carros roubados|Buys stolen cars|Compra coches robados
Roubo: R$_|Loot: R$_|Botín: R$_
_a R$_|_to R$_|_a R$_
Já roubado. Volta em_|Already robbed. Back in_|Ya robado. Vuelve en_
Nada para roubar aqui|Nothing to steal here|Nada que robar aquí
Tirando a máscara|Taking off the mask|Quitándose la máscara
Colocando a máscara|Putting on the mask|Poniéndose la máscara
Armas só no modo roubo: segure G|Weapons only in robbery mode: hold G|Armas solo en modo robo: mantén G
Máscara guardada|Mask put away|Máscara guardada
Você não tem essa arma. A loja de armas vende.|You don't have that weapon. The gun shop sells it.|No tienes esa arma. La armería la vende.
Pegue uma arma primeiro (segure Tab)|Draw a weapon first (hold Tab)|Saca un arma primero (mantén Tab)
E___Roubar|E___Rob|E___Robar
Cancelado|Canceled|Cancelado
Você parou em|You stopped at|Paraste en
%. Aperte E de novo para continuar|%. Press E again to continue|%. Pulsa E de nuevo para continuar
E   Parar|E   Stop|E   Parar
já fez|done|hecho
Desligando o alarme|Disabling the alarm|Desactivando la alarma
Esta casa está à venda. Compre pelo notebook da sua casa.|This house is for sale. Buy it on the laptop at your home.|Esta casa está en venta. Cómprala en el portátil de tu casa.
Arrombando a porta|Picking the lock|Forzando la puerta
Você precisa de uma gazua. A loja de ferragens vende.|You need a lockpick. The hardware store sells it.|Necesitas una ganzúa. La ferretería la vende.
Furando a fechadura|Drilling the lock|Taladrando la cerradura
Porta reforçada: precisa de uma furadeira.|Reinforced door: you need a drill.|Puerta reforzada: necesitas un taladro.
Cortando o cadeado|Cutting the padlock|Cortando el candado
Cadeado: precisa de um alicate corta-aço.|Padlock: you need a bolt cutter.|Candado: necesitas una cizalla.
Furando o cofre|Drilling the safe|Taladrando la caja fuerte
Cofre: precisa de uma furadeira.|Safe: you need a drill.|Caja fuerte: necesitas un taladro.
Montando a broca gigante|Setting up the giant drill|Montando la broca gigante
Cofre gigante: precisa de uma broca gigante.|Giant vault: you need a giant drill.|Bóveda gigante: necesitas una broca gigante.
Tire a máscara para pegar a caixa|Take off the mask to pick up the box|Quítate la máscara para tomar la caja
Você dormiu e o jogo foi salvo|You slept and the game was saved|Dormiste y la partida se guardó
Alarme e câmeras desligados. Agora a porta.|Alarm and cameras disabled. Now the door.|Alarma y cámaras desactivadas. Ahora la puerta.
A porta deste carro emperrou|This car's door is stuck|La puerta de este coche está atascada
A broca está furando. Defenda a posição!|The drill is running. Hold your position!|La broca está perforando. ¡Defiende la posición!
O cofre abriu! A broca quebrou.|The vault is open! The drill broke.|¡La bóveda se abrió! La broca se rompió.
Cofre aberto: R$_|Safe opened: R$_|Caja abierta: R$_
Abrir o cofre (gazua)|Open the safe (lockpick)|Abrir la caja fuerte (ganzúa)
Ver o cofre|Look in the safe|Ver la caja fuerte
Ver o armário|Look in the cabinet|Ver el armario
Abrir o armário trancado (gazua)|Open the locked cabinet (lockpick)|Abrir el armario cerrado (ganzúa)
Abrir o armário|Open the cabinet|Abrir el armario
ARMÁRIO|CABINET|ARMARIO
COFRE|SAFE|CAJA FUERTE
Abrindo o cofre com a gazua|Picking the safe|Abriendo la caja con la ganzúa
Abrindo o armário|Opening the cabinet|Abriendo el armario
Destrancando o armário|Unlocking the cabinet|Abriendo la cerradura del armario
Cofre: precisa de uma gazua ou furadeira.|Safe: you need a lockpick or a drill.|Caja fuerte: necesitas una ganzúa o un taladro.
Armário trancado: precisa de uma gazua.|Locked cabinet: you need a lockpick.|Armario cerrado: necesitas una ganzúa.
A câmera viu você! Alarme disparado|The camera saw you! Alarm triggered|¡La cámara te vio! Alarma activada
Clique: pega um    Shift + clique: pega na hora    E: pega tudo    botão direito: sai|Click: take one    Shift + click: take instantly    E: take all    right click: leave|Clic: toma uno    Shift + clic: al instante    E: toma todo    clic derecho: salir
Barra de ouro|Gold bar|Lingote de oro
Relógio de luxo|Luxury watch|Reloj de lujo
Pistola sem munição|Unloaded pistol|Pistola sin munición
Escopeta sem munição|Unloaded shotgun|Escopeta sin munición
Fuzil sem munição|Unloaded rifle|Fusil sin munición
Arma sem munição: compre balas na loja de armas|Unloaded weapon: buy ammo at the gun shop|Arma sin munición: compra balas en la armería
Você já tem essa arma|You already have this weapon|Ya tienes esa arma
Documentos valiosos|Valuable documents|Documentos valiosos
Joias de família|Family jewels|Joyas de familia
Câmera fotográfica|Photo camera|Cámara de fotos
Roupas|Clothes|Ropa
Perfume|Perfume|Perfume
Moedas|Coins|Monedas
Não cabe: precisa de_|No room: needs_|No cabe: necesita_
_espaço(s). Guarde coisas no porta-malas ou compre uma mochila maior.|_slot(s). Store things in a trunk or buy a bigger backpack.|_espacio(s). Guarda cosas en el maletero o compra una mochila más grande.
E   Abrir o porta-malas|E   Open the trunk|E   Abrir el maletero
PORTA-MALAS|TRUNK|MALETERO
Suas coisas estão no porta-malas do outro carro.|Your things are in the other car's trunk.|Tus cosas están en el maletero del otro coche.
O porta-malas está cheio|The trunk is full|El maletero está lleno
Não cabe na mochila|It doesn't fit in the backpack|No cabe en la mochila
Clique em uma coisa para passar para o outro lado      E ou botão direito: fecha|Click an item to move it to the other side      E or right click: close|Haz clic en algo para pasarlo al otro lado      E o clic derecho: cerrar
SERVIÇO DE REBOQUE|TOWING SERVICE|SERVICIO DE GRÚA
Nenhum carro seu está aqui|None of your cars are here|Ningún coche tuyo está aquí
Carro apreendido|Impounded car|Coche incautado
Falta dinheiro na carteira e no banco|Not enough money in wallet or bank|Falta dinero en la cartera y en el banco
Conta paga! Seu carro está no pátio, do lado de fora.|Bill paid! Your car is in the yard outside.|¡Cuenta pagada! Tu coche está en el patio, afuera.
Os policiais vão revistar o seu porta-malas|The officers will search your trunk|Los policías van a registrar tu maletero
Seu carro foi apreendido. Retire no serviço de reboque, ao lado da delegacia|Your car was impounded. Pick it up at the towing service next to the police station|Tu coche fue incautado. Retíralo en el servicio de grúa, junto a la comisaría
___Seu carro está no serviço de reboque, ao lado.|___Your car is at the towing service next door.|___Tu coche está en el servicio de grúa, al lado.
O carro era roubado: a polícia devolveu ao dono, e o que estava dentro foi confiscado|The car was stolen: the police returned it to its owner and seized what was inside|El coche era robado: la policía lo devolvió a su dueño y confiscó lo que había dentro
___O carro roubado foi devolvido ao dono.|___The stolen car was returned to its owner.|___El coche robado fue devuelto a su dueño.
A polícia viu o carro! Se pegarem você, ele será apreendido|The police saw the car! If they catch you, it will be impounded|¡La policía vio el coche! Si te atrapan, será incautado
A polícia apreendeu o seu carro. Pague no serviço de reboque para pegar de volta|The police impounded your car. Pay at the towing service to get it back|La policía incautó tu coche. Paga en el servicio de grúa para recuperarlo
A polícia achou o carro roubado e devolveu ao dono|The police found the stolen car and returned it to its owner|La policía encontró el coche robado y lo devolvió a su dueño
Delegacia de polícia|Police station|Comisaría
Serviço de reboque|Towing service|Servicio de grúa
Retire aqui o carro apreendido|Pick up impounded cars here|Retira aquí el coche incautado
Polícia|Police|Policía
Falar com o atendente|Talk to the clerk|Hablar con el empleado
Porta-malas_|Trunk_|Maletero_
Mochilas|Backpacks|Mochilas
Mochila nova: agora cabem_|New backpack: now holds_|Mochila nueva: ahora caben_
Mochila média (25 espaços)|Medium backpack (25 slots)|Mochila mediana (25 espacios)
Mochila grande (45 espaços)|Large backpack (45 slots)|Mochila grande (45 espacios)
ROUPAS E MOCHILAS|CLOTHES AND BACKPACKS|ROPA Y MOCHILAS
MOCHILAS PELA INTERNET|ONLINE BACKPACKS|MOCHILAS POR INTERNET
Há coisas no porta-malas. Tire tudo antes de vender.|There are items in the trunk. Empty it before selling.|Hay cosas en el maletero. Sal y vacíalo antes de vender.
Condomínio Vila Serena|Vila Serena Gated Community|Condominio Vila Serena
Condomínio Mar Azul|Blue Sea Gated Community|Condominio Mar Azul
Condomínio Praia Bela|Praia Bela Gated Community|Condominio Praia Bela
Condomínio Costa Dourada|Golden Coast Gated Community|Condominio Costa Dorada
S   Soltar      ESPAÇO   Subir o muro|S   Let go      SPACE   Climb the wall|S   Soltar      ESPACIO   Subir el muro
E   Abrir a garagem (controle do carro)|E   Open the garage (car remote)|E   Abrir el garaje (control del auto)
Só o carro de um morador abre esta garagem|Only a resident's car opens this garage|Solo el auto de un residente abre este garaje
E   Abrir o portão (controle do carro)|E   Open the gate (car remote)|E   Abrir el portón (control del auto)
Só o carro de um morador abre este portão|Only a resident's car opens this gate|Solo el auto de un residente abre este portón
Micro-ondas|Microwave|Microondas
_Muito alta|_Very high|_Muy alta
_Alta|_High|_Alta
_Média|_Medium|_Media
_Baixa|_Low|_Baja
_espaços|_slots|_espacios
Dinheiro insuficiente|Not enough money|Dinero insuficiente
_é sua! Ela aparece em azul no mapa.|_is yours! It shows in blue on the map.|_es tuya! Aparece en azul en el mapa.
Faltam peças de metal|Not enough metal parts|Faltan piezas de metal
Pedido feito! Espere a campainha: a caixa fica na calçada.|Order placed! Wait for the doorbell: the box will be on the sidewalk.|¡Pedido hecho! Espera el timbre: la caja estará en la acera.
O carro está na sua garagem|The car is in your garage|El coche está en tu garaje
Você leu o livro: agora sabe fazer ligação direta em carros|You read the book: now you can hotwire cars|Leíste el libro: ahora sabes puentear coches
A campainha tocou: a encomenda está na calçada|The doorbell rang: your order is on the sidewalk|Sonó el timbre: tu pedido está en la acera
Pegando a caixa|Picking up the box|Recogiendo la caja
Leve a caixa para dentro de casa|Take the box inside the house|Lleva la caja dentro de casa
Caixa aberta:_|Box opened:_|Caja abierta:_
_item(ns) guardado(s)|_item(s) stored|_artículo(s) guardado(s)
Jogo salvo|Game saved|Partida guardada
Bem-vindo de volta. Está tudo como você deixou.|Welcome back. Everything is as you left it.|Bienvenido de nuevo. Todo está como lo dejaste.
Escondido na lixeira. E para sair.|Hidden in the dumpster. E to leave.|Escondido en el contenedor. E para salir.
A POLÍCIA FOI CHAMADA!|THE POLICE WERE CALLED!|¡LLAMARON A LA POLICÍA!
Você despistou a polícia|You lost the police|Despistaste a la policía
Reconheceram a sua roupa! Vão ligar para a polícia|They recognized your clothes! They will call the police|¡Reconocieron tu ropa! Van a llamar a la policía
Você saiu sem nada. Multa: R$_|You left with nothing. Fine: R$_|Saliste sin nada. Multa: R$_
Você teve alta, mas perdeu tudo. Pague na recepção do hospital: R$_|You were discharged but lost everything. Pay at the hospital front desk: R$_|Te dieron el alta, pero lo perdiste todo. Paga en la recepción del hospital: R$_
RECEPÇÃO DO HOSPITAL|HOSPITAL FRONT DESK|RECEPCIÓN DEL HOSPITAL
Pagar a dívida do hospital___R$_|Pay the hospital debt___R$_|Pagar la deuda del hospital___R$_
Você não deve nada ao hospital|You owe the hospital nothing|No le debes nada al hospital
Dívida do hospital paga|Hospital debt paid|Deuda del hospital pagada
Falar com a recepcionista|Talk to the receptionist|Hablar con la recepcionista
Você não tem arma. A loja de armas vende.|You have no weapon. The gun shop sells them.|No tienes arma. La armería las vende.
Sem bandagem. As farmácias vendem.|No bandages. Pharmacies sell them.|Sin vendajes. Las farmacias los venden.
Sua vida já está cheia|Your health is already full|Tu vida ya está llena
Você está muito ferido e não consegue correr. Use bandagem ou kit médico|You are badly hurt and cannot run. Use a bandage or medkit|Estás muy herido y no puedes correr. Usa vendaje o botiquín
Passando a bandagem|Applying the bandage|Poniéndose el vendaje
Comendo|Eating|Comiendo
Bebendo|Drinking|Bebiendo
Sem comida nem água. Lanchonetes e lojas de bebidas vendem.|No food or water. Snack bars and liquor stores sell them.|Sin comida ni agua. Cafeterías y licorerías las venden.
E___Entrar no carro|E___Get in the car|E___Entrar al coche
E___Entrar e ligar os fios|E___Get in and hotwire it|E___Entrar y hacer el puente
Carro destravado! Aperte E para entrar e fazer a ligação direta|Car unlocked! Press E to get in and hotwire it|¡Coche abierto! Pulsa E para entrar y hacer el puente
E___Tomar o carro|E___Take the car|E___Quitar el coche
E___Destravar o carro|E___Unlock the car|E___Abrir el coche
Destravando o carro|Unlocking the car|Abriendo el coche
Você não sabe ligar carros. Compre o livro de elétrica veicular no notebook.|You don't know how to hotwire. Buy the car electrics book on the laptop.|No sabes puentear coches. Compra el libro de electricidad en el portátil.
W S A D dirigem, espaço freia, E sai do carro|W S A D drive, space brakes, E gets out|W S A D conducen, espacio frena, E sale del coche
Ligação direta feita! Leve o carro à oficina clandestina (rosto mascarado no mapa).|Hotwired! Take the car to the chop shop (masked face on the map).|¡Puenteado! Lleva el coche al desguace (rostro enmascarado en el mapa).
Fio errado! O alarme disparou|Wrong wire! The alarm went off|¡Cable equivocado! Sonó la alarma
Carro vendido por R$_|Car sold for R$_|Coche vendido por R$_
O carro afundou!|The car sank!|¡El coche se hundió!
O CARRO VAI EXPLODIR! Saia com E|THE CAR IS GOING TO BLOW! Get out with E|¡EL COCHE VA A EXPLOTAR! Sal con E
Gazua (abre porta comum)|Lockpick (ordinary doors)|Ganzúa (puertas comunes)
Furadeira (cofre pequeno e porta reforçada)|Drill (small safes and reinforced doors)|Taladro (cajas pequeñas y puertas reforzadas)
Munição (|Ammo (|Munición (
(tem_|(have_|(tienes_
Abrir a caixa|Open the box|Abrir la caja
Alicate corta-aço (cadeado)|Bolt cutter (padlocks)|Cizalla (candados)
Broca gigante (cofre do banco)|Giant drill (bank vault)|Broca gigante (bóveda del banco)
Peças de metal (para a bancada)|Metal parts (for the workbench)|Piezas de metal (para el banco de trabajo)
Munição para todas as armas|Ammo for all weapons|Munición para todas las armas
Colete à prova de balas|Bulletproof vest|Chaleco antibalas
Livro: elétrica veicular|Book: car electrics|Libro: electricidad del automóvil
Bancada de criação|Crafting workbench|Banco de trabajo
Fuzil de assalto|Assault rifle|Fusil de asalto
Sem arma|No weapon|Sin arma
Pistola|Pistol|Pistola
Escopeta|Shotgun|Escopeta
Fuzil|Rifle|Fusil
Sanduíche|Sandwich|Sándwich
Energético|Energy drink|Bebida energética
Água|Water|Agua
Sedan usado|Used sedan|Sedán usado
Picape antiga|Old pickup|Camioneta antigua
Hatch esportivo|Sport hatchback|Hatchback deportivo
Jipe de luxo|Luxury SUV|Todoterreno de lujo
LOJA DE FERRAGENS|HARDWARE STORE|FERRETERÍA
LOJA DE ARMAS|GUN SHOP|ARMERÍA
RECEPTADOR|FENCE|PERISTA
Receptador|Fence|Perista
Compra o que você roubou|Buys what you stole|Compra lo que robaste
Casa dos Pinheiros|Pine House|Casa de los Pinos
O carro está na frente da concessionária|The car is in front of the dealership|El coche está frente al concesionario
O balconista não deixa você passar e está falando com a polícia|The clerk won't let you through and is talking to the police|El dependiente no te deja pasar y está hablando con la policía
Balconista: Ei! Aí não pode entrar! Vou chamar a polícia!|Clerk: Hey! You can't go in there! I'm calling the police!|Dependiente: ¡Eh! ¡Ahí no se puede entrar! ¡Voy a llamar a la policía!
Uma viatura viu você em atitude suspeita: saia da vista dela|A patrol car saw you acting suspiciously: get out of its sight|Una patrulla te vio en actitud sospechosa: sal de su vista
No porta-malas só vai o que você roubou|Only stolen goods go in the trunk|En el maletero solo va lo que robaste
FARMÁCIA E MERCADO|PHARMACY AND GROCERIES|FARMACIA Y MERCADO
FARMÁCIA|PHARMACY|FARMACIA
LANCHES|SNACKS|COMIDAS
LOJA DE BEBIDAS|LIQUOR STORE|LICORERÍA
CONCESSIONÁRIA|CAR DEALER|CONCESIONARIO
NOTEBOOK|LAPTOP|PORTÁTIL
BANCO PELA INTERNET|ONLINE BANKING|BANCO EN LÍNEA
CASAS À VENDA|HOUSES FOR SALE|CASAS EN VENTA
FERRAMENTAS PELA INTERNET|TOOLS ONLINE|HERRAMIENTAS EN LÍNEA
ARMAS PELA INTERNET|WEAPONS ONLINE|ARMAS EN LÍNEA
LIVROS E BANCADA|BOOKS AND WORKBENCH|LIBROS Y BANCO DE TRABAJO
CARROS PELA INTERNET|CARS ONLINE|COCHES EN LÍNEA
BANCADA DE CRIAÇÃO|CRAFTING WORKBENCH|BANCO DE TRABAJO
Minha Casa|My House|Mi Casa
MINHA CASA|MY HOUSE|MI CASA
Casa do Lago|Lake House|Casa del Lago
Casa do Parque|Park House|Casa del Parque
Casa da Praia|Beach House|Casa de la Playa
Casas|Houses|Casas
Casa|House|Casa
Carros|Cars|Coches
Carro_|Car_|Coche_
Desligar o alarme|Disable the alarm|Desactivar la alarma
Arrombar a porta (gazua)|Pick the lock (lockpick)|Forzar la puerta (ganzúa)
Furar a porta reforçada (furadeira)|Drill the reinforced door (drill)|Taladrar la puerta reforzada (taladro)
Cortar o cadeado (alicate)|Cut the padlock (bolt cutter)|Cortar el candado (cizalla)
Fechar a porta|Close the door|Cerrar la puerta
Abrir a porta|Open the door|Abrir la puerta
Furar o cofre gigante (broca)|Drill the giant vault (giant drill)|Perforar la bóveda gigante (broca)
Furar o cofre (furadeira)|Drill the safe (drill)|Taladrar la caja fuerte (taladro)
Esconder na lixeira|Hide in the dumpster|Esconderse en el contenedor
Usar o notebook|Use the laptop|Usar el portátil
Pegar a caixa|Pick up the box|Recoger la caja
Usar a bancada|Use the workbench|Usar el banco de trabajo
Dormir e salvar|Sleep and save|Dormir y guardar
Roubar_|Steal_|Robar_
Celular|Phone|Móvil
Relógio|Watch|Reloj
Colar de ouro|Gold necklace|Collar de oro
Colar de perolas|Pearl necklace|Collar de perlas
Colar de brilhantes|Diamond necklace|Collar de diamantes
Colar historico|Historic necklace|Collar histórico
Pulseira de ouro|Gold bracelet|Pulsera de oro
Pulseira de prata|Silver bracelet|Pulsera de plata
Pulseira antiga|Ancient bracelet|Pulsera antigua
Fone de ouvido|Headphones|Auriculares
Anel|Ring|Anillo
Dinheiro|Cash|Dinero
Pilha de dinheiro|Stack of cash|Pila de dinero
Bolsa de grife|Designer bag|Bolso de marca
Mala de couro|Leather suitcase|Maleta de cuero
Mochila impermeavel|Waterproof backpack|Mochila impermeable
Tablet da farmacia|Pharmacy tablet|Tableta de la farmacia
Notebook da oficina|Garage laptop|Portátil del taller
Furadeira da vitrine|Display drill|Taladro de la vitrina
Pistola da vitrine|Display pistol|Pistola de la vitrina
Escopeta da vitrine|Display shotgun|Escopeta de la vitrina
Caixa de mercadoria|Box of goods|Caja de mercancía
Malote do banco|Bank bag|Bolsa del banco
Furadeira|Drill|Taladro
Armas|Weapons|Armas
oficina clandestina|chop shop|taller clandestino
Personagens: Microsoft Rocketbox (MIT).|Characters: Microsoft Rocketbox (MIT).|Personajes: Microsoft Rocketbox (MIT).
Vozes:|Voices:|Voces:
Motor e armas:|Engine and weapons:|Motor y armas:
Sons:|Sounds:|Sonidos:
Carros, árvores e objetos: autores do Sketchfab e Poly Pizza (CC-BY); lista completa em CREDITOS.md|Cars, trees and objects: Sketchfab and Poly Pizza authors (CC-BY); full list in CREDITOS.md|Coches, árboles y objetos: autores de Sketchfab y Poly Pizza (CC-BY); lista completa en CREDITOS.md
Pegue uma arma primeiro (teclas 1 e 2)|Draw a weapon first (keys 1 and 2)|Saca un arma primero (teclas 1 y 2)
Pizza|Pizza|Pizza
Mata 55% da fome.|Eases 55% of hunger.|Quita 55% del hambre.
Mata 45% da fome.|Eases 45% of hunger.|Quita 45% del hambre.
Mata 35% da fome.|Eases 35% of hunger.|Quita 35% del hambre.
Mata 15% da fome.|Eases 15% of hunger.|Quita 15% del hambre.
Mata 60% da sede.|Quenches 60% of thirst.|Quita 60% de la sed.
Mata 25% da sede.|Quenches 25% of thirst.|Quita 25% de la sed.
9 segundos correndo sem|Run for 9 seconds without|9 segundos corriendo sin
cansar. Mata 10% da sede.|tiring. Quenches 10% of thirst.|cansarte. Quita 10% de la sed.
Energético: 9 segundos correndo sem cansar|Energy drink: 9 seconds running without tiring|Energizante: 9 segundos corriendo sin cansarte
Nos espaços só vão armas, comida, bebida, curativos e placas de colete|Slots only take weapons, food, drinks, medical items and vest plates|En los espacios solo van armas, comida, bebida, curas y placas de chaleco
Aí não vai: 1 pistola, 2 fuzil ou escopeta, 3 e 4 comida ou bebida, 5 curativo, 6 placa|Wrong slot: 1 pistol, 2 rifle or shotgun, 3 and 4 food or drink, 5 medical, 6 plate|Ahí no va: 1 pistola, 2 fusil o escopeta, 3 y 4 comida o bebida, 5 cura, 6 placa
MODO ROUBO: 1 pistola, 2 fuzil, 3 a 6 comida, curativo e placa. F manda deitar no chão|ROBBERY MODE: 1 pistol, 2 rifle, 3 to 6 food, medical and plate. F orders everyone down|MODO ROBO: 1 pistola, 2 fusil, 3 a 6 comida, cura y placa. F ordena tirarse al suelo
Espaço_|Slot_|Espacio_
_vazio. Abra a mochila (Tab) e arraste algo para ele|_is empty. Open the backpack (Tab) and drag something to it|_vacío. Abre la mochila (Tab) y arrastra algo
Arraste para um espaço, ou para fora da mochila para jogar no chão (Shift: joga todos)      Tab ou botão direito: fecha|Drag to a slot, or out of the backpack to drop it (Shift: drop all)      Tab or right click: close|Arrastra a un espacio, o fuera de la mochila para tirarlo (Shift: todos)      Tab o clic derecho: cerrar
Você largou no chão:_|You dropped:_|Soltaste en el suelo:_
FERRAMENTAS|TOOLS|HERRAMIENTAS
Ferramentas e espaços|Tools and slots|Herramientas y espacios
SUCATA|SCRAP|CHATARRA
Sucata eletrônica|Electronic scrap|Chatarra electrónica
Sucata metálica|Metal scrap|Chatarra metálica
Sucata comum|Common scrap|Chatarra común
Sucata: +|Scrap: +|Chatarra: +
sucata:_|scrap:_|chatarra:_
_eletrônica,|_electronic,|_electrónica,
_metálica,|_metal,|_metálica,
_comum|_common|_común
_e 1 furadeira|_and 1 drill|_y 1 taladro
Vasculhe lixeiras, arrombe cofres e portas. Use na aba CRAFT|Search dumpsters, break into safes and doors. Use the CRAFT tab|Registra contenedores, fuerza cajas fuertes y puertas. Usa la pestaña CRAFT
Falta material. Vasculhe lixeiras ou arrombe cofres e portas para achar sucata|Missing material. Search dumpsters or break into safes and doors to find scrap|Falta material. Registra contenedores o fuerza cajas fuertes y puertas para hallar chatarra
Vasculhe lixeiras (F), arrombe cofres, alarmes e portas|Search dumpsters (F), break into safes, alarms and doors|Registra contenedores (F), fuerza cajas fuertes, alarmas y puertas
E   Esconder na lixeira      F   Vasculhar o lixo|E   Hide in the dumpster      F   Search the trash|E   Esconderse en el contenedor      F   Registrar la basura
E   Esconder na lixeira      (já vasculhada hoje)|E   Hide in the dumpster      (already searched today)|E   Esconderse en el contenedor      (ya registrado hoy)
+ Chave de fenda|+ Screwdriver|+ Destornillador
Vasculhar o lixo|Search the trash|Registrar la basura
(já vasculhada hoje)|(already searched today)|(ya registrado hoy)
Nada de útil nesta lixeira. Procure outra|Nothing useful in this dumpster. Try another|Nada útil en este contenedor. Busca otro
Vasculhando o lixo|Searching the trash|Registrando la basura
Você já vasculhou esta lixeira hoje. Procure outra|You already searched this dumpster today. Find another|Ya registraste este contenedor hoy. Busca otro
CRAFTAR|CRAFT|FABRICAR
Falta material|Missing material|Falta material
Só na bancada|Workbench only|Solo en el banco
+ 1 furadeira|+ 1 drill|+ 1 taladro
Gazua improvisada|Makeshift lockpick|Ganzúa improvisada
Chave de fenda improvisada|Makeshift screwdriver|Destornillador improvisado
Alicate improvisado|Makeshift bolt cutters|Cizalla improvisada
Furadeira improvisada|Makeshift drill|Taladro improvisado
Broca gigante com sucata|Giant drill from scrap|Broca gigante con chatarra
Placa de colete improvisada|Makeshift vest plate|Placa de chaleco improvisada
Você fez:_|You made:_|Hiciste:_
MISSÕES DE HOJE|TODAY'S JOBS|MISIONES DE HOY
Dias seguidos:_|Days in a row:_|Días seguidos:_
Prêmio: R$_|Reward: R$_|Premio: R$_
FEITO|DONE|HECHO
Roube R$_|Steal R$_|Roba R$_
Roube_|Steal_|Roba_
_em 4 minutos|_in 4 minutes|_en 4 minutos
Golpe de R$_|Heist of R$_|Golpe de R$_
_sem ser visto|_without being seen|_sin ser visto
Venda 1 carro roubado na oficina clandestina|Deliver 1 stolen car to the chop shop|Entrega 1 coche robado en el desguace
Missões novas hoje: veja na mochila (Tab)|New jobs today: check the backpack (Tab)|Misiones nuevas hoy: mira la mochila (Tab)
Missão contra o relógio:_|Job against the clock:_|Misión contrarreloj:_
MISSÃO CUMPRIDA|JOB DONE|MISIÓN CUMPLIDA
Missão cumprida: R$_|Job done: R$_|Misión cumplida: R$_
_na sua conta do banco|_in your bank account|_en tu cuenta del banco
REPUTAÇÃO: NÍVEL_|REPUTATION: LEVEL_|REPUTACIÓN: NIVEL_
Nível máximo|Max level|Nivel máximo
Nível_|Level_|Nivel_
Suba de nível com golpes, missões e fugas|Level up with heists, jobs and getaways|Sube de nivel con golpes, misiones y fugas
O receptador paga 5% a mais|The fence pays 5% more|El perista paga 5% más
O receptador paga 10% a mais|The fence pays 10% more|El perista paga 10% más
O receptador paga 20% a mais|The fence pays 20% more|El perista paga 20% más
A loja de ferragens cobra 10% a menos|The hardware store charges 10% less|La ferretería cobra 10% menos
As missões pagam 50% a mais|Jobs pay 50% more|Las misiones pagan 50% más
As missões pagam o dobro|Jobs pay double|Las misiones pagan el doble
Você arromba 20% mais rápido|You break in 20% faster|Fuerzas 20% más rápido
A internet cobra 10% a menos|Online stores charge 10% less|Internet cobra 10% menos
A polícia desiste de você mais cedo|The police give up on you sooner|La policía desiste de ti antes
pistola|pistol|pistola
fuzil|rifle|fusil
comida|food|comida
curativo|medical|cura
placa|plate|placa
Segure X   Furtar em silêncio|Hold X   Pickpocket quietly|Mantén X   Robar en silencio
Furtando...|Pickpocketing...|Robando...
Fique atrás e perto|Stay behind and close|Quédate detrás y cerca
Fique atrás e perto, sem correr|Stay behind and close, no running|Quédate detrás y cerca, sin correr
Você foi percebido!|You were noticed!|¡Te han notado!
+ Balas da pistola do guarda:_|+ Rounds from the guard's pistol:_|+ Balas de la pistola del guardia:_
+ Pistola do guarda. Balas:_|+ Guard's pistol. Rounds:_|+ Pistola del guardia. Balas:_
Que porra é essa? O que pensa que está fazendo?|What the fuck is this? What do you think you're doing?|¿Qué mierda es esto? ¿Qué crees que estás haciendo?
Alguém liga pra polícia! Tão me roubando!|Somebody call the police! I'm being robbed!|¡Que alguien llame a la policía! ¡Me están robando!
Central, preciso de reforço! Levaram a minha arma!|Dispatch, I need backup! They took my gun!|¡Central, necesito refuerzos! ¡Se llevaron mi arma!
Guardas! Socorro! Pegaram a minha arma!|Guards! Help! They took my gun!|¡Guardias! ¡Ayuda! ¡Me quitaron el arma!
Parado aí! Tô chegando!|Stop right there! I'm coming!|¡Quieto ahí! ¡Ya voy!
Cartão de crédito|Credit card|Tarjeta de crédito
Cartão da vítima: R$_|Victim's card: R$_|Tarjeta de la víctima: R$_
pagando com ele|paying with it|pagando con ella
Ouviram o barulho! Alguém vem ver o que é: esconda-se|They heard the noise! Someone is coming to check: hide|¡Oyeron el ruido! Alguien viene a ver qué es: escóndete
Mas que barulho é esse?|What the hell is that noise?|¿Pero qué ruido es ese?
Que porra é essa? Socorro, polícia!|What the fuck is this? Help, police!|¿Qué mierda es esto? ¡Auxilio, policía!
CARROS ENCOMENDADOS|CARS ON ORDER|AUTOS ENCARGADOS
ENCOMENDA ENTREGUE|ORDER DELIVERED|ENCARGO ENTREGADO
ENCOMENDA: + R$_|ORDER: + R$_|ENCARGO: + R$_
Encomenda: carro muito batido|Order: car too damaged|Encargo: auto demasiado dañado
Inteiro paga mais. Leve à oficina clandestina|Undamaged pays more. Take it to the chop shop|Entero paga más. Llévalo al desguace
até R$_|up to R$_|hasta R$_
Sedã moderno|Modern sedan|Sedán moderno
Sedã de 1983|1983 sedan|Sedán de 1983
Sedã dos anos 80|80s sedan|Sedán de los 80
Cupê japonês|Japanese coupe|Cupé japonés
Picape japonesa|Japanese pickup|Camioneta japonesa
Picape cabine dupla|Double cab pickup|Camioneta doble cabina
Casa à venda: ver o preço|House for sale: see the price|Casa en venta: ver el precio
Entrar em casa|Enter home|Entrar en casa
Sair de casa|Leave home|Salir de casa
Pegar água e comida|Get water and food|Tomar agua y comida
Lava-jato: ver o negócio|Car wash: see the business|Autolavado: ver el negocio
Lanchonete: ver o negócio|Diner: see the business|Cafetería: ver el negocio
Posto de gasolina: ver o negócio|Gas station: see the business|Gasolinera: ver el negocio
Oficina: ver o negócio|Workshop: see the business|Taller: ver el negocio
Pintura e motor|Paint and engine|Pintura y motor
PINTURA E MOTOR|PAINT AND ENGINE|PINTURA Y MOTOR
Suas casas não têm mais lugar para isto. Compre outra casa|Your houses have no room left for this. Buy another house|Tus casas no tienen más lugar para esto. Compra otra casa
Entre em uma casa sua para colocar este móvel|Go inside one of your houses to place this furniture|Entra en una casa tuya para colocar este mueble
Esta casa não tem mais lugar para isto. Use outra casa sua|This house has no room left for this. Use another of your houses|Esta casa no tiene más lugar para esto. Usa otra casa tuya
Não há outro lugar livre nesta casa|There is no other free spot in this house|No hay otro lugar libre en esta casa
Despiste a polícia antes de entrar em casa|Lose the police before going home|Despista a la policía antes de entrar en casa
A casa é sua! Ela aparece marcada no mapa|The house is yours! It is marked on the map|¡La casa es tuya! Aparece marcada en el mapa
CASA NOVA|NEW HOUSE|CASA NUEVA
Casa em_|House in_|Casa en_
Marcado no mapa (M)|Marked on the map (M)|Marcado en el mapa (M)
A máquina está repondo. Espere um pouco|The machine is restocking. Wait a little|La máquina se está reponiendo. Espera un poco
Você comeu um lanche e bebeu água|You had a snack and some water|Comiste algo y bebiste agua
LAVA-JATO|CAR WASH|AUTOLAVADO
LANCHONETE|DINER|CAFETERÍA
POSTO DE GASOLINA|GAS STATION|GASOLINERA
OFICINA|WORKSHOP|TALLER
Comprar o negócio|Buy the business|Comprar el negocio
Rende por dia: R$_|Earns per day: R$_|Rinde por día: R$_
Pode ser fiscalizado.|It can be inspected.|Puede ser inspeccionado.
Dinheiro do caixa|Cash in the till|Dinero de la caja
Cai direto na sua conta.|Goes straight to your account.|Va directo a tu cuenta.
Guarda até 3 dias. Venha buscar.|Holds up to 3 days. Come and get it.|Guarda hasta 3 días. Ven a buscarlo.
Pegar|Take|Tomar
Melhoria: nível_|Upgrade: level_|Mejora: nivel_
Rende mais e deposita na conta.|Earns more and pays into your account.|Rinde más y deposita en la cuenta.
Rende mais e tem menos multa.|Earns more and gets fewer fines.|Rinde más y tiene menos multas.
Rende mais por dia.|Earns more per day.|Rinde más por día.
Multa da fiscalização|Inspection fine|Multa de la inspección
Fechado: não rende até pagar.|Closed: earns nothing until paid.|Cerrado: no rinde hasta pagar.
Melhoria feita: o negócio rende mais|Upgrade done: the business earns more|Mejora hecha: el negocio rinde más
Multa paga: o negócio abriu de novo|Fine paid: the business is open again|Multa pagada: el negocio abrió de nuevo
NEGÓCIO COMPRADO|BUSINESS BOUGHT|NEGOCIO COMPRADO
O negócio é seu! Ele rende na virada de cada dia|The business is yours! It pays at the end of each day|¡El negocio es tuyo! Rinde al terminar cada día
Seus negócios renderam R$_|Your businesses earned R$_|Tus negocios rindieron R$_
. A fiscalização fechou um deles: pague a multa lá|. Inspectors closed one of them: pay the fine there|. La inspección cerró uno: paga la multa allí
Traga um carro comprado|Bring a car you bought|Trae un auto comprado
Pare o seu carro aqui perto|Park your car near here|Estaciona tu auto aquí cerca
e fale de novo.|and talk again.|y habla de nuevo.
Pintura azul|Blue paint|Pintura azul
Pintura bege|Beige paint|Pintura beige
Pintura branca|White paint|Pintura blanca
Pintura grafite|Graphite paint|Pintura grafito
Pintura laranja|Orange paint|Pintura naranja
Pintura prata|Silver paint|Pintura plateada
Pintura preta|Black paint|Pintura negra
Pintura verde|Green paint|Pintura verde
Pintura vermelha|Red paint|Pintura roja
Pintura vinho|Wine paint|Pintura vino
Pintura nova para o seu carro.|New paint for your car.|Pintura nueva para tu auto.
já tem|you have it|ya tienes
Motor nível_|Engine level_|Motor nivel_
Corre mais e arranca melhor.|Faster, with better acceleration.|Corre más y acelera mejor.
Motor no nível máximo|Engine at maximum level|Motor en el nivel máximo
Carro pintado|Car painted|Auto pintado
Motor novo instalado|New engine installed|Motor nuevo instalado
Precisa de reputação nível_|You need reputation level_|Necesitas reputación nivel_
Preparação começou! O lugar está marcado no mapa|Preparation started! The place is marked on the map|¡Empezó la preparación! El lugar está marcado en el mapa
Golpe perdido. Prepare tudo de novo|Heist lost. Prepare everything again|Golpe perdido. Prepara todo de nuevo
Preparação cancelada|Preparation cancelled|Preparación cancelada
Observe o lugar de perto, sem máscara:_|Watch the place up close, without a mask:_|Observa el lugar de cerca, sin máscara:_
_de 20 s|_of 20 s|_de 20 s
Leve na mochila:_|Carry in your backpack:_|Lleva en la mochila:_
Deixe um carro de fuga a até 60 m do lugar|Leave a getaway car within 60 m of the place|Deja un auto de fuga a menos de 60 m del lugar
Roube aqui: R$_|Steal here: R$_|Roba aquí: R$_
_de R$_|_of R$_|_de R$_
Despiste a polícia e tire a máscara|Lose the police and take off the mask|Despista a la policía y quítate la máscara
GOLPE COMPLETO|HEIST COMPLETE|GOLPE COMPLETO
COLEÇÃO COMPLETA|COLLECTION COMPLETE|COLECCIÓN COMPLETA
CONQUISTA|ACHIEVEMENT|LOGRO
Cem mil no bolso|A hundred thousand|Cien mil en el bolsillo
Primeiro milhão|First million|Primer millón
Casa nova|New house|Casa nueva
Vida de luxo|Life of luxury|Vida de lujo
Empresário|Business owner|Empresario
Magnata|Tycoon|Magnate
Negócio no topo|Top business|Negocio en la cima
Grande golpe|Big heist|Gran golpe
Lenda do crime|Crime legend|Leyenda del crimen
Colecionador|Collector|Coleccionista
Museu particular|Private museum|Museo privado
Motor no máximo|Engine maxed out|Motor al máximo
CASA BAIXA|LOW-END HOUSE|CASA BAJA
CASA MÉDIA|MID-RANGE HOUSE|CASA MEDIA
CASA ALTA|HIGH-END HOUSE|CASA ALTA
CASA DE ELITE|ELITE HOUSE|CASA DE ÉLITE
Área perigosa|Dangerous area|Zona peligrosa
Casa com garagem|House with garage|Casa con garaje
Cama e notebook|Bed and laptop|Cama y portátil
2 móveis: armário ou baú|2 pieces: cabinet or chest|2 muebles: armario o baúl
1 bancada|1 workbench|1 banco de trabajo
Sala e cozinha com máquina|Living room and kitchen with vending machine|Sala y cocina con máquina
Sala e cozinha|Living room and kitchen|Sala y cocina
Garagem para 1 carro|Garage for 1 car|Garaje para 1 auto
Garagem para 2 carros|Garage for 2 cars|Garaje para 2 autos
Quarto com cama grande|Bedroom with a large bed|Dormitorio con cama grande
Quarto com cama|Bedroom with a bed|Dormitorio con cama
2 armários e 2 baús|2 cabinets and 2 chests|2 armarios y 2 baúles
3 armários e 2 baús|3 cabinets and 2 chests|3 armarios y 2 baúles
3 armários e 3 baús|3 cabinets and 3 chests|3 armarios y 3 baúles
Caixa eletrônico em casa|ATM at home|Cajero en casa
Bancada incluída|Workbench included|Banco de trabajo incluido
SUA|YOURS|TUYA
Marcar no mapa|Mark on the map|Marcar en el mapa
Pontos verdes: casas à venda. Clique em um ponto para ver a casa|Green dots: houses for sale. Click a dot to see the house|Puntos verdes: casas en venta. Haz clic en un punto para ver la casa
Comprar por R$_|Buy for R$_|Comprar por R$_
Colocar aqui|Place here|Colocar aquí
Colocar em casa|Place at home|Colocar en casa
Clique: colocar      R: outro lugar      Botão direito: cancelar|Click: place      R: another spot      Right button: cancel|Clic: colocar      R: otro lugar      Botón derecho: cancelar
Clique para comprar. Os pacotes chegam na porta de casa      E ou ESC: fecha|Click to buy. Packages arrive at your door      E or ESC: close|Clic para comprar. Los paquetes llegan a tu puerta      E o ESC: cerrar
DEPARTAMENTOS|DEPARTMENT STORE|DEPARTAMENTOS
NEGÓCIOS|BUSINESSES|NEGOCIOS
NEGÓCIO|BUSINESS|NEGOCIO
GOLPES|HEISTS|GOLPES
Compre, melhore e pegue o dinheiro no local|Buy, upgrade and collect the cash on site|Compra, mejora y recoge el dinero en el lugar
Fechado pela fiscalização: pague a multa no local|Closed by inspectors: pay the fine on site|Cerrado por la inspección: paga la multa en el lugar
GOLPE NO BANCO CENTRAL|CENTRAL BANK HEIST|GOLPE AL BANCO CENTRAL
GOLPE NA LOTÉRICA|LOTTERY SHOP HEIST|GOLPE A LA LOTERÍA
GOLPE NA JOALHERIA|JEWELRY STORE HEIST|GOLPE A LA JOYERÍA
Reputação: nível_|Reputation: level_|Reputación: nivel_
Observar, ferramenta, carro de fuga, roubo e despiste|Watch, tool, getaway car, robbery and escape|Observar, herramienta, auto de fuga, robo y escape
Feito:_|Done:_|Hecho:_
Preparar|Prepare|Preparar
Desistir|Give up|Desistir
COLEÇÕES|COLLECTIONS|COLECCIONES
CONQUISTAS|ACHIEVEMENTS|LOGROS
Sua casa|Your house|Tu casa
LUXO|LUXURY|LUJO
TECNOLOGIA|TECHNOLOGY|TECNOLOGÍA
RELÍQUIAS|RELICS|RELIQUIAS
Quadro: Pôr do sol no mar|Painting: Sunset at sea|Cuadro: Atardecer en el mar
Quadro: Serra azul|Painting: Blue mountains|Cuadro: Sierra azul
Quadro: Campo de trigo|Painting: Wheat field|Cuadro: Campo de trigo
Quadro: Noite na cidade|Painting: City at night|Cuadro: Noche en la ciudad
Quadro: Floresta|Painting: Forest|Cuadro: Bosque
Quadro: Barco à vela|Painting: Sailboat|Cuadro: Velero
Quadro: Composição|Painting: Composition|Cuadro: Composición
Quadro: Círculos|Painting: Circles|Cuadro: Círculos
Quadro: Ondas|Painting: Waves|Cuadro: Olas
Quadro: Frutas na mesa|Painting: Fruit on a table|Cuadro: Frutas en la mesa
Quadro: Deserto|Painting: Desert|Cuadro: Desierto
Quadro: Inverno|Painting: Winter|Cuadro: Invierno
Vaso antigo|Ancient vase|Jarrón antiguo
Taça de ouro|Golden cup|Copa de oro
Na mochila pequena só cabe 1 obra de arte por vez: leve ao porta-malas|A small backpack holds only 1 artwork at a time: take it to the trunk|En la mochila pequeña solo cabe 1 obra de arte: llévala al maletero
Na mochila média só cabem 2 obras de arte por vez: leve ao porta-malas|A medium backpack holds only 2 artworks at a time: take them to the trunk|En la mochila mediana solo caben 2 obras de arte: llévalas al maletero
Na mochila grande só cabem 3 obras de arte por vez: leve ao porta-malas|A large backpack holds only 3 artworks at a time: take them to the trunk|En la mochila grande solo caben 3 obras de arte: llévalas al maletero
Uma testemunha viu a obra de arte e descreveu o seu carro para a polícia!|A witness saw the artwork and described your car to the police!|¡Un testigo vio la obra de arte y describió tu auto a la policía!
Obra de arte só chega de carro: estacione perto daqui|Artwork must arrive by car: park nearby|Las obras de arte llegan en auto: estaciona cerca
Ponha a obra de arte no porta-malas antes de entrar no carro|Put the artwork in the trunk before getting in the car|Pon la obra de arte en el maletero antes de subir al auto
Uma viatura reconheceu o seu carro pela descrição: fuja ou troque de carro|A patrol car recognized your car from the description: flee or switch cars|Una patrulla reconoció tu auto por la descripción: huye o cambia de auto
MANSÃO|MANSION|MANSIÓN
Piscina e bairro murado|Pool and gated estate|Piscina y barrio cerrado
Caixa eletrônico e máquina|ATM and vending machine|Cajero y máquina
Garagem para 4 carros|Garage for 4 cars|Garaje para 4 coches
5 armários e 3 baús já incluídos|5 lockers and 3 chests included|5 armarios y 3 baúles incluidos
Oficina: cor, rodão e neon|Workshop: paint, rims and neon|Taller: color, llantas y neón
Esportivo japonês|Japanese sports car|Deportivo japonés
Superesportivo V10|V10 supercar|Superdeportivo V10
Hiperesportivo|Hypercar|Hiperdeportivo
Clássico das corridas de rua.|A street racing classic.|Clásico de las carreras callejeras.
Motor V10, colado no chão.|V10 engine, glued to the road.|Motor V10, pegado al suelo.
O mais rápido da cidade.|The fastest in town.|El más rápido de la ciudad.
Já vem com aerofólio.|Comes with a spoiler.|Ya viene con alerón.
PERSONALIZAR|CUSTOMIZE|PERSONALIZAR
Personalizar os carros|Customize the cars|Personalizar los coches
Pare o seu carro na frente da|Park your car in front of the|Deja tu coche delante de la
mansão e entre de novo.|mansion and come back in.|mansión y vuelve a entrar.
Carro escolhido. Troque para|Selected car. Switch to|Coche elegido. Cambia para
mexer em outro da garagem.|work on another one.|trabajar en otro.
10 cores para o seu carro.|10 colors for your car.|10 colores para tu coche.
10 modelos de roda esportiva,|10 sports rim models,|10 modelos de llanta deportiva,
maiores que as originais.|bigger than stock.|más grandes que las originales.
Neon embaixo|Underglow neon|Neón inferior
Luz colorida debaixo do carro.|Colored light under the car.|Luz de color bajo el coche.
8 modelos de aerofólio.|8 spoiler models.|8 modelos de alerón.
Rodas originais|Stock wheels|Ruedas originales
Volta para a roda de fábrica.|Back to the factory wheels.|Vuelve a la rueda de fábrica.
Rodão modelo|Big rims model|Llanta modelo
Roda esportiva, maior que a original.|Sports rim, bigger than stock.|Llanta deportiva, más grande.
Sem neon|No neon|Sin neón
Apaga a luz de baixo.|Turns the underglow off.|Apaga la luz de abajo.
Neon azul|Blue neon|Neón azul
Neon roxo|Purple neon|Neón morado
Neon rosa|Pink neon|Neón rosa
Neon verde|Green neon|Neón verde
Neon vermelho|Red neon|Neón rojo
Neon branco|White neon|Neón blanco
Este carro já vem com aerofólio|This car already has a spoiler|Este coche ya trae alerón
Sem aerofólio|No spoiler|Sin alerón
Aerofólio modelo|Spoiler model|Alerón modelo
Vai montado na traseira.|Mounted on the back.|Va montado atrás.
Rodas trocadas|Wheels changed|Ruedas cambiadas
Neon instalado|Neon installed|Neón instalado
Aerofólio instalado|Spoiler installed|Alerón instalado
O carro está na garagem da sua casa|The car is in your garage|El coche está en tu garaje
Rodão|Big rims|Llantas
Aerofólio|Spoiler|Alerón
Pintura|Paint|Pintura
Trocar|Switch|Cambiar
Abrir|Open|Abrir
grátis|free|gratis
Usar|Use|Usar
O baile de 1962|The 1962 ball|El baile de 1962
A condessa roubada|The stolen countess|La condesa robada
O jogo proibido|The forbidden game|El juego prohibido
A última música|The last song|La última canción
A receita secreta|The secret recipe|La receta secreta
A rota do porto|The harbor route|La ruta del puerto
Hoje o prefeito dançou com a minha avó no salão do hotel.|Today the mayor danced with my grandmother at the hotel ballroom.|Hoy el alcalde bailó con mi abuela en el salón del hotel.
No fim da noite ele deu a ela um relógio de bolso.|At the end of the night he gave her a pocket watch.|Al final de la noche le regaló un reloj de bolsillo.
Ela nunca contou isso para o meu avô.|She never told my grandfather about it.|Ella nunca se lo contó a mi abuelo.
Achei uma carta do prefeito dentro do álbum da família.|I found a letter from the mayor inside the family album.|Encontré una carta del alcalde en el álbum familiar.
Ele pede o relógio de volta: a hora gravada é uma prova.|He wants the watch back: the time on it is evidence.|Pide el reloj de vuelta: la hora marcada es una prueba.
Prova de quê? A vovó só chora quando pergunto.|Evidence of what? Grandma just cries when I ask.|¿Prueba de qué? La abuela solo llora cuando pregunto.
O relógio parou às 23h40, a hora em que o hotel pegou fogo.|The watch stopped at 11:40 pm, when the hotel caught fire.|El reloj paró a las 23:40, cuando se incendió el hotel.
O prefeito disse que estava em casa. Ele mentiu.|The mayor said he was at home. He lied.|El alcalde dijo que estaba en casa. Mintió.
Mandei o relógio para a casa de um primo.|I sent the watch to a cousin's house.|Mandé el reloj a la casa de un primo.
Guardei o relógio atrás do esconderijo desta casa.|I kept the watch in the hiding place of this house.|Guardé el reloj en el escondite de esta casa.
Se você juntou as quatro páginas, já sabe a senha:|If you gathered the four pages, you know the password:|Si juntaste las cuatro páginas, ya sabes la clave:
a hora em que tudo parou.|the time when everything stopped.|la hora en que todo se detuvo.
O museu diz que o retrato da condessa queimou em 1985.|The museum says the countess portrait burned in 1985.|El museo dice que el retrato de la condesa ardió en 1985.
Eu restaurei aquela moldura. Não havia cinza de tinta.|I restored that frame. There was no trace of burnt paint.|Yo restauré ese marco. No había ceniza de pintura.
Alguém trocou a tela antes do incêndio.|Someone swapped the canvas before the fire.|Alguien cambió el lienzo antes del incendio.
Segui o caminhão do museu até uma casa de rico.|I followed the museum truck to a rich man's house.|Seguí el camión del museo hasta la casa de un rico.
O dono paga por quadros que ninguém pode ver.|The owner pays for paintings nobody may see.|El dueño paga por cuadros que nadie puede ver.
Ele chama a coleção de jardim secreto.|He calls the collection his secret garden.|Llama a la colección su jardín secreto.
Entrei na festa dele como garçom.|I got into his party as a waiter.|Entré en su fiesta como camarero.
A condessa estava na parede do escritório, sorrindo.|The countess was on the office wall, smiling.|La condesa estaba en la pared del despacho, sonriendo.
Saí de lá com ela debaixo do avental.|I left with her under my apron.|Salí de allí con ella debajo del delantal.
Não posso devolver sem ser preso, nem vender sem ser morto.|I can't return her without jail, nor sell her and live.|No puedo devolverla sin ir preso, ni venderla y vivir.
Ela ficou aqui, bem escondida.|She stayed here, well hidden.|Se quedó aquí, bien escondida.
A senha é o ano em que ela queimou.|The password is the year she burned.|La clave es el año en que ardió.
Em 1994 a fábrica fez só um cartucho dourado.|In 1994 the factory made a single golden cartridge.|En 1994 la fábrica hizo un solo cartucho dorado.
O jogo mostrava o mapa desta cidade, rua por rua.|The game showed the map of this city, street by street.|El juego mostraba el mapa de esta ciudad, calle por calle.
A polícia mandou recolher tudo.|The police had them all recalled.|La policía mandó retirarlos todos.
Joguei a cópia ruim. Tem uma fase que não termina.|I played the bad copy. One level never ends.|Jugué la copia mala. Hay un nivel que no termina.
O herói entra em casas e procura quatro bilhetes.|The hero enters houses looking for four notes.|El héroe entra en casas y busca cuatro notas.
Achei engraçado. Depois achei um bilhete na gaveta.|I laughed. Then I found a note in my drawer.|Me hizo gracia. Luego hallé una nota en el cajón.
O programador sumiu na semana do lançamento.|The programmer vanished on release week.|El programador desapareció la semana del estreno.
O último código dele diz: o tesouro é de verdade.|His last line of code says: the treasure is real.|Su último código dice: el tesoro es de verdad.
Estou olhando para a minha parede de outro jeito.|I look at my wall differently now.|Ahora miro mi pared de otra manera.
O cartucho original está comigo, nesta casa.|The original cartridge is with me, in this house.|El cartucho original está conmigo, en esta casa.
Quem chegou até aqui jogou direito.|If you got this far, you played it right.|Quien llegó hasta aquí jugó bien.
A senha é o ano da fábrica.|The password is the year of the factory.|La clave es el año de la fábrica.
Tocamos no bar do porto para nove pessoas.|We played at the harbor bar for nine people.|Tocamos en el bar del puerto para nueve personas.
Uma delas era dona de gravadora.|One of them owned a record label.|Una de ellas era dueña de una discográfica.
Ela pediu a última música de novo, três vezes.|She asked for the last song again, three times.|Pidió la última canción otra vez, tres veces.
O disco vendeu um milhão. O nome na capa não é o nosso.|The record sold a million. The name on it isn't ours.|El disco vendió un millón. El nombre no es el nuestro.
O empresário assinou tudo sozinho.|The manager signed everything by himself.|El representante lo firmó todo él solo.
A banda acabou no estacionamento.|The band broke up in the parking lot.|La banda se acabó en el aparcamiento.
Invadi o escritório dele pela janela.|I broke into his office through the window.|Entré en su despacho por la ventana.
Tirei da parede o disco de ouro que era nosso.|I took our gold record off the wall.|Quité de la pared el disco de oro que era nuestro.
Deixei um violão quebrado no lugar.|I left a broken guitar in its place.|Dejé una guitarra rota en su lugar.
Os quatro da banda têm um pedaço desta história.|All four band members hold a piece of this story.|Los cuatro de la banda tienen parte de esta historia.
O disco está aqui até o dia do nosso último show.|The record stays here until the day of our last show.|El disco está aquí hasta el día de nuestro último show.
A senha é o número de pessoas daquela noite.|The password is how many people were there that night.|La clave es cuántas personas había aquella noche.
A vovó dizia que o bolo dela derrubava presidentes.|Grandma said her cake could bring down presidents.|La abuela decía que su pastel derribaba presidentes.
Eu achava que era modo de falar.|I thought it was just a saying.|Yo creía que era un decir.
Hoje um homem de terno veio comprar a receita.|Today a man in a suit came to buy the recipe.|Hoy un hombre de traje vino a comprar la receta.
Ofereceram cem mil pela receita. Depois duzentos.|They offered a hundred thousand. Then two hundred.|Ofrecieron cien mil por la receta. Luego doscientos.
O caderno tem uma página colada em outra.|Two pages of the notebook are glued together.|El cuaderno tiene una página pegada a otra.
No meio delas há nomes, não ingredientes.|Between them there are names, not ingredients.|Entre ellas hay nombres, no ingredientes.
A confeitaria era o ponto de encontro dos espiões.|The bakery was the meeting point for spies.|La pastelería era el punto de encuentro de los espías.
Cada cobertura era um recado diferente.|Each frosting was a different message.|Cada cobertura era un mensaje distinto.
Morango queria dizer: fuja hoje.|Strawberry meant: run today.|Fresa quería decir: huye hoy.
Escondi o caderno. O bolo eu continuo fazendo.|I hid the notebook. I still bake the cake.|Escondí el cuaderno. El pastel lo sigo haciendo.
Se veio pela receita, leve também o segredo.|If you came for the recipe, take the secret too.|Si viniste por la receta, llévate también el secreto.
A senha é a cobertura de quem precisa fugir.|The password is the frosting of those who must run.|La clave es la cobertura de quien debe huir.
O capitão entra sem farol na terça de lua nova.|The captain sails in dark on new moon Tuesday.|El capitán entra sin luces el martes de luna nueva.
As caixas de peixe pesam demais para ser peixe.|The fish boxes are too heavy to be fish.|Las cajas de pescado pesan demasiado para ser pescado.
Pagam bem para eu não perguntar.|They pay me well not to ask.|Pagan bien para que no pregunte.
Abri uma caixa. Dentro havia só uma bússola velha.|I opened a box. Inside was just an old compass.|Abrí una caja. Dentro solo había una brújula vieja.
Ela não aponta para o norte.|It doesn't point north.|No apunta al norte.
O capitão quase me jogou no mar.|The captain almost threw me overboard.|El capitán casi me tira al mar.
A bússola aponta sempre para o farol antigo.|The compass always points to the old lighthouse.|La brújula apunta siempre al faro antiguo.
O avô dele afundou um navio cheio de prata ali.|His grandfather sank a ship full of silver there.|Su abuelo hundió allí un barco lleno de plata.
Três homens já morreram procurando.|Three men have already died looking for it.|Tres hombres ya murieron buscándolo.
Peguei a bússola e larguei o porto.|I took the compass and left the harbor.|Tomé la brújula y dejé el puerto.
Se está lendo isto, eu já fui embora da cidade.|If you are reading this, I have already left town.|Si lees esto, ya me fui de la ciudad.
A senha é a noite em que o capitão chega.|The password is the night the captain arrives.|La clave es la noche en que llega el capitán.
Relógio de bolso|Pocket watch|Reloj de bolsillo
Retrato da condessa|Portrait of the countess|Retrato de la condesa
Cartucho dourado|Golden cartridge|Cartucho dorado
Disco de ouro|Gold record|Disco de oro
Caderno da vovó|Grandma's notebook|Cuaderno de la abuela
Bússola do capitão|Captain's compass|Brújula del capitán
Diamante azul|Blue diamond|Diamante azul
Moeda do Império|Empire coin|Moneda del Imperio
Máscara de bronze|Bronze mask|Máscara de bronce
Câmera de 1920|1920 camera|Cámara de 1920
Pé na tábua|Pedal to the metal|A fondo
Dirigiu de tudo|Drove everything|Condujo de todo
Guarda-roupa novo|New wardrobe|Ropero nuevo
Estilo completo|Complete style|Estilo completo
Dono do bairro|King of the block|Dueño del barrio
Bisbilhoteiro|Snooper|Fisgón
Primeira história|First story|Primera historia
Histórias da cidade|Stories of the city|Historias de la ciudad
Achado raro|Rare find|Hallazgo raro
Relíquias perdidas|Lost relics|Reliquias perdidas
Van|Van|Furgoneta
Superesportivo azul|Blue supercar|Superdeportivo azul
Superesportivo laranja|Orange supercar|Superdeportivo naranja
ÁLBUM|ALBUM|ÁLBUM
CARROS QUE VOCÊ DIRIGIU|CARS YOU DROVE|COCHES QUE CONDUJISTE
ROUPAS QUE VOCÊ USOU|CLOTHES YOU WORE|ROPA QUE USASTE
CASAS QUE SÃO SUAS|HOUSES YOU OWN|CASAS QUE SON TUYAS
HISTÓRIAS|STORIES|HISTORIAS
As páginas estão dentro das casas|The pages are inside the houses|Las páginas están dentro de las casas
Marcar|Mark|Marcar
ITENS RAROS|RARE ITEMS|OBJETOS RAROS
ITEM RARO|RARE ITEM|OBJETO RARO
RARO|RARE|RARO
TROFÉUS|TROPHIES|TROFEOS
TROFÉU|TROPHY|TROFEO
Ficam em cofres escondidos atrás de quadros e tapetes|They are in safes hidden behind paintings and rugs|Están en cajas fuertes ocultas tras cuadros y alfombras
Item raro: ele fica no seu álbum (Tab) e na estante da sua casa|Rare item: it goes to your album (Tab) and to the shelf in your house|Objeto raro: queda en tu álbum (Tab) y en el estante de tu casa
História completa: o item raro dela já é seu|Story complete: its rare item is already yours|Historia completa: su objeto raro ya es tuyo
O cofre com senha está marcado no mapa|The password safe is marked on the map|La caja con clave está marcada en el mapa
A próxima página está marcada no mapa|The next page is marked on the map|La próxima página está marcada en el mapa
Você já sabe a senha: o cofre está marcado no mapa|You know the password: the safe is marked on the map|Ya sabes la clave: la caja está marcada en el mapa
Cofre com senha. Leia as 4 páginas de:|Password safe. Read the 4 pages of:|Caja con clave. Lee las 4 páginas de:
Abrir o cofre com senha|Open the password safe|Abrir la caja con clave
Digitando a senha|Typing the password|Escribiendo la clave
Tem um cofre escondido aqui!|There is a hidden safe here!|¡Hay una caja fuerte oculta aquí!
Levantar o tapete|Lift the rug|Levantar la alfombra
Olhar atrás do quadro|Look behind the painting|Mirar detrás del cuadro
Ler a página|Read the page|Leer la página
Página_|Page_|Página_
_de 4|_of 4|_de 4
E fecha|E closes|E cierra
Cofre escondido|Hidden safe|Caja oculta
NOVO DONO:_|NEW OWNER:_|NUEVO DUEÑO:
_(novo dono)|_(new owner)|_(nuevo dueño)
preços 20% menores|20% lower prices|precios 20% más bajos
caixa com o dobro de dinheiro|register with twice the money|caja con el doble de dinero
segurança particular: a polícia chega mais rápido|private security: the police arrive faster|seguridad privada: la policía llega más rápido
SHOW NA PRAÇA|SHOW IN THE SQUARE|SHOW EN LA PLAZA
CARGA NO PORTO|CARGO AT THE PORT|CARGA EN EL PUERTO
INFORMANTE|INFORMANT|INFORMANTE
Comprar uma dica do informante (R$ 400)|Buy a tip from the informant (R$ 400)|Comprar una pista del informante (R$ 400)
Carga importada|Imported cargo|Carga importada
Você agiu demais neste bairro: o policiamento foi reforçado|You did too much in this area: police presence was increased|Actuaste demasiado en este barrio: se reforzó la vigilancia
(Policiamento reforçado)|(Increased police)|(Vigilancia reforzada)
HOJE À NOITE: show na praça do Centro. Muita gente distraída|TONIGHT: show in the downtown square. Lots of distracted people|ESTA NOCHE: show en la plaza del Centro. Mucha gente distraída
HOJE À NOITE: chegou carga importada no porto, com dois vigias|TONIGHT: imported cargo arrived at the port, with two guards|ESTA NOCHE: llegó carga importada al puerto, con dos vigilantes
Ele não confia em você ainda. Volte com reputação nível 2|He does not trust you yet. Come back with reputation level 2|Aún no confía en ti. Vuelve con reputación nivel 2
Por hoje é só. Amanhã tem mais|That is all for today. More tomorrow|Es todo por hoy. Mañana hay más
A dica custa R$ 400|The tip costs R$ 400|La pista cuesta R$ 400
DICA: o lugar mais cheio de dinheiro hoje é_|TIP: the place with the most money today is_|PISTA: el lugar con más dinero hoy es_
. Marquei no mapa|. I marked it on the map|. Lo marqué en el mapa
DICA: tem coisa boa acontecendo agora. Marquei no mapa|TIP: something good is happening now. I marked it on the map|PISTA: algo bueno está pasando ahora. Lo marqué en el mapa
DICA: tem um item raro num cofre. Marquei no mapa|TIP: there is a rare item in a safe. I marked it on the map|PISTA: hay un objeto raro en una caja fuerte. Lo marqué en el mapa
RACHA|STREET RACE|CARRERA
º de_|_of_|º de_
º LUGAR|_PLACE|º LUGAR
Volta:_|Lap:_|Vuelta:_
%   Tempo:_|%   Time:_|%   Tiempo:_
Uma volta. Siga os círculos|One lap. Follow the circles|Una vuelta. Sigue los círculos
Pare o carro no círculo por 3 s. Inscrição: R$ 500|Stop the car in the circle for 3 s. Entry: R$ 500|Para el coche en el círculo 3 s. Inscripción: R$ 500
Despiste a polícia antes de correr|Lose the police before racing|Despista a la policía antes de correr
A inscrição custa R$ 500|The entry costs R$ 500|La inscripción cuesta R$ 500
A POLÍCIA DESCOBRIU O RACHA! Termine a volta e ganhe o dobro|THE POLICE FOUND THE RACE! Finish the lap and earn double|¡LA POLICÍA DESCUBRIÓ LA CARRERA! Termina la vuelta y gana el doble
Você abandonou o racha|You left the race|Abandonaste la carrera
JÁ!|GO!|¡YA!
E   Assaltar o turista|E   Rob the tourist|E   Asaltar al turista
E   Levar o carro (a chave ficou nele)|E   Take the car (the key is in it)|E   Llevarse el coche (la llave está puesta)
Pescar|Fish|Pescar
Agora não: a polícia está atrás de você|Not now: the police are after you|Ahora no: la policía te persigue
Linha na água. Espere o peixe fisgar e aperte E|Line in the water. Wait for a bite and press E|Línea en el agua. Espera a que pique y pulsa E
Cedo demais: o peixe fugiu|Too early: the fish got away|Demasiado pronto: el pez huyó
FISGOU!|BITE!|¡PICÓ!
Aperte E agora|Press E now|Pulsa E ahora
Demorou: o peixe escapou|Too slow: the fish escaped|Muy lento: el pez escapó
MALA PERDIDA|LOST SUITCASE|MALETA PERDIDA
Você pescou:_|You caught:_|Pescaste:_
Tilápia|Tilapia|Tilapia
Tainha|Mullet|Lisa
Robalo|Sea bass|Róbalo
Dourado|Golden dorado|Dorado
Bota velha|Old boot|Bota vieja
Cor da mochila|Backpack color|Color de la mochila
Mochila com cor nova|Backpack recolored|Mochila con color nuevo
'''


def listas():
    l = [[p.replace('_', ' ') for p in x.split('|')] for x in T.strip('\n').split('\n')]
    assert all(len(x) == 3 for x in l), [x for x in l if len(x) != 3]
    l.sort(key=lambda x: -len(x[0]))                       # frases longas primeiro, para uma curta nao estragar a longa
    return [x[0] for x in l], [x[1] for x in l], [x[2] for x in l]
