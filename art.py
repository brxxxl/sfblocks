"""Pixel art for SfBlocks, drawn in code: 16x16 Slimefun item sprites and the machine faces.

Templates are 16 rows of 16 characters. In item templates '.' is transparent and the digits 1-7 are tones of
the item's colour, from the darkest outline (1) to the brightest glint (7). Letters pick a fixed second colour
given with the item (for stripes, liquids, glows).
"""

import colorsys
import random

from PIL import Image

T = {}  # template name -> 16 rows

T["ingot"] = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "......11111111..",
    ".....1677777651.",
    "....166666665541",
    "...1555555555431",
    "..14444444444331",
    ".144444444443321",
    ".133333333332221",
    ".122222222222211",
    "..1111111111111.",
    "................",
    "................",
]

T["dust"] = [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......11.......",
    "......1661......",
    ".....165541.....",
    "....16554541....",
    "...1655454431...",
    "..165454544431..",
    "..154545444331..",
    ".15454444433321.",
    ".14444443333221.",
    "..111111111111..",
    "................",
]

T["gem"] = [
    "................",
    "................",
    ".....111111.....",
    "....17766541....",
    "...1766655441...",
    "..176665554431..",
    "..166655544331..",
    "..165554443321..",
    "..155544433221..",
    "...1544433221...",
    "....14433221....",
    ".....143321.....",
    "......1321......",
    ".......11.......",
    "................",
    "................",
]

T["lump"] = [
    "................",
    "................",
    "................",
    "......1111......",
    "....11666511....",
    "...1676655441...",
    "..167655544431..",
    "..166554544331..",
    ".1655545443321..",
    ".1555454433321..",
    ".15544443332211.",
    "..14444333222211",
    "..13433322221111",
    "...11222211111..",
    ".....111111.....",
    "................",
]

T["chunk"] = [  # a small lump
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......1111......",
    ".....166541.....",
    "....17655441....",
    "....16554431....",
    "....15544331....",
    "....14433221....",
    ".....133221.....",
    "......1111......",
    "................",
    "................",
]

T["cube"] = [
    "................",
    "................",
    "......1111......",
    "....11766611....",
    "..117666665511..",
    ".17666666555541.",
    ".1556666555544a1",
    ".1aa55555544aa31",
    ".14aaa5554aaa331",
    ".144aaaa4aaa3331",
    ".1444aaa4aa33321",
    ".14444aa4a333321",
    "..1444444333321.",
    "...11444333311..",
    ".....114331.....",
    ".......11.......",
]

T["wafer"] = [
    "................",
    "................",
    "................",
    ".....111111.....",
    "...1176666511...",
    "..176aa6a5aa51..",
    ".176665655554 1.",
    ".16aa5a5aa4aa41.",
    ".1655545444443 1",
    ".15aa4a4aa3aa31.",
    "..154443433331..",
    "...1133333311...",
    ".....111111.....",
    "................",
    "................",
    "................",
]

T["plate"] = [
    "................",
    "................",
    "..111111111111..",
    "..176666666651..",
    "..16a666666a41..",
    "..165555555541..",
    "..165555555541..",
    "..165555555541..",
    "..165555555541..",
    "..165555555541..",
    "..165555555541..",
    "..14a444444a31..",
    "..143333333321..",
    "..111111111111..",
    "................",
    "................",
]

T["bucket"] = [
    "................",
    "................",
    "..111111111111..",
    ".17666666666651.",
    ".1aaaaaaaaaaaa1.",
    ".1aaaaaaaaaaaa1.",
    ".15aaaaaaaaaa41.",
    "..154444444431..",
    "..154444444331..",
    "...1544444331...",
    "...1544443331...",
    "...1544443321...",
    "....15443321....",
    "....11111111....",
    "................",
    "................",
]

T["crystals"] = [
    "................",
    "................",
    "................",
    "................",
    "........1.......",
    ".......171......",
    "...1...161..1...",
    "..171.16541171..",
    "..1651165411651.",
    ".165541654116541",
    ".1554411544154431",
    "................",
    "................",
    "................",
    "................",
    "................",
]

T["cluster"] = [
    "................",
    "................",
    "........1.......",
    ".......171......",
    "...1..16641.....",
    "..171.165411....",
    "..1651654117 1..",
    ".16554165411651.",
    ".15544154416541.",
    ".154431544154431",
    "..1433143315443 1",
    "..11111111111111",
    "................",
    "................",
    "................",
    "................",
]

T["cloth"] = [
    "................",
    "................",
    "................",
    "..111111111111..",
    "..166666666651..",
    "..165555555541..",
    "..15a5a5a5a541..",
    "..155555555541..",
    "..15a5a5a5a541..",
    "..155555555541..",
    "..14444444443 1.",
    "...14444444331..",
    "....111111111...",
    "................",
    "................",
    "................",
]

T["can"] = [
    "................",
    "................",
    "....11111111....",
    "...1766666651...",
    "...1555555541...",
    "...1aaaaaaaa1...",
    "...1bbbbbbbb1...",
    "...1bbbbbbbb1...",
    "...1aaaaaaaa1...",
    "...1bbbbbbbb1...",
    "...1bbbbbbbb1...",
    "...1aaaaaaaa1...",
    "...1544444321...",
    "....11111111....",
    "................",
    "................",
]

