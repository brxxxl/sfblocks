"""Builds the SfBlocks resource packs and Geyser mappings.

Inputs (next to this script): states.txt, items.txt and guide.txt (written by the plugin: the note block states it
uses, and `/sfblocks items`, every Slimefun item with its custom_model_data number and the guide book's icons),
textures/ (Tech Reborn PNGs, MIT),
art.py (the drawn item sprites and machine faces), vanilla_items.json (the vanilla definitions of the items the
pack extends, so items without a Slimefun number keep their look).
Outputs in dist/: sfblocks-java.zip (server resource pack), sfblocks-bedrock.mcpack (Geyser packs/),
sfblocks_blocks.json and sfblocks_items.json (Geyser custom_mappings/), java.sha1.

Usage: python make_packs.py [--machines techreborn|drawn] [--language en|pt_BR] [--client-jar PATH]
  --machines    machine textures: Tech Reborn's (the default) or art.py's
  --language    the machine names Bedrock shows, from src/lang/<language>.json (the plugin's language)
  --client-jar  the Minecraft client jar of the server's version: the guide book draws vanilla items with the
                player's own textures, and the jar tells where they are and how wide (nothing is copied from it).
                Without it, vanilla items get a question mark in the guide.
"""

import argparse
import hashlib
import io
import json
import re
import shutil
import uuid
import zipfile
from pathlib import Path

from PIL import Image

import art

HERE = Path(__file__).parent
TR = HERE / "textures"
DIST = HERE / "dist"

ARGS = argparse.ArgumentParser(description="Builds the SfBlocks packs and Geyser mappings into dist/.")
ARGS.add_argument("--machines", choices=("techreborn", "drawn"), default="techreborn")
ARGS.add_argument("--language", default="en")
ARGS.add_argument("--client-jar", type=Path)
ARGS = ARGS.parse_args()
MACHINE_ART = ARGS.machines
LANG = json.loads((HERE / "src" / "lang" / f"{ARGS.language}.json").read_text(encoding="utf-8"))

CREDITS = (
    "Machine textures from Tech Reborn (https://github.com/TechReborn/TechReborn), MIT License,\n"
    "Copyright (c) 2020 TechReborn. Texture artists credited by Tech Reborn: Prospector, Yulife.\n"
    "Item textures drawn by SfBlocks (art.py).\n"
    if MACHINE_ART == "techreborn" else "Machine and item textures drawn by SfBlocks (art.py).\n"
)

# model id -> (front, top, side, hue shift in degrees for a recoloured front)
T1_TOP, T1_SIDE = "tier1_machines_machine_top.png", "tier1_machines_machine_side.png"
MACHINES = {
    "compact_enhanced_crafting_table": ("tier1_machines_auto_crafting_table_front.png", "tier1_machines_auto_crafting_table_top.png", T1_SIDE, 0),
    "compact_magic_workbench": ("tier1_machines_chemical_reactor_front_off.png", T1_TOP, T1_SIDE, 0),
    "compact_armor_forge": ("tier1_machines_rolling_machine_front_off.png", T1_TOP, T1_SIDE, 0),
    "compact_smeltery": ("tier1_machines_alloy_smelter_front_off.png", T1_TOP, T1_SIDE, 0),
    "compact_ore_grinder": ("tier1_machines_grinder_front_off.png", "tier1_machines_grinder_top_off.png", T1_SIDE, 0),
    "compact_ore_washer": ("tier1_machines_extractor_front_off.png", T1_TOP, T1_SIDE, 0),
    "compact_panning_machine": ("tier0_machines_iron_furnace_front_off.png", "tier0_machines_machine_top.png", "tier0_machines_machine_side.png", 0),
    "compact_compressor": ("tier1_machines_compressor_front_off.png", T1_TOP, T1_SIDE, 0),
    "compact_pressure_chamber": ("tier1_machines_compressor_front_off.png", T1_TOP, T1_SIDE, 200),
    "compact_juicer": ("tier1_machines_extractor_front_off.png", T1_TOP, T1_SIDE, 140),
    "compact_table_saw": ("tier2_machines_industrial_sawmill_front_off.png", "tier2_machines_machine_top.png", T1_SIDE, 0),
}
def machine_name(model):
    return LANG["machines"][model.upper()][0]


