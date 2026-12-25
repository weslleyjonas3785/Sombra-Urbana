# Arquitetura

## GDD 14: Sugestão de Arquitetura Técnica na Unreal Engine 5.8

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