T["tape"] = [
    "................",
    "................",
    "................",
    ".....111111.....",
    "...1166666511...",
    "..1665555554 1..",
    "..16541111455 1.",
    ".1654 1..1 4431.",
    ".1554 1..1 4431.",
    ".1554 1..1 4331.",
    "..15441111433 1.",
    "..14444433332 1.",
    "...1133333211...",
    ".....111111.....",
    "................",
    "................",
]

T["chain"] = [
    "................",
    "................",
    "..........111...",
    ".........16651..",
    "........151.41..",
    ".......11451 1..",
    "......165114 1..",
    ".....151.41 1...",
    "....11451 1.....",
    "...165114 1.....",
    "..151.41 1......",
    "..1451 1........",
    "..1441 .........",
    "...11...........",
    "................",
    "................",
]

T["hook"] = [
    "................",
    "................",
    ".......111......",
    "......16651.....",
    "......151541....",
    ".......11541....",
    "........1541....",
    "........1541....",
    "........1541....",
    "..11....1541....",
    ".1651...1541....",
    ".15541.15441....",
    "..154411544 1...",
    "...154444321....",
    "....1111111.....",
    "................",
]


def _clean(rows):
    # Spaces were only used to keep the rows readable while drawing: they are transparent like dots.
    out = []
    for r in rows:
        r = r.replace(" ", ".")
        out.append((r + "." * 16)[:16])
    return out


for _k in T:
    T[_k] = _clean(T[_k])


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(base):
    """Seven tones around a base colour: 1 outline ... 4 base ... 7 glint."""
    r, g, b = (c / 255 for c in hexrgb(base) if True) if isinstance(base, str) else (c / 255 for c in base)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    tones = {}
    for k, (dl, ds) in {1: (-0.42, 0.05), 2: (-0.26, 0.04), 3: (-0.13, 0.02), 4: (0, 0), 5: (0.11, -0.02),
                        6: (0.22, -0.06), 7: (0.36, -0.12)}.items():
        nl = min(0.97, max(0.04, l + dl if dl <= 0 else l + (1 - l) * dl * 1.6))
        ns = min(1, max(0, s + ds))
        # Shadows drift toward blue-violet and lights toward yellow, like hand-made sprites.
        nh = (h + (0.015 if dl < 0 else -0.01) * abs(dl) * 3) % 1
        rr, gg, bb = colorsys.hls_to_rgb(nh, nl, ns)
        tones[str(k)] = (round(rr * 255), round(gg * 255), round(bb * 255), 255)
    return tones


def sprite(template, base, extra=None, seed=0, speckle=0.0, speckle_tones="35", speckle_with=None):
    """Paints a template. extra maps letters to colours (each letter gets the matching base tone of that colour).
    speckle swaps that share of the inner pixels for other tones, of speckle_with's colour when given."""
    tones = ramp(base)
    spk = ramp(speckle_with) if speckle_with else tones
    extras = {}
    for letter, col in (extra or {}).items():
        extras[letter] = ramp(col)
    rows = T[template]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    rnd = random.Random(seed)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch in tones:
                if speckle and ch in "3456" and rnd.random() < speckle:
                    px[x, y] = spk[rnd.choice(speckle_tones) if not speckle_with else ch]
                else:
                    px[x, y] = tones[ch]
            elif ch in extras:
                # The letter takes the tone of the nearest digit on its row, so stripes keep the shading.
                near = next((row[x + d] for d in (1, -1, 2, -2, 3, -3) if 0 <= x + d < 16 and row[x + d] in "1234567"), "4")
                near = "4" if near in "12" else near
                px[x, y] = extras[ch][near]
    return img


def lerp(a, b, t):
    a, b = hexrgb(a), hexrgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