FACING_Y = {"north": 0, "east": 90, "south": 180, "west": 270}


TINTS = {200: (70, 120, 220), 140: (235, 140, 40)}  # pressure chamber blue, juicer orange


def png(name, hue=0):
    img = Image.open(TR / name).convert("RGBA")
    if hue:
        # The Tech Reborn fronts are mostly grey, so a hue shift is invisible: blend the front toward a colour.
        tr, tg, tb = TINTS[hue]
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = px[x, y]
                px[x, y] = (round(r * 0.55 + tr * 0.45), round(g * 0.55 + tg * 0.45), round(b * 0.55 + tb * 0.45), a)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def face_png(model, face):
    """The machine's front, top or side texture."""
    if MACHINE_ART == "drawn":
        return img_bytes(art.machine_face(model, face))
    front, top, side, hue = MACHINES[model]
    return png({"front": front, "top": top, "side": side}[face], hue if face == "front" else 0)


def img_bytes(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def read_items():
    """Slimefun items the pack draws: id -> (vanilla material, custom_model_data number)."""
    found = {}
    for line in (HERE / "items.txt").read_text(encoding="utf-8").splitlines():
        item_id, material, cmd = line.split(" ")
        if item_id in art.ALL and cmd != "-":
            found[item_id] = (material.removeprefix("minecraft:"), int(cmd))
    return found


def item_definitions(items):
    """assets/minecraft/items/<material>.json: Slimefun's numbers pick our sprite, anything else stays vanilla."""
    vanilla = json.loads((HERE / "vanilla_items.json").read_text(encoding="utf-8"))
    by_material = {}
    for item_id, (material, cmd) in items.items():
        by_material.setdefault(material, []).append((cmd, item_id))
    files = {}
    for material, entries in by_material.items():
        fallback = vanilla[material]["model"]
        taken = {cmd for cmd, _ in entries}
        dispatch = []
        for cmd, item_id in sorted(entries):
            name = item_id.lower()
            kind = art.item_kind(item_id)
            if kind in ("bow", "trident"):
                # Keep the vanilla behaviour (pulling frames, the 3D trident in hand), with our textures.
                text = json.dumps(fallback)
                text = text.replace('"minecraft:item/bow"', f'"sfblocks:item/sf/{name}"')
                text = text.replace('"minecraft:item/bow_pulling_', f'"sfblocks:item/sf/{name}_pulling_')
                text = text.replace('"minecraft:item/trident"', f'"sfblocks:item/sf/{name}"')
                model = json.loads(text)
            else:
                model = {"type": "minecraft:model", "model": f"sfblocks:item/sf/{name}"}
            dispatch.append({"threshold": cmd, "model": model})
            if cmd + 1 not in taken:  # range_dispatch keeps the last entry up to the next threshold: close it
                dispatch.append({"threshold": cmd + 1, "model": fallback})
        files[f"assets/minecraft/items/{material}.json"] = dump({"model": {
            "type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data", "index": 0,
            "entries": dispatch, "fallback": fallback}})
    return files


def read_states():
    vanilla, ours = [], {}
    for line in (HERE / "states.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("machine "):
            _, model, facing, state = line.split(" ")
            ours[re.search(r"\[(.*)\]", state).group(1)] = (model, facing)
        else:
            vanilla.append(re.search(r"instrument=([a-z_]+)", line).group(1))
    return vanilla, ours


def zip_bytes(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files):
            info = zipfile.ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))  # fixed time: same content, same sha1
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[path])
    return buf.getvalue()


