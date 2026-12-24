# SfBlocks

Compact machines for Slimefun. Each machine is a single block that needs no power and replaces one of Slimefun's multiblocks, which keep working. The machines have their own textures on Java (resource pack) and on Bedrock (Geyser).

The pack also draws 108 Slimefun items (resources, tools and weapons), the plugin adjusts two Slimefun tools (the Explosive Pickaxe and the Icy Bow), and on Java the Slimefun guide opens as a book with pictures.

![The 11 machines on Java](docs/machines.png)

## Machines

| Machine | ID | What it does |
| --- | --- | --- |
| Compact Crafting Table | `COMPACT_ENHANCED_CRAFTING_TABLE` | Enhanced Crafting Table recipes |
| Compact Magic Workbench | `COMPACT_MAGIC_WORKBENCH` | Magic Workbench recipes |
| Compact Armor Forge | `COMPACT_ARMOR_FORGE` | Armor Forge recipes |
| Compact Smeltery | `COMPACT_SMELTERY` | Smeltery recipes |
| Compact Ore Grinder | `COMPACT_ORE_GRINDER` | Ore Crusher and Grind Stone recipes |
| Compact Ore Washer | `COMPACT_ORE_WASHER` | Washes sifted ore into dusts |
| Compact Panning Machine | `COMPACT_PANNING_MACHINE` | Pans gravel and soul sand |
| Compact Compressor | `COMPACT_COMPRESSOR` | Compressor recipes |
| Compact Pressure Chamber | `COMPACT_PRESSURE_CHAMBER` | Pressure Chamber recipes |
| Compact Juicer | `COMPACT_JUICER` | Juicer recipes |
| Compact Table Saw | `COMPACT_TABLE_SAW` | Table Saw recipes |

They are in the Slimefun guide, in the "Compact Machines" group. Each one is crafted in the Enhanced Crafting Table, with the blocks of the matching multiblock as its recipe. The Compact Crafting Table can also be made in a regular crafting table: a crafting table on top of a dispenser.

The compact tables have a 3x3 grid: lay out the recipe and click the arrow. The other machines process whatever goes into the left slots on their own and put the result in the right slots. Breaking a machine gives back the block and whatever was inside.

![Compact Crafting Table on Java, with drawn tools in the inventory](docs/menu.png)

## Items

![The 108 drawn items](docs/items.png)

These are every item in Slimefun's resources group (dusts, ingots, alloys, 4 to 24 carat gold, crystals...), some from the misc group, and 26 tools and weapons, each with its own look: the Explosive Pickaxe is made of TNT with a fuse, the Smelter's Pickaxe has a molten core, the soulbound ones carry a purple rune, and so on. The bows have their pulling frames. The trident has a drawn icon and the regular 3D model in hand.

Slimefun gives each item its own `custom_model_data` number. The Java pack overrides Minecraft's item definitions to pick the drawing by that number, so items without a number keep their normal look. On Bedrock, Geyser does the same through its item mappings. Bows and the trident keep their normal look on Bedrock, because a Geyser custom item loses the bow's charging and the trident's throw.

## Slimefun adjustments

- Explosive Pickaxe: Slimefun breaks the 3x3 around the block whatever it is (dirt, sand, wood). With the plugin, it only breaks the surrounding blocks a pickaxe can mine. The Explosive Shovel already keeps to shovel blocks in Slimefun itself.
- Icy Bow: Slimefun freezes only players; a mob that gets hit just gets two seconds of slowness, which barely shows. With the plugin, a mob that gets hit freezes (it shakes with frost) and stays still for three seconds. Nothing changes for players.

## Guide book

On Java with the pack, right-clicking the Slimefun guide opens a book instead of the chest menu. The first page lists the item groups. An item's page shows its icon, its group, the machine that makes it (and the compact machine that does the same), the recipe in a 3x3 grid with the game's own slot look, its description and what it is used in. Every item, group and machine is a link, and each page ends with "‹ Back" and "Home". The first page also has a search and a link to the classic guide.

Sneaking while right-clicking opens Slimefun's own menu, as does the "Classic guide" link. Bedrock players and players without the pack get Slimefun's menu as before. `/sfguide` (alias `/guia`) opens the book, back on the last page seen.

The pictures are glyphs of the pack's font `sfblocks:guide`, one for each icon listed in `guide.txt`. Vanilla items point at the player's own textures, so nothing is copied from Minecraft. Blocks show one face, not the 3D look of the inventory.

## Requirements

- Paper 26.3. The resource pack uses format 97.
- Slimefun. The plugin was tested with Slimefun-Legacy 4.1.86 and uses that version's menu and block storage API.
- Geyser-Spigot, to compile. It is optional on the server: without it nobody plays on Bedrock, and nothing needs changing.
- To build the packs: Python 3 with Pillow (`pip install pillow`).

## Installation

1. Compile with JDK 21 or newer:

   ```sh
   PAPER_DIR=/path/to/server SLIMEFUN=/path/to/Slimefun.jar GEYSER=/path/to/Geyser-Spigot.jar ./build.sh
   ```

   `PAPER_DIR` is the folder of a Paper server that has run once: the Paper API comes from its `libraries/` folder. Put the resulting `SfBlocks.jar` in `plugins/`.