# Slimefun item id -> (template, colour, sprite options). The ids are Slimefun's; Slimefun gives each one its own
# custom_model_data number, which the pack matches.
ITEMS = {
    # ingots and alloys
    "COPPER_INGOT": ("ingot", "#c8693c", {}),
    "TIN_INGOT": ("ingot", "#b9c3cc", {}),
    "SILVER_INGOT": ("ingot", "#dfe4ec", {}),
    "LEAD_INGOT": ("ingot", "#5d5a78", {}),
    "ALUMINUM_INGOT": ("ingot", "#ccd3da", {"speckle": 0.08, "speckle_tones": "56"}),
    "ZINC_INGOT": ("ingot", "#9fb3aa", {}),
    "MAGNESIUM_INGOT": ("ingot", "#d9d3e6", {}),
    "NICKEL_INGOT": ("ingot", "#c9c7a8", {}),
    "COBALT_INGOT": ("ingot", "#3e5fc0", {}),
    "STEEL_INGOT": ("ingot", "#7f8a96", {}),
    "BRONZE_INGOT": ("ingot", "#b07335", {}),
    "BRASS_INGOT": ("ingot", "#caa23d", {}),
    "DURALUMIN_INGOT": ("ingot", "#aebfcc", {"speckle": 0.15, "speckle_with": "#d6dee6"}),
    "BILLON_INGOT": ("ingot", "#c3a79c", {"speckle": 0.15, "speckle_with": "#c8693c"}),
    "ALUMINUM_BRASS_INGOT": ("ingot", "#d8c27a", {"speckle": 0.15, "speckle_with": "#ccd3da"}),
    "ALUMINUM_BRONZE_INGOT": ("ingot", "#cfa45a", {"speckle": 0.15, "speckle_with": "#ccd3da"}),
    "CORINTHIAN_BRONZE_INGOT": ("ingot", "#b8743f", {"speckle": 0.2, "speckle_with": "#e8c04a"}),
    "SOLDER_INGOT": ("ingot", "#8f9188", {"speckle": 0.2, "speckle_with": "#5d5a78"}),
    "DAMASCUS_STEEL_INGOT": ("ingot", "#6f7782", {"speckle": 0.35, "speckle_tones": "26"}),
    "HARDENED_METAL_INGOT": ("ingot", "#474d57", {}),
    "REINFORCED_ALLOY_INGOT": ("ingot", "#55627a", {"speckle": 0.25, "speckle_with": "#9fb0cc"}),
    "FERROSILICON": ("ingot", "#666c74", {"speckle": 0.25, "speckle_with": "#6b7fa8"}),
    "GILDED_IRON": ("ingot", "#c9c4b8", {"speckle": 0.4, "speckle_with": "#e8b830"}),
    "REDSTONE_ALLOY": ("ingot", "#a8241c", {"speckle": 0.2, "speckle_with": "#ff4a30"}),
    "BLISTERING_INGOT": ("ingot", "#a8b84a", {"speckle": 0.15, "speckle_with": "#c8ff40"}),
    "BLISTERING_INGOT_2": ("ingot", "#a0c440", {"speckle": 0.3, "speckle_with": "#c8ff40"}),
    "BLISTERING_INGOT_3": ("ingot", "#98d038", {"speckle": 0.45, "speckle_with": "#d8ff60"}),
    # dusts
    "IRON_DUST": ("dust", "#a3948b", {"speckle": 0.25}),
    "GOLD_DUST": ("dust", "#e2bb3c", {"speckle": 0.25}),
    "COPPER_DUST": ("dust", "#cc7646", {"speckle": 0.25}),
    "TIN_DUST": ("dust", "#bcc5cd", {"speckle": 0.25}),
    "SILVER_DUST": ("dust", "#e2e6ed", {"speckle": 0.25}),
    "LEAD_DUST": ("dust", "#67637f", {"speckle": 0.25}),
    "ALUMINUM_DUST": ("dust", "#d0d6dc", {"speckle": 0.25}),
    "ZINC_DUST": ("dust", "#a3b6ad", {"speckle": 0.25}),
    "MAGNESIUM_DUST": ("dust", "#ddd7ea", {"speckle": 0.25}),
    "SULFATE": ("dust", "#ddd34a", {"speckle": 0.3}),
    "WHEAT_FLOUR": ("dust", "#eee3c8", {"speckle": 0.2}),
    "SIFTED_ORE": ("dust", "#7d7064", {"speckle": 0.3, "speckle_with": "#d8d8d0"}),
    "CRUSHED_ORE": ("lump", "#77706a", {"speckle": 0.35, "speckle_tones": "236"}),
    "PULVERIZED_ORE": ("dust", "#9a948e", {"speckle": 0.35, "speckle_tones": "356"}),
    "PURE_ORE_CLUSTER": ("cluster", "#c4ccd6", {}),
    "TINY_URANIUM": ("dust", "#4f9a3c", {"speckle": 0.3, "speckle_with": "#a8ff60"}),
    # gems and carbon
    "SYNTHETIC_DIAMOND": ("gem", "#8fe3e8", {}),
    "SYNTHETIC_SAPPHIRE": ("gem", "#2f53c8", {}),
    "SYNTHETIC_EMERALD": ("gem", "#2fb85a", {}),
    "CARBONADO": ("gem", "#3a3a42", {}),
    "RAW_CARBONADO": ("lump", "#2e2e34", {"speckle": 0.12, "speckle_tones": "7"}),
    "CARBON": ("lump", "#2f2f31", {}),
    "COMPRESSED_CARBON": ("cube", "#38383b", {"extra": {"a": "#1f1f21"}}),
    "CARBON_CHUNK": ("cluster", "#36363a", {}),
    "STONE_CHUNK": ("chunk", "#8a8a8a", {"speckle": 0.3, "speckle_tones": "35"}),
    "SILICON": ("wafer", "#56617a", {"extra": {"a": "#8fa3c8"}}),
    # radioactive
    "SMALL_URANIUM": ("chunk", "#4f9a3c", {"speckle": 0.3, "speckle_with": "#a8ff60"}),
    "URANIUM": ("lump", "#4a9638", {"speckle": 0.3, "speckle_with": "#a8ff60"}),
    "NEPTUNIUM": ("lump", "#2f8f8a", {"speckle": 0.3, "speckle_with": "#70fff0"}),
    "PLUTONIUM": ("lump", "#a8462e", {"speckle": 0.3, "speckle_with": "#ffb040"}),
    "BOOSTED_URANIUM": ("lump", "#5cb83a", {"speckle": 0.5, "speckle_with": "#e8ff70"}),
    "NETHER_ICE": ("cube", "#b8463f", {"extra": {"a": "#e07a70"}}),
    "ENRICHED_NETHER_ICE": ("cube", "#d9554a", {"extra": {"a": "#ffc0a0"}}),
    # salts
    "SALT": ("crystals", "#ececec", {}),
    "MAGNESIUM_SALT": ("crystals", "#ddd0ee", {}),
    # parts
    "STEEL_PLATE": ("plate", "#7f8a96", {"extra": {"a": "#4c535c"}}),
    "REINFORCED_PLATE": ("plate", "#55627a", {"extra": {"a": "#9fb0cc"}}),
    "CLOTH": ("cloth", "#d8d0bf", {"extra": {"a": "#b9b09c"}}),
    "CHAIN": ("chain", "#8a929c", {}),
    "HOOK": ("hook", "#8a929c", {}),
    "CAN": ("can", "#c3cbd3", {"extra": {"a": "#9aa3ad", "b": "#c4362f"}}),
    "DUCT_TAPE": ("tape", "#9a9ea4", {}),
    "BUCKET_OF_OIL": ("bucket", "#aeb4ba", {"extra": {"a": "#1d1b1a"}}),
    "BUCKET_OF_FUEL": ("bucket", "#aeb4ba", {"extra": {"a": "#d9a321"}}),
}
for _k in (4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24):
    # From pale 4K to deep 24K gold.
    ITEMS[f"GOLD_{_k}K"] = ("ingot", lerp("#bdb497", "#f0b81c", (_k - 4) / 20), {})


