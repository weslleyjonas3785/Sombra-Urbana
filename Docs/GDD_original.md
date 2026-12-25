# Game Design Document (GDD) — Projeto Stealth Heist (Unreal Engine 5.8)

> **Instrução para IA (Claude):** Utilize este documento como especificação técnica e de design completa para arquitetar sistemas, Blueprints, classes C++, estruturas de dados (`FStruct`), tabelas de dados (`UDataTable`), IA (`Behavior Trees` / `State Trees`) e UI (`UMG`) na **Unreal Engine 5.8**.

---

## 1. Visão Geral do Projeto
* **Engine:** Unreal Engine 5.8 (terceira pessoa / Third Person Template).
* **Gênero:** Stealth / Simulação de Crime / Mundo Aberto / Sobrevivência Leve.
* **Premissa:** O jogador explora duas grandes cidades ligadas por pontes. O objetivo principal é planejar e executar furtos silenciosos sem ser visto e sem matar ninguém (embora o combate e a fuga armada sejam opções emergenciais), lavando/vendendo o lucro, adquirindo propriedades, veículos e equipamentos.
* **Câmera:** Terceira Pessoa (Spring Arm + Camera), com transição para visão isométrica/top-down ao abrir o mapa (`M`).

---

## 2. Mundo, Mapa e Exploração
* **Estrutura do Mapa:** Mapa grande composto por **duas cidades grandes** conectadas por pontes.
* **Edifícios Acessíveis:** Nem todo prédio é acessível. Apenas:
  1. Casas compradas pelo jogador.
  2. Locais interativos/roubáveis sinalizados por **símbolos flutuantes/marcadores** (casas, lojas, lotéricas, bancos, joalherias, farmácias, imobiliárias, etc.).
  * *Interiores:* Todos os locais acessíveis possuem cômodos e mobília completa.
* **Mapa Global (Tecla `M`):** Exibe o mapa em visão **isométrica (de cima)** com ícones dos locais acessíveis, casas disponíveis/compradas, receptadores e serviços.
* **Mini-Mapa:** Localizado no canto inferior direito da tela. Durante perseguições, a borda/área do mini-mapa **pisca em vermelho** de forma sutil (sem obstruir a visão da navegação).

---

## 3. Ciclo de Dia/Noite e Clima
* **Duração do Ciclo (Tempo Real):**
  * **Dia:** 40 minutos.
  * **Noite:** 20 minutos.
* **Iluminação Dinâmica:** Ao anoitecer, as luzes dos postes, praças e janelas das casas acendem automaticamente (`Night Lighting Manager`).
* **Clima:** Sistema dinâmico de **chuva** (partículas Niagara + ajuste de rugosidade/poças nos materiais).
* **Impacto na Gameplay (Risco vs. Recompensa):**
  * **Noite:** Maior facilidade para furtar sem ser visto, porém o lucro de estabelecimentos comerciais é menor (ex.: lanchonetes e lojas com caixas vazios).
  * **Dia:** Maior movimento de NPCs e risco, porém caixas cheios e maior retorno financeiro em comércios.

---

## 4. Loop Principal de Roubo (Stealth & Heist)

### 4.1. Ativação do Modo Roubo
1. O jogador entra em um beco ou local sem movimento.
2. Ativa o **Modo Roubo** -> equipa visualmente uma **máscara preta de ninja**.
3. *Atenção:* Se qualquer NPC avistar o jogador com a máscara equipada, ele se afasta assustado e liga imediatamente para a polícia.

### 4.2. Infiltração e Desativação de Alarmes
1. O jogador localiza o **Sistema de Alarmes** do local.
2. Realiza um **minigame/task simples** para desativar o alarme.
   * **Sucesso:** Libera o acesso pela **porta dos fundos** (padrão para todos os locais, exceto Bancos e Lotéricas, que ficam em ruas principais/becos com layouts específicos).
   * **Erro:** Dispara o alarme -> O jogador deve fugir rapidamente sem ser visto e desativar o Modo Roubo.

### 4.3. Saque e Fuga
1. O jogador explora o interior em busca de itens de valor.
2. Após saquear e sair sem ser visto, desativa o Modo Roubo para voltar a circular normalmente entre os NPCs.

---

## 5. Sistema de Loot, Raridade e Inventário

### 5.1. Raridade dos Itens (Baseada em Cor de Fundo no UI)
Os itens têm spawn aleatório (`RNG`), com preços baseados em valores reais (ex.: notebook R$ 3.000, celular R$ 2.000). Quanto maior o valor, menor a chance de aparecer:
* **Azul** (Comum/Incomum)
* **Verde**
* **Amarelo**
* **Vermelho**
* **Dourado**
* **Roxo** (Ultra Raro / Alto Valor)

### 5.2. Inventário em Slots (Mochila)
* **Capacidade Inicial da Mochila:** 15 slots.
* Cada objeto ocupa uma quantidade específica de slots dependendo do seu tamanho.
* Mochilas maiores podem ser compradas na Loja de Roupas (valores progressivamente mais altos).

---

## 6. IA, Polícia, Combate e Consequências

### 6.1. Comportamento dos NPCs
* Andam e vivem sua rotina normalmente pelo mapa.
* Reagem ao jogador mascarado (fogem e chamam a polícia).
* Reagem à reputação/dívida do jogador (ficam desconfiados se ele estiver "sujo" com a lei).

### 6.2. Sistema Policial e Perseguição
* Quando acionada (alarme ou denúncia), a polícia vai ao local do furto e procura ativamente, inclusive checando **tambores grandes de lixo** e esconderijos.
* **Opções do Jogador:**
  * Esconder-se fora da linha de visão (ex.: arbustos, becos, interiores).
  * Roubar veículos para fugir.
  * Atirar e matar policiais (combate armado).