2. Start the server once. The plugin writes `plugins/SfBlocks/states.txt`, with the note block states of that game version. The `states.txt` in this repository is Paper 26.3's; for another version, copy yours over it.
3. Build the packs with `python make_packs.py`. They go to `dist/`. By default the machines use Tech Reborn's textures; with `--machines drawn` they use the ones drawn in `art.py`. `--language pt_BR` gives Bedrock the Portuguese machine names (the default is `en`). Item numbers come from `items.txt`, which is Slimefun-Legacy 4.1.86's; for another Slimefun version, generate yours with `/sfblocks items` and copy it over. The guide's icons come from `guide.txt`, which `/sfblocks items` writes too; the one here is from a server with Slimefun-Legacy 4.1.86 and a few addons. The jar carries it and copies it to `plugins/SfBlocks/` on the first start, so a pack built from this repository matches; with other addons, run `/sfblocks items` (icons already numbered keep their number), copy `guide.txt` here and build the pack again. `--client-jar` takes the Minecraft client jar (`.minecraft/versions/26.3/26.3.jar`), which tells where each vanilla item's texture is; without it, vanilla items get a question mark in the guide.
4. Java: host `sfblocks-java.zip` at an HTTP address the players can reach. In `plugins/SfBlocks/config.yml`, put that address in `pack-url` and the contents of `dist/java.sha1` in `pack-sha1`. `language` there picks the in-game text: `en` (the default) or `pt_BR`. The pack is offered to players when they join, without being required.
5. Bedrock: copy `sfblocks-bedrock.mcpack` to `plugins/Geyser-Spigot/packs/` and the two `.json` files to `plugins/Geyser-Spigot/custom_mappings/`. In Geyser's `config.yml`, `enable-custom-content` must be `true`.
6. Restart the server.

## How it works

- Each machine is a note block in a state of its own: the instrument of a mob head (zombie, skeleton or creeper), a note from 0 to 15, and powered, with one state for each of the 4 directions. The resource pack draws those states as the machine on Java, and Geyser does the same on Bedrock. The plugin restores the state when a neighbour tries to change it.
- The processing machines are Slimefun's electric machines without the power part.
- On Java, with the pack, the menu background comes from a glyph of the pack's font placed in the title. The filler slots and the craft button, under the arrow, hold invisible items.
- On Bedrock, the plugin puts a marker at the start of the machine menus' titles, and the Bedrock pack's chest screen draws the background when it sees that marker and hides it from the title. The filler slots and the craft button show up empty. The background relies on Geyser's integrated pack, which shows the 5-row menu as a double chest cut down to 5 rows.
- The item drawings and the drawn machines live in `art.py` as 16x16 templates and palettes: `make_packs.py` renders the PNGs on the fly. `vanilla_items.json` holds the Minecraft 26.3 definitions of the items the pack extends, so items without a Slimefun number stay the same.

## Commands

Everyone:

- `/sfguide` (alias `/guia`): opens the guide book. `/sfguide search <text>` (`/sfguide buscar <texto>` in Portuguese) searches it.

Ops only (permission `sfblocks.admin`):

- `/sfblocks recipes`: how many recipes each machine has.
- `/sfblocks state <x> <y> <z>`: the state of the block at that position and whether it is a compact machine.
- `/sfblocks items`: writes every Slimefun item to `plugins/SfBlocks/items.txt`, with its material and `custom_model_data` number, and the guide's icons to `plugins/SfBlocks/guide.txt`.
- `/sfblocks reload`: reads `config.yml` and `guide.txt` again; when `pack-sha1` changed, sends the new pack to the players online.
- `/sfblocks guidetest <player>`: builds every page of the guide for that player, without opening any, and reports the ones that fail.
- `/sfblocks open <player> <x> <y> <z>`: opens the menu of the machine at that position for the player.
- `/sfblocks selftest <x> <y> <z>`: places every machine starting at that position, in the main world, tests state, crafting and processing, and writes the result to `plugins/SfBlocks/selftest.txt`. Only use it on a test server.

## Limitations

- A regular note block, powered and with a zombie, skeleton or creeper head on top, shows a machine's texture. It is still a regular note block.
- In the compact tables, the backpack upgrade does not keep the backpack's contents, and Slimefun's crafting restrictions do not apply.
- On Java without the pack, the machines show as note blocks, the menu has no drawn background, and the craft button is invisible: it is still under where the arrow would be. The guide stays Slimefun's menu.
- The guide's icons are fixed when the pack is built: an item added to Slimefun later shows as a question mark until `/sfblocks items` runs and the pack is rebuilt.
- The Cow Hearder and ExtraTools' Hammer have no `custom_model_data` number, so they have no drawing of their own.
- The in-game text comes in English and Brazilian Portuguese (`src/lang/`); another language is one more file there.

## Credits and license

The default machine textures are from [Tech Reborn](https://github.com/TechReborn/TechReborn), under the MIT license (`textures/LICENSE.md`), with art by Prospector and Yulife. The items and the drawn machines are SfBlocks' own (`art.py`). The code is under the GPL-3.0 (`LICENSE`).