def item_sprite(item_id):
    template, colour, opts = ITEMS[item_id]
    opts = dict(opts)
    extra = opts.pop("extra", None)
    return sprite(template, colour, extra, seed=sum(map(ord, item_id)), **opts)


# Machine faces (the alternative to the Tech Reborn textures): a steel casing with rivets, and on the front a
# 10x10 picture in a recess. Picture letters map to colours per machine; K is the dark recess.
CASING = {"edge": "#3b4048", "light": "#b4bcc6", "shade": "#5d646e", "panel": "#8a929c", "rivet": "#d3d9e0",
          "rivet_shadow": "#4a5058", "slot": "#2a2e34"}

MOTIFS = {
    "compact_enhanced_crafting_table": ([
        "kkkkkkkkkk",
        "kWwkWwkWwk",
        "kwwkwwkwwk",
        "kkkkkkkkkk",
        "kWwkWwkWwk",
        "kwwkwwkwwk",
        "kkkkkkkkkk",
        "kWwkWwkWwk",
        "kwwkwwkwwk",
        "kkkkkkkkkk",
    ], {"k": "#5a3a1e", "w": "#a8743f", "W": "#c8955a"}),
    "compact_magic_workbench": ([
        "KKKppppKKK",
        "KKpKKKKpKK",
        "KpKKqqKKpK",
        "pKKqQQqKKp",
        "pKqQPPQqKp",
        "pKqQPPQqKp",
        "pKKqQQqKKp",
        "KpKKqqKKpK",
        "KKpKKKKpKK",
        "KKKppppKKK",
    ], {"K": "#1b1622", "p": "#9b4dd6", "q": "#6a2ca8", "Q": "#c070ff", "P": "#f3d2ff"}),
    "compact_armor_forge": ([
        "KKKKKKKKKK",
        "KKKKKKKKKK",
        "KKKKKKKKKK",
        "KKKoyyyoKK",
        "aaaaaaaaaK",
        "KAAAAAAAKK",
        "KKKAAAKKKK",
        "KKKAAAKKKK",
        "KKAAAAAKKK",
        "KAAAAAAAKK",
    ], {"K": "#1e2024", "a": "#a3aab3", "A": "#5d636c", "o": "#e86a1c", "y": "#ffd24a"}),
    "compact_smeltery": ([
        "KKKKKKKKKK",
        "KKKKKKKKKK",
        "KKKKrKKKKK",
        "KKKroKKrKK",
        "KKrooKroKK",
        "KroyoroyrK",
        "royyyoyyor",
        "oyyYyyYyyo",
        "gggggggggg",
        "GGGGGGGGGG",
    ], {"K": "#1a1414", "r": "#8a1e10", "o": "#e05a14", "y": "#ffb02a", "Y": "#fff2a0", "g": "#6a7079",
        "G": "#3a3f46"}),
    "compact_ore_grinder": ([
        "KKKssssKKK",
        "KKsaaaasKK",
        "KsaSaaSasK",
        "saaaccaaas",
        "saSacCaSas",
        "saaaccaaas",
        "KsaSaaSasK",
        "KKsaaaasKK",
        "KKKssssKKK",
        "KdKKdKKdKd",
    ], {"K": "#1e2024", "s": "#4f555e", "a": "#9aa1aa", "S": "#767d86", "c": "#3a3f46", "C": "#c0c6cd",
        "d": "#b0a090"}),
    "compact_ore_washer": ([
        "KKKKKKKKKK",
        "KlKKKKKKKK",
        "KKKKKKKKKK",
        "BBBBBBBBBB",
        "bbbobbbbbb",
        "bbbbbbobbb",
        "bobbbbbbbb",
        "bbbbbbbbob",
        "bbbnnnbbbb",
        "bbnNNnnbbb",
    ], {"K": "#1e2024", "l": "#6a7079", "B": "#6fb4ee", "b": "#2f6fc0", "o": "#b8e0ff", "n": "#6e665e",
        "N": "#b0a090"}),
    "compact_panning_machine": ([
        "KKKKKKKKKK",
        "KKKKKKKKKK",
        "aaaaaaaaaa",
        "pgggyggggp",
        "pgyggggygp",
        "KpgggyggpK",
        "KpggggggpK",
        "KKpgyggpKK",
        "KKKppppKKK",
        "KKKKKKKKKK",
    ], {"K": "#1e2024", "a": "#b9c0c8", "p": "#6a717a", "g": "#7d7064", "y": "#f0c030"}),
    "compact_compressor": ([
        "pppppppppp",
        "PPPPPPPPPP",
        "KKKaaaaKKK",
        "KKKKaaKKKK",
        "KKKccccKKK",
        "KKKccccKKK",
        "KKKKaaKKKK",
        "KKKaaaaKKK",
        "PPPPPPPPPP",
        "pppppppppp",
    ], {"K": "#1e2024", "p": "#5d636c", "P": "#a3aab3", "a": "#ffd24a", "c": "#7a818a"}),
    "compact_pressure_chamber": ([
        "KKKrrrrKKK",
        "KKrbbbbrKK",
        "KrbBbbbbrK",
        "rbBbbbbbbr",
        "rbbbbbbbbr",
        "rbbbbbbbbr",
        "rbbbbbbBbr",
        "KrbbbbbbrK",
        "KKrbbbbrKK",
        "KKKrrrrKKK",
    ], {"K": "#1e2024", "r": "#c8a040", "b": "#2a4a7a", "B": "#8ab8e8"}),
    "compact_juicer": ([
        "gggggggggg",
        "gKKKKKKKKg",
        "gKKKlKKKKg",
        "gKKrrrKKKg",
        "gKKrRrKKKg",
        "gJJJJJJJJg",
        "gjjjjjjjjg",
        "gjjjjjjjjg",
        "gjjjjjjjjg",
        "gggggggggg",
    ], {"K": "#1e2024", "g": "#a6cad8", "l": "#3a9a3a", "r": "#c8281c", "R": "#f06050", "J": "#ffb84a",
        "j": "#f08a1c"}),
    "compact_table_saw": ([
        "KKKKKKKKKK",
        "KKKtKKtKKK",
        "KKtsssstKK",
        "KtssSSsstK",
        "tssSccSsst",
        "wwwwwwwwww",
        "WWWWWWWWWW",
        "KKwKKKKwKK",
        "KKwKKKKwKK",
        "KKwKKKKwKK",
    ], {"K": "#1e2024", "t": "#e6eaef", "s": "#c0c6cd", "S": "#8a929c", "c": "#4a5058", "w": "#b07a42",
        "W": "#6e4a26"}),
}


