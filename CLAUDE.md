# Sombra Urbana (Unreal 5.8, só Blueprint)

Responda em português. O usuário quer que você vá **direto ao código do que ele pediu**, sem reler o projeto.

## Como trabalhar aqui
1. Abra `SISTEMAS.md`, ache a linha do que foi pedido e abra **só** os arquivos dessa linha.
2. Para um sistema novo, leia só a ficha dele em `Docs/gdd/` (não leia `Docs/GDD_original.md` inteiro).
3. Mude o script, rode, teste só a cena afetada e **atualize a linha em `SISTEMAS.md`**.
4. Um sistema = um script. Não misture sistemas no mesmo arquivo. Tudo fica dentro desta pasta.

## Rodar (feche a Unreal antes; um editor por vez, o PC tem 16 GB)
- `Ferramentas\rodar.ps1 <script>`: sem janela (malhas, materiais, personagens).
- `Ferramentas\rodar.ps1 <script> -Editor`: editor escondido (Blueprints e tudo que mexe no nível ou usa raios).
- `Ferramentas\testes\testar.ps1 cena1,cena2`: abre o jogo, mede e fotografa em `testes\fotos`. As cenas estão no topo de `testar.py`.
- `Ferramentas\rodar.ps1 testes\colisao.py -Editor`: confere se ruas, pontes e entradas estão livres.

- `Ferramentas\testes\jogar.ps1 <roteiro>`: joga sozinho e fotografa. Roteiros em `testes/jogar.py`, qual usar em `SISTEMAS.md`.

## Publicar toda atualização
O usuário pediu que toda atualização pronta e testada suba para o GitHub (`weslleyjonas3785/Sombra-Urbana`) e atualize o `.exe`: rode `Ferramentas\publicar.ps1 "o que mudou"` no fim do trabalho. Precisa do `gh` com login feito pelo usuário. O repositório é público: não envie `Content` nem assets da Epic soltos (o `.gitignore` já cuida).

## Convenções
- O código do jogo fica nos textos `Ferramentas/roubo/*.bp`; nunca edite o Blueprint pela Unreal, o script sobrescreve.
- Posições em metros no `layout.json`: Unreal x = (x-1008)*100, y = (y-567)*100, z = z*100. Mar em z=0.
- Prédio: frente no -Y local, ângulo `ang` em radianos. Interiores usam coordenadas locais do prédio.
- Outliner: a pasta `Cidade` é toda gerada por `3_povoar.py`. Mudança manual ali se perde.
- `ue_4_nivel.py` refaz o nível do zero: depois dele rode `ue_5_jogo.py` e `3_povoar.py`.

## Armadilhas já descobertas
- Não há Visual Studio: nada de C++.
- Blueprint é escrito em texto (DSL do EditorToolset). Falha só aparece no log. Variável nova só existe para o grafo uns segundos depois (os scripts já esperam 4 s).
- No DSL, `MakeArray` aceita um item só; nós puros são reavaliados a cada uso (guarde sorteios em variável).
- Em ator de Blueprint colocado no nível, `set_material` e `relative_rotation` por propriedade se perdem. Use variável + BeginPlay, e `set_relative_location_and_rotation`.
- Raios (line trace) não funcionam em commandlet: use `-Editor`.
- Material com vidro não aceita Nanite.
- Ossos dos personagens Rocketbox têm hífen: `Bip01-L-Hand`. O corpo olha para +Y (gire -90).