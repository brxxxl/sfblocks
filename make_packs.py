"""Builds the SfBlocks resource packs and Geyser mappings from the server's note block states and the Tech Reborn textures.

Inputs (next to this script): states.txt (written by the plugin), textures/ (Tech Reborn PNGs, MIT).
Outputs in dist/: sfblocks-java.zip (server resource pack), sfblocks-bedrock.mcpack (Geyser packs/),
sfblocks_blocks.json and sfblocks_items.json (Geyser custom_mappings/), java.sha1.
"""

import hashlib
import io
import json
import re
import shutil
import uuid
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
TR = HERE / "textures"
DIST = HERE / "dist"

CREDITS = (
    "Machine textures from Tech Reborn (https://github.com/TechReborn/TechReborn), MIT License,\n"
    "Copyright (c) 2020 TechReborn. Texture artists credited by Tech Reborn: Prospector, Yulife.\n"
)

# model id -> (front, top, side, hue shift in degrees for a recoloured front, Portuguese name)
T1_TOP, T1_SIDE = "tier1_machines_machine_top.png", "tier1_machines_machine_side.png"
MACHINES = {
    "compact_enhanced_crafting_table": ("tier1_machines_auto_crafting_table_front.png", "tier1_machines_auto_crafting_table_top.png", T1_SIDE, 0, "Bancada Avançada Compacta"),
    "compact_magic_workbench": ("tier1_machines_chemical_reactor_front_off.png", T1_TOP, T1_SIDE, 0, "Bancada Mágica Compacta"),
    "compact_armor_forge": ("tier1_machines_rolling_machine_front_off.png", T1_TOP, T1_SIDE, 0, "Forja de Armaduras Compacta"),
    "compact_smeltery": ("tier1_machines_alloy_smelter_front_off.png", T1_TOP, T1_SIDE, 0, "Fundição Compacta"),
    "compact_ore_grinder": ("tier1_machines_grinder_front_off.png", "tier1_machines_grinder_top_off.png", T1_SIDE, 0, "Triturador Compacto"),
    "compact_ore_washer": ("tier1_machines_extractor_front_off.png", T1_TOP, T1_SIDE, 0, "Lavador de Minério Compacto"),
    "compact_panning_machine": ("tier0_machines_iron_furnace_front_off.png", "tier0_machines_machine_top.png", "tier0_machines_machine_side.png", 0, "Peneira Automática Compacta"),
    "compact_compressor": ("tier1_machines_compressor_front_off.png", T1_TOP, T1_SIDE, 0, "Compressor Compacto"),
    "compact_pressure_chamber": ("tier1_machines_compressor_front_off.png", T1_TOP, T1_SIDE, 200, "Câmara de Pressão Compacta"),
    "compact_juicer": ("tier1_machines_extractor_front_off.png", T1_TOP, T1_SIDE, 140, "Espremedor Compacto"),
    "compact_table_saw": ("tier2_machines_industrial_sawmill_front_off.png", "tier2_machines_machine_top.png", T1_SIDE, 0, "Serra Compacta"),
}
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


def java_pack(instruments, ours):
    files = {
        "pack.mcmeta": dump({"pack": {
            "description": "SfBlocks: máquinas compactas do Slimefun. Texturas: Tech Reborn (MIT), Prospector e Yulife",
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
    for model, (front, top, side, hue, _) in MACHINES.items():
        files[f"assets/sfblocks/models/block/{model}.json"] = dump({
            "parent": "minecraft:block/orientable",
            "textures": {"front": f"sfblocks:block/{model}_front", "top": f"sfblocks:block/{model}_top",
                         "side": f"sfblocks:block/{model}_side", "particle": f"sfblocks:block/{model}_side"}})
        files[f"assets/sfblocks/items/{model}.json"] = dump({"model": {"type": "minecraft:model", "model": f"sfblocks:block/{model}"}})
        files[f"assets/sfblocks/textures/block/{model}_front.png"] = png(front, hue)
        files[f"assets/sfblocks/textures/block/{model}_top.png"] = png(top)
        files[f"assets/sfblocks/textures/block/{model}_side.png"] = png(side)
    for name, slots, big, arrows in GUIS.values():
        files[f"assets/sfblocks/textures/gui/{name}.png"] = gui_png(slots, big, arrows)
    files["assets/sfblocks/font/gui.json"] = gui_font()
    return zip_bytes(files)


def bedrock_pack(ours):
    ns = uuid.UUID("5f0b1ac0-0000-4000-8000-000000000001")
    files = {
        "manifest.json": dump({
            "format_version": 2,
            "header": {"name": "SfBlocks", "description": "Máquinas compactas do Slimefun. Texturas: Tech Reborn (MIT)",
                       "uuid": str(uuid.uuid5(ns, "header")), "version": [1, 0, 0], "min_engine_version": [1, 21, 0]},
            "modules": [{"type": "resources", "uuid": str(uuid.uuid5(ns, "resources")), "version": [1, 0, 0]}]}),
        "credits.txt": CREDITS.encode(),
    }
    terrain, items = {}, {}
    for model, (front, top, side, hue, _) in MACHINES.items():
        for face, name, h in (("front", front, hue), ("top", top, 0), ("side", side, 0)):
            files[f"textures/blocks/sfblocks/{model}_{face}.png"] = png(name, h)
            terrain[f"sfblocks_{model}_{face}"] = {"textures": f"textures/blocks/sfblocks/{model}_{face}"}
        files[f"textures/items/sfblocks/{model}.png"] = png(front, hue)
        items[f"sfblocks_{model}"] = {"textures": f"textures/items/sfblocks/{model}"}
    files["textures/terrain_texture.json"] = dump({"resource_pack_name": "sfblocks", "texture_name": "atlas.terrain",
                                                   "padding": 8, "num_mip_levels": 4, "texture_data": terrain})
    files["textures/item_texture.json"] = dump({"resource_pack_name": "sfblocks", "texture_name": "atlas.items",
                                                "texture_data": items})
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
        overrides[key] = {"display_name": MACHINES[model][4], "material_instances": faces(model, facing)}
    first_model = next(iter(MACHINES))
    return dump({"format_version": 1, "blocks": {"minecraft:note_block": {
        "name": "sfblocks_machine",
        "display_name": "Máquina compacta",
        "geometry": "minecraft:geometry.full_block",
        "material_instances": faces(first_model, "north"),
        "only_override_states": True,
        "state_overrides": overrides}}})


def geyser_items():
    defs = [{"type": "definition", "model": f"sfblocks:{model}", "bedrock_identifier": f"sfblocks:{model}",
             "display_name": MACHINES[model][4], "bedrock_options": {"icon": f"sfblocks_{model}"}}
            for model in MACHINES]
    return dump({"format_version": 2, "items": {"minecraft:note_block": defs}})


def main():
    instruments, ours = read_states()
    assert len(ours) == 4 * len(MACHINES), len(ours)
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    java = java_pack(instruments, ours)
    (DIST / "sfblocks-java.zip").write_bytes(java)
    (DIST / "java.sha1").write_text(hashlib.sha1(java).hexdigest() + "\n", newline="\n")
    (DIST / "sfblocks-bedrock.mcpack").write_bytes(bedrock_pack(ours))
    (DIST / "sfblocks_blocks.json").write_bytes(geyser_blocks(ours))
    (DIST / "sfblocks_items.json").write_bytes(geyser_items())
    print("instruments", len(instruments), "our states", len(ours), "java sha1", hashlib.sha1(java).hexdigest())


if __name__ == "__main__":
    main()