def _rgba(h):
    return hexrgb(h) + (255,)


def _casing(kind, seed):
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    rnd = random.Random(seed)
    base = hexrgb(CASING["panel"])
    for y in range(16):
        for x in range(16):
            d = rnd.choice((-6, -3, 0, 0, 3, 5))  # a little grain so flat steel does not look plastic
            px[x, y] = tuple(min(255, max(0, c + d)) for c in base) + (255,)
    for i in range(16):
        px[i, 0] = px[i, 15] = px[0, i] = px[15, i] = _rgba(CASING["edge"])
    for i in range(1, 15):
        px[i, 1] = px[1, i] = _rgba(CASING["light"])
        px[i, 14] = px[14, i] = _rgba(CASING["shade"])
    if kind in ("side", "top"):
        for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
            px[x, y] = _rgba(CASING["rivet"])
            px[x + 1, y + 1] = _rgba(CASING["rivet_shadow"])
    if kind == "side":  # vent slots
        for y in (6, 8, 10):
            for x in range(5, 11):
                px[x, y] = _rgba(CASING["slot"])
            px[11, y] = _rgba(CASING["light"])
    if kind == "top":  # a hatch
        for i in range(5, 11):
            px[i, 5] = px[5, i] = _rgba(CASING["shade"])
            px[i, 10] = px[10, i] = _rgba(CASING["light"])
    return img, px


def machine_face(model, face):
    """face is front, side or top."""
    img, px = _casing(face, seed=sum(map(ord, model + face)))
    if face == "front":
        for i in range(2, 14):  # the recess bevel: shadow top-left, light bottom-right
            px[i, 2] = px[2, i] = _rgba(CASING["shade"])
            px[i, 13] = px[13, i] = _rgba(CASING["light"])
        rows, legend = MOTIFS[model]
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                px[3 + x, 3 + y] = _rgba(legend[ch])
    return img



# Tools and weapons. A shape is a set of pixels per region letter; the painter adds a dark outline around it and
# lights it from the top-left. Each item then adds its own details (TNT band and fuse, flames, ore specks...).
# Letters in GLOW are drawn flat and bright with no outline (sparks, flames, wisps).
GLOW = set("YOZ")


def _diag(x0, x1, off=0):
    """Pixels of the handle diagonal x + y = 15 + off, for x0..x1."""
    return {(x, 15 + off - x) for x in range(x0, x1 + 1)}


def _mirror(points):
    """Adds the mirror image across the handle diagonal, so a head is symmetric around the handle."""
    return set(points) | {(15 - y, 15 - x) for x, y in points}