def dump(obj):
    return (json.dumps(obj, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


# Menu backgrounds, drawn over the top of the vanilla 5-row chest (176 px wide; slot (col, row) frame at
# 7 + 18 col, 17 + 18 row). Transparent where the vanilla look stays: the edges and the slots players use.
PANEL, DARK, LIGHT, SLOT = (198, 198, 198, 255), (55, 55, 55, 255), (255, 255, 255, 255), (139, 139, 139, 255)
GUI_W, GUI_H = 176, 108
GUIS = {  # glyph -> (file, slots kept as slots, the slot with a big result frame, arrows as (x from, x to))
    "\ue000": ("table", {10, 11, 12, 19, 20, 21, 28, 29, 30}, 24, [(84, 106)]),
    "\ue001": ("machine", {19, 20, 24, 25}, None, [(62, 114)]),
    "\ue002": ("smeltery", {10, 11, 19, 20, 28, 29, 24, 25}, None, [(62, 114)]),
}


def gui_png(slots, big, arrows):
    img = Image.new("RGBA", (GUI_W, GUI_H), (0, 0, 0, 0))
    px = img.load()

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[x, y] = c

    def frame(x, y, size):  # the vanilla slot look: dark top-left, white bottom-right
        rect(x, y, x + size - 1, y + size - 1, SLOT)
        rect(x, y, x + size - 2, y, DARK)
        rect(x, y, x, y + size - 2, DARK)
        rect(x + 1, y + size - 1, x + size - 1, y + size - 1, LIGHT)
        rect(x + size - 1, y + 1, x + size - 1, y + size - 1, LIGHT)

    for s in range(45):
        col, row = s % 9, s // 9
        if s not in slots:
            rect(7 + 18 * col, 17 + 18 * row, 7 + 18 * col + 17, 17 + 18 * row + 17, PANEL)
    if big is not None:
        frame(7 + 18 * (big % 9) - 4, 17 + 18 * (big // 9) - 4, 26)
    mid = 17 + 18 * 2 + 9  # the middle row
    for x0, x1 in arrows:
        head = min(8, (x1 - x0) // 2)
        rect(x0, mid - 2, x1 - head, mid + 2, SLOT)
        for i in range(head + 1):  # the head narrows toward x1
            rect(x1 - head + i, mid - 7 + i, x1 - head + i, mid + 7 - i, SLOT)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def gui_font():
    providers = [{"type": "bitmap", "file": f"sfblocks:gui/{name}.png", "height": GUI_H, "ascent": 13, "chars": [glyph]}
                 for glyph, (name, _, _, _) in GUIS.items()]
    # A glyph advances one past its last visible column, so every background ends on the same one.
    widths = {Image.open(io.BytesIO(gui_png(*g[1:]))).getbbox()[2] for g in GUIS.values()}
    assert len(widths) == 1, widths
    # The title starts 8 px in: step back to the edge, draw the background, step back to the title.
    providers.append({"type": "space", "advances": {"\uf001": -8, "\uf002": -(widths.pop() + 1 - 8)}})
    return dump({"providers": providers})


def java_pack(instruments, ours, items):
    files = {
        "pack.mcmeta": dump({"pack": {
            "description": "SfBlocks: compact Slimefun machines and items",
            "min_format": [97, 0], "max_format": [97, 1]}}),
        "credits.txt": CREDITS.encode(),
    }
    variants = {}
    for inst in instruments:
        for note in range(25):
            for powered in ("false", "true"):
                key = f"instrument={inst},note={note},powered={powered}"
                if key in ours:
                    model, facing = ours[key]
                    v = {"model": f"sfblocks:block/{model}"}
                    if FACING_Y[facing]:
                        v["y"] = FACING_Y[facing]
                    variants[key] = v
                else:
                    variants[key] = {"model": "minecraft:block/note_block"}
    missing = set(ours) - set(variants)
    assert not missing, missing
    files["assets/minecraft/blockstates/note_block.json"] = dump({"variants": variants})
    for model, (front, top, side, hue) in MACHINES.items():
        files[f"assets/sfblocks/models/block/{model}.json"] = dump({
            "parent": "minecraft:block/orientable",
            "textures": {"front": f"sfblocks:block/{model}_front", "top": f"sfblocks:block/{model}_top",
                         "side": f"sfblocks:block/{model}_side", "particle": f"sfblocks:block/{model}_side"}})
        files[f"assets/sfblocks/items/{model}.json"] = dump({"model": {"type": "minecraft:model", "model": f"sfblocks:block/{model}"}})
        for face in ("front", "top", "side"):
            files[f"assets/sfblocks/textures/block/{model}_{face}.png"] = face_png(model, face)
    for item_id in items:
        name = item_id.lower()
        kind = art.item_kind(item_id)
        parent = {"bow": "minecraft:item/bow", "handheld": "minecraft:item/handheld"}.get(kind, "minecraft:item/generated")
        frames = {"": 0} if kind != "bow" else {"": 0, "_pulling_0": 1, "_pulling_1": 2, "_pulling_2": 3}
        for suffix, frame in frames.items():
            files[f"assets/sfblocks/textures/item/sf/{name}{suffix}.png"] = img_bytes(art.sprite_for(item_id, frame))
            files[f"assets/sfblocks/models/item/sf/{name}{suffix}.json"] = dump({
                "parent": parent, "textures": {"layer0": f"sfblocks:item/sf/{name}{suffix}"}})
    files.update(item_definitions(items))
    for name, slots, big, arrows in GUIS.values():
        files[f"assets/sfblocks/textures/gui/{name}.png"] = gui_png(slots, big, arrows)
    files["assets/sfblocks/font/gui.json"] = gui_font()
    for path, data in guide_files(items).items():
        files.setdefault(path, data)
    return zip_bytes(files)


# ---- the guide book's font (sfblocks:guide); the plugin's Guide.java writes text in it ----
# Icon k of guide.txt: E000+k drawn 16 px high, E400+k 8 px high; E800+k and EC00+k are spaces that pad them to
# exactly 18 and 10 px, since a bitmap glyph advances by its texture's visible width. F000 is the recipe grid;
# F100+i moves the pen 2^i px right, F110+i 2^i px left.
BOOK_SLOT, GRID_W, GRID_H, OUTPUT_X = 18, 96, 54, 78
BLOCK_TEXTURE_KEYS = ("layer0", "all", "front", "side", "texture", "end", "top", "cross", "plant", "particle")


def guide_grid_png():
    img = Image.new("RGBA", (GRID_W, GRID_H), (0, 0, 0, 0))
    px = img.load()

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[x, y] = c

    def slot(x, y):  # the vanilla slot look: dark top-left, white bottom-right
        rect(x, y, x + 17, y + 17, SLOT)
        rect(x, y, x + 16, y, DARK)
        rect(x, y, x, y + 16, DARK)
        rect(x + 1, y + 17, x + 17, y + 17, LIGHT)
        rect(x + 17, y + 1, x + 17, y + 17, LIGHT)

    for r in range(3):
        for c in range(3):
            slot(c * BOOK_SLOT, r * BOOK_SLOT)
    slot(OUTPUT_X, BOOK_SLOT)
    mid = BOOK_SLOT + 9
    x0, x1, head = 58, 74, 6
    rect(x0, mid - 2, x1 - head, mid + 1, DARK)
    for i in range(head + 1):
        rect(x1 - head + i, mid - 6 + i, x1 - head + i, mid + 5 - i, DARK)
    return img_bytes(img)


def guide_fallback_png(kind):
    """Our own icons for what has no texture to point at: a player head, or anything unknown."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    if kind == "head":
        for y in range(2, 14):
            for x in range(2, 14):
                px[x, y] = (88, 58, 38, 255) if y < 5 else (196, 150, 112, 255)
        for x, y in ((5, 8), (10, 8)):
            px[x, y] = (60, 60, 160, 255)
            px[x + 1, y] = (255, 255, 255, 255)
        for x in range(6, 10):
            px[x, 11] = (120, 70, 50, 255)
    else:
        for y in range(1, 15):
            for x in range(1, 15):
                edge = x in (1, 14) or y in (1, 14)
                px[x, y] = (60, 60, 60, 255) if edge else (150, 150, 150, 255)
        for x, y in ((6, 4), (7, 3), (8, 3), (9, 4), (10, 5), (9, 6), (8, 7), (8, 8), (8, 11)):
            px[x, y] = (40, 40, 40, 255)
    return img


class ClientJar:
    """Finds where the client draws a vanilla item from, without copying anything out of the jar."""

    def __init__(self, path):
        self.zip = zipfile.ZipFile(path) if path else None

    def _json(self, name):
        try:
            return json.loads(self.zip.read(name))
        except KeyError:
            return None

    def _model_name(self, node):
        if isinstance(node, dict):
            for key in ("model", "base", "fallback"):
                v = node.get(key)
                if isinstance(v, str):
                    return v
            for v in node.values():
                found = self._model_name(v)
                if found:
                    return found
        elif isinstance(node, list):
            for v in node:
                found = self._model_name(v)
                if found:
                    return found
        return None

    def texture(self, material):
        """(texture path for the font, first frame as an image) or None."""
        if not self.zip or material.endswith(("_head", "_skull")):
            return None  # heads come from a skin: the caller draws its own head
        definition = self._json(f"assets/minecraft/items/{material}.json")
        model = self._model_name(definition) if definition else None
        textures = {}
        while model:
            model = model.removeprefix("minecraft:")
            data = self._json(f"assets/minecraft/models/{model}.json")
            if data is None:
                break
            for k, v in data.get("textures", {}).items():
                textures.setdefault(k, v.get("sprite") if isinstance(v, dict) else v)
            model = data.get("parent")
        if str(textures.get("layer0", "")).endswith("_overlay") and "layer1" in textures:
            textures["layer0"] = textures["layer1"]  # a potion's tinted liquid alone draws grey: take the bottle
        for key in BLOCK_TEXTURE_KEYS:
            ref, seen = textures.get(key), set()
            while isinstance(ref, str) and ref.startswith("#") and ref not in seen:
                seen.add(ref)
                ref = textures.get(ref[1:])
            if not isinstance(ref, str) or ref.startswith("#"):
                continue
            path = ref.removeprefix("minecraft:")
            try:
                img = Image.open(io.BytesIO(self.zip.read(f"assets/minecraft/textures/{path}.png"))).convert("RGBA")
            except KeyError:
                continue
            return f"minecraft:{path}.png", img
        return None


def read_guide():
    """guide.txt: k, key (sf:<ID> or mc:<material>), the item's material."""
    path = HERE / "guide.txt"
    if not path.exists():
        return []
    return [tuple(line.split(" ")) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def glyph_advance(img, frames, height):
    """What the client advances a bitmap glyph by: its visible width, scaled, plus one."""
    cell_h = img.height // frames
    alpha = img.crop((0, 0, img.width, cell_h)).getchannel("A")
    bbox = alpha.getbbox()
    width = bbox[2] if bbox else 0
    return int(0.5 + width * height / cell_h) + 1


def guide_files(drawn_items):
    """The guide font, its grid and fallback icons, and the item textures it needs that the pack lacks."""
    jar = ClientJar(ARGS.client_jar)
    files = {"assets/sfblocks/textures/guide/grid.png": guide_grid_png()}
    fallback = {kind: guide_fallback_png(kind) for kind in ("head", "unknown")}
    for kind, img in fallback.items():
        files[f"assets/sfblocks/textures/guide/{kind}.png"] = img_bytes(img)
    providers = [{"type": "bitmap", "file": "sfblocks:guide/grid.png", "height": GRID_H, "ascent": 7, "chars": ["\uf000"]}]
    spaces = {chr(0xF100 + i): 2 ** i for i in range(8)}
    spaces.update({chr(0xF110 + i): -(2 ** i) for i in range(8)})
    missing = 0
    for k, key, material in read_guide():
        k = int(k)
        kind, ident = key.split(":", 1)
        source = None
        if kind == "sf" and ident in art.ALL:
            img = art.sprite_for(ident)
            name = ident.lower()
            files.setdefault(f"assets/sfblocks/textures/item/sf/{name}.png", img_bytes(img))
            source = (f"sfblocks:item/sf/{name}.png", img)
        elif kind == "sf" and ident.lower() in MACHINES:
            source = (f"sfblocks:block/{ident.lower()}_front.png", Image.open(io.BytesIO(face_png(ident.lower(), "front"))))
        elif material.endswith(("_head", "_skull")):
            source = ("sfblocks:guide/head.png", fallback["head"])
        else:
            source = jar.texture(material)
        if source is None:
            missing += 1
            source = ("sfblocks:guide/unknown.png", fallback["unknown"])
        file, img = source
        frames = max(1, img.height // img.width)
        for base, height, ascent, pad_base, target in ((0xE000, 16, 6, 0xE800, BOOK_SLOT), (0xE400, 8, 7, 0xEC00, 10)):
            providers.append({"type": "bitmap", "file": file, "height": height, "ascent": ascent,
                              "chars": [chr(base + k)] + ["\u0000"] * (frames - 1)})
            spaces[chr(pad_base + k)] = target - glyph_advance(img, frames, height)
    providers.append({"type": "space", "advances": spaces})
    files["assets/sfblocks/font/guide.json"] = dump({"providers": providers})
    print("guide icons", len(read_guide()), "without a texture", missing)
    return files


BEDROCK_GUI_H = 202  # the 5-row chest panel once Geyser's integrated pack trims the 6th row


def bedrock_gui_png(slots, big, arrows):
    """The Java background moved to the Bedrock panel: slot rows start 4 px lower there (21 instead of 17)."""
    img = Image.new("RGBA", (GUI_W, BEDROCK_GUI_H), (0, 0, 0, 0))
    img.alpha_composite(Image.open(io.BytesIO(gui_png(slots, big, arrows))), (0, 4))
    return img_bytes(img)


def bedrock_chest_screen():
    """ui/chest_screen.json: draws a machine's background over the chest when the title carries its marker
    (sfb_table, sfb_machine, sfb_smeltery: the plugin puts it there for Bedrock players) and hides the marker.
    Touch screens get the classic chest for these menus, since the background fits only that one."""
    markers = {"sfb_" + name: name for name, _, _, _ in GUIS.values()}
    screen = {"namespace": "chest"}
    overlays = []
    for marker, name in markers.items():
        screen[f"sfblocks_{name}"] = {
            "type": "image", "texture": f"textures/ui/sfblocks/{name}", "size": [GUI_W, BEDROCK_GUI_H], "layer": 10,
            "$sfb_t": "$container_title", "visible": f"(not (($sfb_t - '{marker}') = $sfb_t))"}
        overlays.append({f"sfblocks_{name}@chest.sfblocks_{name}": {}})
    screen["sfblocks_backgrounds"] = {"type": "panel", "controls": overlays}
    screen["large_chest_panel"] = {"modifications": [{
        "array_name": "controls", "operation": "insert_back",
        "value": {"sfblocks_backgrounds@chest.sfblocks_backgrounds": {}}}]}
    stripped = "$sfb_t"
    for marker in markers:
        stripped = f"({stripped} - '{marker}')"
    screen["chest_label"] = {"$sfb_t": "$container_title", "text": stripped}
    screen["large_chest_screen"] = {
        "$sfb_t": "$container_title",
        "$sfb_menu": "(not (($sfb_t - 'sfb_') = $sfb_t))",
        "variables": [
            {"requires": "($desktop_screen or $sfb_menu)", "$screen_content": "chest.large_chest_panel",
             "$screen_bg_content": "common.screen_background", "$screen_background_alpha": 0.4},
            {"requires": "($pocket_screen and (not $sfb_menu))", "$use_custom_pocket_toast": True,
             "$screen_content": "pocket_containers.large_chest_panel"}]}
    return dump(screen)


def bedrock_pack(ours, items):
    files = {"credits.txt": CREDITS.encode()}
    terrain, icons = {}, {}
    for model in MACHINES:
        for face in ("front", "top", "side"):
            files[f"textures/blocks/sfblocks/{model}_{face}.png"] = face_png(model, face)
            terrain[f"sfblocks_{model}_{face}"] = {"textures": f"textures/blocks/sfblocks/{model}_{face}"}
        files[f"textures/items/sfblocks/{model}.png"] = face_png(model, "front")
        icons[f"sfblocks_{model}"] = {"textures": f"textures/items/sfblocks/{model}"}
    # Menu fillers and the craft button are drawn by the background, so their items show nothing.
    files["textures/items/sfblocks/blank.png"] = img_bytes(Image.new("RGBA", (16, 16), (0, 0, 0, 0)))
    icons["sfblocks_blank"] = {"textures": "textures/items/sfblocks/blank"}
    for item_id in items:
        name = item_id.lower()
        files[f"textures/items/sfblocks/sf/{name}.png"] = img_bytes(art.sprite_for(item_id))
        icons[f"sfblocks_sf_{name}"] = {"textures": f"textures/items/sfblocks/sf/{name}"}
    for name, slots, big, arrows in GUIS.values():
        files[f"textures/ui/sfblocks/{name}.png"] = bedrock_gui_png(slots, big, arrows)
    files["ui/chest_screen.json"] = bedrock_chest_screen()
    files["textures/terrain_texture.json"] = dump({"resource_pack_name": "sfblocks", "texture_name": "atlas.terrain",
                                                   "padding": 8, "num_mip_levels": 4, "texture_data": terrain})
    files["textures/item_texture.json"] = dump({"resource_pack_name": "sfblocks", "texture_name": "atlas.items",
                                                "texture_data": icons})
    # Bedrock keeps a pack it already has for the same uuid and version, so the version follows the content.
    digest = hashlib.sha1(zip_bytes(files)).hexdigest()
    version = [1, 1, int(digest[:5], 16)]
    ns = uuid.UUID("5f0b1ac0-0000-4000-8000-000000000001")
    files["manifest.json"] = dump({
        "format_version": 2,
        "header": {"name": "SfBlocks", "description": "Compact Slimefun machines and items",
                   "uuid": str(uuid.uuid5(ns, "header")), "version": version, "min_engine_version": [1, 21, 0]},
        "modules": [{"type": "resources", "uuid": str(uuid.uuid5(ns, "resources")), "version": version}]})
    return zip_bytes(files)


def geyser_blocks(ours):
    def faces(model, facing):
        tex = lambda face: {"texture": f"sfblocks_{model}_{face}", "render_method": "opaque"}
        mi = {"*": tex("side"), "up": tex("top"), "down": tex("top")}
        mi[facing] = tex("front")
        return mi

    overrides = {}
    for key, (model, facing) in sorted(ours.items()):
        # Geyser wants the properties in alphabetical order: instrument, note, powered (already so).
        overrides[key] = {"display_name": machine_name(model), "material_instances": faces(model, facing)}
    first_model = next(iter(MACHINES))
    return dump({"format_version": 1, "blocks": {"minecraft:note_block": {
        "name": "sfblocks_machine",
        "display_name": LANG["compact_machine"],
        "geometry": "minecraft:geometry.full_block",
        "material_instances": faces(first_model, "north"),
        "only_override_states": True,
        "state_overrides": overrides}}})


def geyser_items(items):
    defs = {"minecraft:note_block": [
        {"type": "definition", "model": f"sfblocks:{model}", "bedrock_identifier": f"sfblocks:{model}",
         "display_name": machine_name(model), "bedrock_options": {"icon": f"sfblocks_{model}"}}
        for model in MACHINES]}
    # The menu's filler panes and craft button carry item_model minecraft:air (invisible on Java).
    has_model = {"type": "condition", "property": "has_component", "component": "minecraft:item_model"}
    for java, name in (("minecraft:gray_stained_glass_pane", "gui_filler"), ("minecraft:crafting_table", "gui_button")):
        defs[java] = [{"type": "definition", "model": "minecraft:air", "bedrock_identifier": f"sfblocks:{name}",
                       "bedrock_options": {"icon": "sfblocks_blank"}, "predicate": has_model}]
    # Slimefun items: exactly their custom_model_data number (at least it, and not at least the next one).
    # Bows and the trident stay vanilla on Bedrock: a custom item there loses the charge and throw.
    for item_id, (material, cmd) in sorted(items.items()):
        kind = art.item_kind(item_id)
        if kind in ("bow", "trident"):
            continue
        options = {"icon": f"sfblocks_sf_{item_id.lower()}"}
        if kind == "handheld":
            options["display_handheld"] = True
        defs.setdefault(f"minecraft:{material}", []).append({
            "type": "definition", "model": f"minecraft:{material}", "bedrock_identifier": f"sfblocks:sf_{item_id.lower()}",
            "bedrock_options": options,
            "predicate": [
                {"type": "range_dispatch", "property": "custom_model_data", "threshold": cmd, "index": 0},
                {"type": "range_dispatch", "property": "custom_model_data", "threshold": cmd + 1, "index": 0, "expected": False}]})
    return dump({"format_version": 2, "items": defs})


def main():
    instruments, ours = read_states()
    assert len(ours) == 4 * len(MACHINES), len(ours)
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    items = read_items()
    java = java_pack(instruments, ours, items)
    (DIST / "sfblocks-java.zip").write_bytes(java)
    (DIST / "java.sha1").write_text(hashlib.sha1(java).hexdigest() + "\n", newline="\n")
    (DIST / "sfblocks-bedrock.mcpack").write_bytes(bedrock_pack(ours, items))
    (DIST / "sfblocks_blocks.json").write_bytes(geyser_blocks(ours))
    (DIST / "sfblocks_items.json").write_bytes(geyser_items(items))
    print("machines", MACHINE_ART, "instruments", len(instruments), "our states", len(ours), "items", len(items),
          "java sha1", hashlib.sha1(java).hexdigest())


if __name__ == "__main__":
    main()