* **Desistência:** Se o jogador se esconder sem ser visto e permanecer oculto por **20 segundos**, a polícia desiste da busca, entra nas viaturas e vai embora.

### 6.3. Receptadores e Economia de Risco
* Existe **1 Receptador em cada cidade** que compra o loot roubado e paga em dinheiro vivo.
* O jogador precisa **depositar o dinheiro**. Caso seja preso ou morto carregando dinheiro em espécie ou itens roubados, **perde tudo**.

### 6.4. Prisão, Morte e Sistema de Dívidas
| Evento | Sequência Visual | Penalidade Financeira | Consequência se NÃO pagar a dívida |
| :--- | :--- | :--- | :--- |
| **Preso** | Cutscene/Spawn saindo da **Delegacia** sem nenhum item/dinheiro em mãos. | Saldo negativo (fiança/dívida com a lei). | Fica "sujo" com a polícia; maior chance de ser preso mesmo sem fazer nada; NPCs desconfiam; abordagens e revistas policiais constantes (frequência escala com o tamanho da dívida). |
| **Morto** | Cutscene/Spawn saindo do **Hospital**. | Conta hospitalar pendente. | Preço de bandagens aumenta nas farmácias; hospitais recusam/atrasam atendimento, aumentando o tempo de espera para sair ao morrer novamente. |

---

## 7. Sobrevivência e Status do Jogador
* **Estamina:** Consumida ao correr.
* **Fome e Sede:** Caem gradualmente com o tempo, obrigando o jogador a comprar comida e água nas lojas/lanchonetes.

---

## 8. Empregos (Reconhecimento / Recon)
* Trabalhos comuns que pagam pouco por serviço.
* **Função Estratégica:** Permitem ao jogador entrar legalmente em locais alvo para mapear câmeras, fiação de alarmes e rotas de fuga.
  * *Exemplo:* Aceitar emprego de zelador na lotérica para memorizar a posição dos fios do alarme antes do assalto.

---

## 9. Progressão: Livros de Habilidade
Compráveis pelo jogador para desbloquear bônus passivos:
1. **Elétrica:** Permite cortar fios e desativar alarmes mais rápido, com menor chance de erro.
2. **Engenharia:** Facilita arrombar portas, desativar alarmes de carros, etc.
3. **Furtividade:** Reduz o ruído dos passos e melhora a camuflagem em arbustos/esconderijos.

---

## 10. Lojas e Equipamentos
* **Loja de Armas:** Venda de armas de fogo, acessórios e munição.
* **Loja de Roupas:** Venda de mochilas maiores (mais slots de inventário; as maiores são muito caras).
* **Coletes Balísticos:** Diferentes níveis de proteção que absorvem mais tiros.

---

## 11. Imobiliárias e Propriedades (Safehouses)
* **Limite:** Máximo de **4 casas** simultâneas no mapa (sempre em locais diferentes, nunca próximas uma da outra).
* **Compra:** Ao falar com a imobiliária, abre o mapa da cidade com as casas disponíveis marcadas em **verde**. Após a compra, a localização fica marcada no mapa.
* **Estrutura de Cada Casa:**
  * **Garagem** própria.
  * **Armário de Loot:** 50 slots para guardar itens roubados.
  * **Armário de Armas:** 30 slots para armas e munições.
* **Venda:** Para trocar uma casa estando no limite de 4, o jogador deve vendê-la na imobiliária por **50% do valor pago**.
  * *Aviso de Perda:* Se os armários contiverem itens, o jogo exibe um alerta de confirmação. Ao confirmar, **todos os itens dos baús são perdidos permanentemente**.

---

## 12. Veículos e Porta-Malas
O jogador pode comprar carros ou roubar para fugir. Cada categoria de veículo possui capacidade de carga distinta no porta-malas:

| Categoria de Veículo | Capacidade do Porta-Malas | Preço |
| :--- | :--- | :--- |
| **Hatch** | 80 slots | Base |
| **Sedan** | 120 slots | Intermediário |
| **Picape** | 160 slots | Alto |
| **Van** | 220 slots | Muito Alto |

---

## 13. Balanceamento Econômico (Tetos de Valor)
* **Roubo a Banco:** Lucro máximo de até **2.000.000** (maior recompensa do jogo).
* **Casas:** Valores de até **800.000**.
* **Carros:** Valores de até **1.100.000**.
* **Eletrônicos e Itens Comuns:** Baseados em preços reais (ex.: notebook = 3.000, celular = 2.000).

---

## 14. Sugestão de Arquitetura Técnica na Unreal Engine 5.8
* **Core Frameworks:** `GameInstance` (persistência de dinheiro, dívidas, casas compradas e livros lidos), `GameMode` (ciclo dia/noite e spawn policial).
* **Sistemas Baseados em Dados (`UDataTable` / `FStruct`):**
  * `FItemData`: ID, Nome, TamanhoEmSlots, PreçoBase, RaridadeEnum (Azul, Verde, Amarelo, Vermelho, Dourado, Roxo), Ícone.
  * `FPropertyData`: ID, Preço, Localização, TagDeMapa, GaragemRef, BauLoot(50), BauArmas(30).
* **IA (`AIController` + `Behavior Tree` / `State Tree`):**
  * `AIPerception` (visão e audição ajustados pelo livro de Furtividade e máscara de roubo).
  * Timer de 20 segundos em estado de `Searching` antes da transição para `Leaving`.
* **UI (`UMG`):**
  * Widget do Mini-Mapa (Render Target / Material com pulso vermelho nas bordas).
  * Widget do Mapa Isométrico (`M`).
  * Grid de Inventário com validação dinâmica de slots.