def _cells(cond):
    """Pixels where cond(a, c) holds: a runs along the handle (x - y), c across it (x + y - 15; < 0 is top-left)."""
    return {(x, y) for x in range(16) for y in range(16) if cond(x - y, x + y - 15)}


_HANDLE = lambda top: _cells(lambda a, c: c in (0, 1) and -13 <= a <= top)
_PICK_HALF = {(x, 2) for x in range(4, 11)} | {(x, 3) for x in range(3, 13)} | {(3, 4), (10, 4), (11, 4), (10, 5)}

SHAPES = {
    "pickaxe": {"W": _HANDLE(3), "H": _mirror(_PICK_HALF)},
    "shovel": {"W": _HANDLE(3), "H": _cells(lambda a, c: -2 <= c <= 3 and 4 <= a <= 11 and not (abs(c - 0.5) > 1.6 and (a <= 5 or a >= 10)))},
    "axe": {"W": _HANDLE(9),
            "H": {(x, y) for y, xs in {1: range(4, 7), 2: range(4, 9), 3: range(4, 11), 4: range(4, 11),
                                        5: range(4, 10), 6: range(4, 8), 7: range(4, 6)}.items() for x in xs},
            "E": {(4, y) for y in range(1, 8)}},
    "hoe": {"W": _HANDLE(7), "H": _cells(lambda a, c: (-6 <= c <= 1 and 5 <= a <= 7) or (-6 <= c <= -5 and 2 <= a <= 7))},
    "sword": {"H": _cells(lambda a, c: c in (0, 1) and -2 <= a <= 12) | {(14, 1)},
              "A": _cells(lambda a, c: a in (-5, -4) and -4 <= c <= 5),
              "W": _cells(lambda a, c: c in (0, 1) and -10 <= a <= -6),
              "K": {(1, 14), (2, 14), (1, 13)}},
    "cane": {"W": _HANDLE(5) | {(11, 3), (11, 2), (12, 1), (13, 1), (14, 2), (14, 3), (14, 4), (13, 5), (12, 2), (13, 2)},
             "A": {(1, 14), (2, 14)}},
    "trident": {"W": _HANDLE(3), "H": _mirror({(10, 5), (9, 4), (8, 3), (11, 4), (11, 3), (11, 2), (12, 1), (7, 2)}) | {(13, 2)}},
    "pan": {"H": {(x, y) for x in range(3, 15) for y in range(5, 12)
                   if ((x - 8.5) / 6.0) ** 2 + ((y - 8.2) / 3.6) ** 2 <= 1},
            "W": {(0, 8), (1, 8), (2, 8), (0, 9), (1, 9), (2, 9)}},
    "hook": {"H": {(12, 2), (12, 3), (12, 4), (12, 5), (11, 6), (10, 6), (9, 5), (13, 6), (14, 5), (14, 4),
                   (11, 1), (13, 1), (10, 7), (9, 8)},
             "W": {(8, 9), (7, 10), (6, 11), (5, 11), (4, 11), (3, 12), (3, 13), (4, 14), (5, 14), (6, 13), (6, 12),
                   (2, 11), (2, 12), (5, 10)}},
}


def _bow_shape(frame):
    limb = _mirror({(3, 2), (4, 2), (5, 2), (6, 2), (7, 3), (8, 3), (9, 4), (10, 4), (10, 5), (2, 3)})
    pull = [0, 1, 2, 3][frame]
    tip_a, tip_b = (2, 3), (12, 13)
    mid = (7 - pull, 8 + pull)
    string = set()
    for (sx, sy), (ex, ey) in ((tip_a, mid), (mid, tip_b)):
        for i in range(31):
            t = i / 30
            string.add((round(sx + (ex - sx) * t), round(sy + (ey - sy) * t)))
    shape = {"W": limb - {(10, 5), (11, 4)}, "A": {(10, 5), (11, 4), (10, 4), (11, 5)}, "S": string - limb}
    if frame:
        shaft = {(mid[0] + i, mid[1] - i) for i in range(1, 9 + pull)}
        tip = mid[0] + 9 + pull, mid[1] - 9 - pull
        shape["R"] = shaft
        shape["T"] = {tip, (tip[0] - 1, tip[1]), (tip[0], tip[1] + 1)}
        shape["F"] = {(mid[0] + 1, mid[1]), (mid[0], mid[1] - 1)}
    # drawn bulging top-right; vanilla bows bulge top-left with the arrow pointing there, so flip it
    return {k: {(15 - x, y) for x, y in pts} for k, pts in shape.items()}


def _paint(regions, colours):
    """regions: letter -> set of (x, y); colours: letter -> hex."""
    grid = [["."] * 16 for _ in range(16)]
    for letter, pts in regions.items():
        for x, y in pts:
            if 0 <= x < 16 and 0 <= y < 16:
                grid[y][x] = letter
    ramps = {k: ramp(c) for k, c in colours.items()}
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    solid = lambda x, y: 0 <= x < 16 and 0 <= y < 16 and grid[y][x] not in "." and grid[y][x] not in GLOW
    same = lambda x, y, ch: 0 <= x < 16 and 0 <= y < 16 and grid[y][x] == ch
    for y in range(16):
        for x in range(16):
            ch = grid[y][x]
            if ch == ".":
                for nx, ny in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
                    if solid(nx, ny) and grid[ny][nx] != "S":
                        px[x, y] = ramps[grid[ny][nx]]["1"]
                        break
                continue
            if ch in GLOW or ch == "S":
                px[x, y] = ramps[ch]["6" if ch != "S" else "5"]
                continue
            lit = not same(x, y - 1, ch) or not same(x - 1, y, ch)
            dark = not same(x, y + 1, ch) or not same(x + 1, y, ch)
            px[x, y] = ramps[ch]["5" if lit and dark else "6" if lit else "3" if dark else "4"]
    return img


