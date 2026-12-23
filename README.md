# SfBlocks

Máquinas compactas para o Slimefun. Cada máquina é um bloco só e funciona sem energia, no lugar das multiblocos do Slimefun, que continuam funcionando. As máquinas têm textura própria no Java (resource pack) e no Bedrock (Geyser).

![As 11 máquinas no Java](docs/blocos.png)

## Máquinas

| Máquina | ID | O que faz |
| --- | --- | --- |
| Bancada Avançada Compacta | `COMPACT_ENHANCED_CRAFTING_TABLE` | Receitas da Bancada Avançada |
| Bancada Mágica Compacta | `COMPACT_MAGIC_WORKBENCH` | Receitas da Bancada Mágica |
| Forja de Armaduras Compacta | `COMPACT_ARMOR_FORGE` | Receitas da Forja de Armaduras |
| Fundição Compacta | `COMPACT_SMELTERY` | Receitas da Fundição |
| Triturador Compacto | `COMPACT_ORE_GRINDER` | Receitas do Triturador de Minério e do Moedor |
| Lavador de Minério Compacto | `COMPACT_ORE_WASHER` | Lava minério peneirado em pós |
| Peneira Automática Compacta | `COMPACT_PANNING_MACHINE` | Peneira cascalho e areia de almas |
| Compressor Compacto | `COMPACT_COMPRESSOR` | Receitas do Compressor |
| Câmara de Pressão Compacta | `COMPACT_PRESSURE_CHAMBER` | Receitas da Câmara de Pressão |
| Espremedor Compacto | `COMPACT_JUICER` | Receitas do Espremedor |
| Serra Compacta | `COMPACT_TABLE_SAW` | Receitas da Serra de Mesa |

Elas ficam no guia do Slimefun, no grupo "Máquinas Compactas". Cada uma é feita na Bancada Avançada, com os blocos da multibloco correspondente como receita. A Bancada Avançada Compacta também sai de uma bancada comum: bancada de trabalho em cima de um ejetor.

As bancadas compactas têm uma grade 3x3: monte a receita e clique na seta. As outras máquinas processam sozinhas o que entra nos slots da esquerda e põem o resultado nos da direita. Quebrar uma máquina devolve o bloco e o que estava dentro.

![Bancada Avançada Compacta no Java](docs/bancada.png)

## Requisitos

- Paper 26.3. O resource pack é do formato 97.
- Slimefun. O plugin foi testado com o Slimefun-Legacy 4.1.86 e usa a API de menus e de armazenamento de blocos dessa versão.
- Geyser-Spigot, para compilar. No servidor ele é opcional: sem ele, ninguém joga pelo Bedrock e não há o que mudar.
- Para gerar os packs: Python 3 com Pillow (`pip install pillow`).

## Instalação

1. Compile, com JDK 21 ou mais novo:

   ```sh
   PAPER_DIR=/caminho/do/servidor SLIMEFUN=/caminho/Slimefun.jar GEYSER=/caminho/Geyser-Spigot.jar ./build.sh
   ```

   `PAPER_DIR` é a pasta de um servidor Paper que já rodou uma vez: a API do Paper sai da pasta `libraries/` dele. Coloque o `SfBlocks.jar` gerado em `plugins/`.
2. Inicie o servidor uma vez. O plugin grava `plugins/SfBlocks/states.txt`, com os estados de note block dessa versão do jogo. O `states.txt` deste repositório é o do Paper 26.3; para outra versão, copie o seu por cima.
3. Gere os packs com `python make_packs.py`. Eles saem em `dist/`.
4. Java: hospede o `sfblocks-java.zip` em um endereço HTTP que os jogadores alcancem. Em `plugins/SfBlocks/config.yml`, coloque esse endereço em `pack-url` e o conteúdo de `dist/java.sha1` em `pack-sha1`. O pack é oferecido ao jogador quando ele entra, sem ser obrigatório.
5. Bedrock: copie o `sfblocks-bedrock.mcpack` para `plugins/Geyser-Spigot/packs/` e os dois `.json` para `plugins/Geyser-Spigot/custom_mappings/`. No `config.yml` do Geyser, `enable-custom-content` precisa estar `true`.
6. Reinicie o servidor.

## Como funciona

- Cada máquina é uma note block num estado só dela: o instrumento de uma cabeça de mob (zumbi, esqueleto ou creeper), uma nota de 0 a 15 e energizada, com um estado para cada uma das 4 direções. O resource pack desenha esses estados como a máquina no Java, e o Geyser faz o mesmo no Bedrock. O plugin devolve o estado quando um vizinho tenta mudá-lo.
- As máquinas de processar são as máquinas elétricas do Slimefun sem a parte da energia.
- No Java, com o pack, o fundo dos menus vem de um caractere da fonte do pack, colocado no título. Os slots decorativos e o botão de craftar, embaixo da seta, têm itens invisíveis. No Bedrock, os slots decorativos aparecem como vidro cinza e o botão de craftar como uma bancada.

## Comandos

Só para op (permissão `sfblocks.admin`):

- `/sfblocks recipes`: quantas receitas cada máquina tem.
- `/sfblocks state <x> <y> <z>`: o estado do bloco nessa posição e se ele é uma máquina compacta.
- `/sfblocks selftest <x> <y> <z>`: coloca todas as máquinas a partir dessa posição, no mundo principal, testa estado, craft e processamento, e grava o resultado em `plugins/SfBlocks/selftest.txt`. Use só num servidor de teste.

## Limitações

- Uma note block comum, energizada e com uma cabeça de zumbi, esqueleto ou creeper em cima, aparece com a textura de uma máquina. Ela continua sendo uma note block comum.
- Nas bancadas compactas, o upgrade de mochila não mantém o conteúdo da mochila, e as restrições de craft do Slimefun não se aplicam.
- No Java sem o pack, as máquinas aparecem como note blocks, o menu fica sem o fundo desenhado, e o botão de craftar fica invisível: ele continua embaixo de onde fica a seta.
- Os nomes e as mensagens são em português.

## Créditos e licença

As texturas das máquinas são do [Tech Reborn](https://github.com/TechReborn/TechReborn), sob a licença MIT (`textures/LICENSE.md`), com arte de Prospector e Yulife. O código está sob a GPL-3.0 (`LICENSE`).