WOOD, DARK_WOOD = "#8a5a2e", "#5a3a22"
_GRIP = lambda a1, a2: _cells(lambda a, c: c in (0, 1) and a1 <= a <= a2)  # a band around the handle
_PICK_BANDS = _mirror({(7, 2), (8, 2), (7, 3), (8, 3)})  # across both arms of a pickaxe head
_PICK_CORE = _mirror({(x, 3) for x in range(5, 10)})  # the inner row of the head
# Slimefun id -> (shape, colours, extra pixels {letter: points}); extra letters without a colour use H's.
TOOLS = {
    # TNT head: red with white bands, a fuse and a spark at the corner
    "EXPLOSIVE_PICKAXE": ("pickaxe", {"H": "#c62f28", "W": WOOD, "B": "#eeeae0", "F": "#4a4038", "Y": "#ffe65a", "O": "#ff8a1c"},
                          {"B": _PICK_BANDS, "F": {(13, 2)}, "Y": {(14, 1)}, "O": {(13, 1), (14, 2), (15, 0)}}),
    "EXPLOSIVE_SHOVEL": ("shovel", {"H": "#c62f28", "W": WOOD, "B": "#eeeae0", "F": "#4a4038", "Y": "#ffe65a", "O": "#ff8a1c"},
                         {"B": _cells(lambda a, c: a in (7, 8) and -2 <= c <= 3), "F": {(14, 2)}, "Y": {(15, 1)},
                          "O": {(14, 1), (15, 2)}}),
    # molten head with flames over it
    "SMELTERS_PICKAXE": ("pickaxe", {"H": "#d8561a", "W": DARK_WOOD, "C": "#ffc23a", "Y": "#ffe65a", "O": "#ff7a1c"},
                         {"C": _PICK_CORE, "O": {(5, 1), (6, 1), (8, 1), (9, 1), (14, 6), (14, 9), (14, 5), (14, 8)},
                          "Y": {(6, 0), (9, 0), (15, 6), (15, 9)}}),
    "LUMBER_AXE": ("axe", {"H": "#b8402c", "E": "#cfd6de", "W": WOOD}, {}),
    # a little spawner cage with a flame inside
    "PICKAXE_OF_CONTAINMENT": ("pickaxe", {"H": "#8a4fc8", "W": "#3b3b44", "C": "#22262e", "Y": "#ff8a3a"},
                               {"C": {(10, 3), (11, 3), (12, 3), (10, 4), (12, 4), (10, 5), (11, 5), (12, 5)},
                                "Y": {(11, 4)}}),
    # an emerald eye that seeks ore
    "PICKAXE_OF_THE_SEEKER": ("pickaxe", {"H": "#d8b23a", "W": WOOD, "G": "#3adf7a", "Y": "#fff6a0"},
                              {"G": {(10, 4), (11, 4), (11, 3), (11, 5), (12, 4)}, "Y": {(14, 2), (13, 0), (15, 4)}}),
    "COBALT_PICKAXE": ("pickaxe", {"H": "#3e5fc0", "W": "#5a4030", "L": "#a8c4ff"},
                       {"L": _mirror({(5, 2), (6, 2), (7, 2), (8, 2)})}),
    # ore veins in the stone head
    "PICKAXE_OF_VEIN_MINING": ("pickaxe", {"H": "#7d838b", "W": WOOD, "D": "#5fe0e0", "R": "#e03a2a", "G": "#ffd24a", "M": "#3adf7a"},
                               {"D": {(5, 2), (12, 9)}, "R": {(8, 3), (13, 6)}, "G": {(10, 2), (12, 11)}, "M": {(6, 3)}}),
    # ice pick with a red grip and snow
    "CLIMBING_PICK": ("pickaxe", {"H": "#b8d8ec", "W": "#4a4f57", "R": "#d84a2a", "Y": "#ffffff"},
                      {"R": _GRIP(-13, -9), "Y": {(6, 0), (15, 8), (2, 1), (14, 13)}}),
    # soulbound: ghostly teal with a purple rune and floating wisps
    "SOULBOUND_PICKAXE": ("pickaxe", {"H": "#4fd2cc", "W": "#4b3c6e", "P": "#c07af0", "Y": "#a8fff8"},
                          {"P": _GRIP(-6, -5), "Y": {(14, 2), (12, 0), (15, 6)}}),
    "SOULBOUND_AXE": ("axe", {"H": "#4fd2cc", "E": "#a8fff8", "W": "#4b3c6e", "P": "#c07af0", "Y": "#a8fff8"},
                      {"P": _GRIP(-6, -5), "Y": {(2, 1), (2, 8), (13, 1)}}),
    "SOULBOUND_SHOVEL": ("shovel", {"H": "#4fd2cc", "W": "#4b3c6e", "P": "#c07af0", "Y": "#a8fff8"},
                         {"P": _GRIP(-6, -5), "Y": {(14, 0), (15, 5), (8, 1)}}),
    "SOULBOUND_HOE": ("hoe", {"H": "#4fd2cc", "W": "#4b3c6e", "P": "#c07af0", "Y": "#a8fff8"},
                      {"P": _GRIP(-6, -5), "Y": {(4, 0), (14, 1), (14, 6)}}),
    "SOULBOUND_SWORD": ("sword", {"H": "#4fd2cc", "A": "#9b6ad8", "W": "#4b3c6e", "K": "#c07af0", "Y": "#a8fff8"},
                        {"Y": {(15, 3), (11, 0), (14, 6)}}),
    # executioner's sword: broad steel, a bloody blade and a skull pommel
    "SWORD_OF_BEHEADING": ("sword", {"H": "#aab2bc", "A": "#3a2a22", "W": "#3a2a22", "K": "#e8e0cc", "B": "#8e1a1a"},
                           {"H": _cells(lambda a, c: c == -1 and -1 <= a <= 10), "B": {(10, 5), (11, 4), (9, 5)}}),
    # crimson blade, bat-wing guard, a blood-red gem
    "BLADE_OF_VAMPIRES": ("sword", {"H": "#b3202a", "A": "#1c1c22", "W": "#2a1a1e", "K": "#ff3a4a", "Y": "#ff6a6a"},
                          {"A": {(2, 7), (1, 6), (9, 13), (10, 14)}, "Y": {(15, 0), (13, 0)}}),
    # stone head cracked with glowing lava
    "SEISMIC_AXE": ("axe", {"H": "#8a7a68", "E": "#a89880", "W": "#4a3a2c", "O": "#ff8a2a"},
                    {"O": {(6, 2), (7, 3), (6, 4), (8, 4), (9, 3), (7, 5)}}),
    "GRANDMAS_WALKING_STICK": ("cane", {"W": "#c08a50", "A": "#3a3a3a", "P": "#d08ae8"}, {"P": _GRIP(1, 2)}),
    "GRANDPAS_WALKING_STICK": ("cane", {"W": "#6e4a26", "A": "#c0c6cd", "E": "#c0c6cd"}, {"E": _GRIP(1, 2)}),
    "SOULBOUND_TRIDENT": ("trident", {"H": "#4fd2cc", "W": "#4b3c6e", "Y": "#a8fff8"},
                          {"Y": {(14, 0), (15, 4), (9, 0)}}),
    "GOLD_PAN": ("pan", {"H": "#8f969e", "W": WOOD, "G": "#ffd24a", "D": "#7a6a58"},
                 {"D": {(6, 7), (9, 7), (10, 9), (11, 8), (8, 9), (6, 9)}, "G": {(8, 7), (10, 8), (7, 9), (12, 9)}}),
    "NETHER_GOLD_PAN": ("pan", {"H": "#4a1e22", "W": "#2a1416", "Q": "#efe6dc", "G": "#ffd24a"},
                        {"Q": {(5, 8), (9, 7), (12, 9)}, "G": {(7, 9), (11, 7)}}),
    "GRAPPLING_HOOK": ("hook", {"H": "#9aa3ad", "W": "#c8a878"}, {}),
}
BOWS = {
    "SOULBOUND_BOW": {"W": "#4b3c6e", "A": "#4fd2cc", "S": "#a8fff8", "R": "#6a5a8e", "T": "#4fd2cc", "F": "#b06ae8"},
    "EXPLOSIVE_BOW": {"W": "#5a2a22", "A": "#2a2a2a", "S": "#d8d8d8", "R": "#8a6a44", "T": "#c62f28", "F": "#eeeae0"},
    "ICY_BOW": {"W": "#7fb8d8", "A": "#e6f6ff", "S": "#e6f6ff", "R": "#8a6a44", "T": "#bfe8ff", "F": "#ffffff"},
}


def tool_sprite(item_id, frame=0):
    if item_id in BOWS:
        return _paint(_bow_shape(frame), BOWS[item_id])
    shape, colours, extra = TOOLS[item_id]
    regions = {k: set(v) for k, v in SHAPES[shape].items()}
    for letter, pts in extra.items():
        for k in regions:
            if k != letter:
                regions[k] -= set(pts)
        regions[letter] = regions.get(letter, set()) | set(pts)
    colours = dict(colours)
    for letter in regions:
        colours.setdefault(letter, colours.get("H", "#888888"))
    return _paint(regions, colours)


HANDHELD_SHAPES = {"pickaxe", "shovel", "axe", "hoe", "sword", "cane"}
ALL = set(ITEMS) | set(TOOLS) | set(BOWS)


def item_kind(item_id):
    """How the pack models it: bow (pulling frames), trident (flat icon, vanilla 3D in hand), handheld or generated."""
    if item_id in BOWS:
        return "bow"
    if item_id in TOOLS:
        shape = TOOLS[item_id][0]
        return "trident" if shape == "trident" else "handheld" if shape in HANDHELD_SHAPES else "generated"
    return "generated"


def sprite_for(item_id, frame=0):
    return tool_sprite(item_id, frame) if item_id in TOOLS or item_id in BOWS else item_sprite(item_id)
