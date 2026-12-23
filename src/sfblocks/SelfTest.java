package sfblocks;

import com.xzavier0722.mc.plugin.slimefun4.storage.controller.BlockDataController;
import com.xzavier0722.mc.plugin.slimefun4.storage.util.StorageCacheUtils;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import io.github.thebusybiscuit.slimefun4.implementation.Slimefun;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import me.mrCookieSlime.Slimefun.Objects.SlimefunItem.abstractItems.AContainer;
import me.mrCookieSlime.Slimefun.Objects.SlimefunItem.abstractItems.MachineRecipe;
import me.mrCookieSlime.Slimefun.api.inventory.BlockMenu;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.command.CommandSender;
import org.bukkit.inventory.ItemStack;

/**
 * Test-server check, op only: puts every compact machine in a row at the given spot, changes its neighbours (mob head
 * on top, another block below, redstone beside, then removes them), feeds one recipe and reads the output, then
 * removes everything. Results go to selftest.txt.
 */
final class SelfTest {

    private SelfTest() {}

    static void run(SfBlocks plugin, CommandSender sender, World w, int x0, int y0, int z0) {
        List<String> log = new ArrayList<>();
        BlockDataController ctl = Slimefun.getDatabaseManager().getBlockDataController();
        List<Location> locs = new ArrayList<>();
        for (int i = 0; i < SfBlocks.MACHINES.size(); i++) {
            Location loc = new Location(w, x0 + 3 * i, y0, z0);
            Block b = loc.getBlock();
            b.getRelative(BlockFace.DOWN).setType(Material.STONE, false);
            b.setType(Material.NOTE_BLOCK, false);
            b.setBlockData(SfBlocks.state(i, i % 4), false);
            ctl.createBlock(loc, SfBlocks.MACHINES.get(i).id());
            locs.add(loc);
        }
        later(plugin, 20, () -> {
            List<String> before = new ArrayList<>();
            for (Location loc : locs) {
                Block b = loc.getBlock();
                before.add(b.getBlockData().getAsString());
                b.getRelative(BlockFace.UP).setType(Material.ZOMBIE_HEAD);
                b.getRelative(BlockFace.DOWN).setType(Material.GOLD_BLOCK);
                b.getRelative(BlockFace.EAST).setType(Material.REDSTONE_BLOCK);
            }
            later(plugin, 10, () -> {
                check(log, "with head, gold below, redstone beside", locs, before);
                for (Location loc : locs) {
                    Block b = loc.getBlock();
                    b.getRelative(BlockFace.UP).setType(Material.AIR);
                    b.getRelative(BlockFace.EAST).setType(Material.AIR);
                    b.getRelative(BlockFace.DOWN).setType(Material.STONE);
                }
                later(plugin, 10, () -> {
                    check(log, "after removing them", locs, before);
                    feed(log, locs);
                    later(plugin, 200, () -> {
                        collect(log, locs);
                        for (Location loc : locs) {
                            BlockMenu menu = StorageCacheUtils.getMenu(loc);
                            if (menu != null) {
                                for (int s = 0; s < menu.toInventory().getSize(); s++) {
                                    if (!menu.getPreset().getPresetSlots().contains(s)) {
                                        menu.replaceExistingItem(s, null);
                                    }
                                }
                            }
                            ctl.removeBlock(loc);
                            loc.getBlock().setType(Material.AIR, false);
                        }
                        try {
                            Files.write(new File(plugin.getDataFolder(), "selftest.txt").toPath(), log, StandardCharsets.UTF_8);
                        } catch (IOException ex) {
                            log.add("write failed " + ex);
                        }
                        sender.sendMessage("SfBlocks selftest done: " + log.stream().filter(l -> l.contains("FAIL")).count() + " FAIL lines");
                    });
                });
            });
        });
    }

    private static void check(List<String> log, String when, List<Location> locs, List<String> before) {
        for (int i = 0; i < locs.size(); i++) {
            String now = locs.get(i).getBlock().getBlockData().getAsString();
            String id = SfBlocks.MACHINES.get(i).model();
            log.add((now.equals(before.get(i)) ? "ok   " : "FAIL ") + "state " + when + " " + id + ": " + now);
        }
    }

    private static void feed(List<String> log, List<Location> locs) {
        for (int i = 0; i < locs.size(); i++) {
            SfBlocks.Machine m = SfBlocks.MACHINES.get(i);
            BlockMenu menu = StorageCacheUtils.getMenu(locs.get(i));
            SlimefunItem item = SlimefunItem.getById(m.id());
            if (menu == null) {
                log.add("FAIL menu missing " + m.model());
                continue;
            }
            if (item instanceof Compact.Table t) {
                List<ItemStack[]> r = t.recipes();
                // The first recipe whose result is a Slimefun item, put in the grid slot by slot.
                for (int k = 0; k + 1 < r.size(); k += 2) {
                    ItemStack[] in = r.get(k);
                    for (int s = 0; s < 9; s++) {
                        menu.replaceExistingItem(Compact.Table.GRID[s], s < in.length && in[s] != null ? in[s].clone() : null);
                    }
                    String err = t.craft(menu);
                    ItemStack out = menu.getItemInSlot(Compact.Table.OUTPUT);
                    log.add((err == null && out != null ? "ok   " : "FAIL ") + "craft " + m.model() + ": recipe " + k / 2
                        + " -> " + describe(out) + (err == null ? "" : " error " + err));
                    break;
                }
            } else if (item instanceof AContainer c) {
                int[] in = c.getInputSlots();
                ItemStack[] inputs;
                if (m.kind() == SfBlocks.Kind.DUST_WASHER) {
                    inputs = new ItemStack[] {SlimefunItem.getById("SIFTED_ORE").getItem().clone()};
                } else if (m.kind() == SfBlocks.Kind.GOLD_PAN) {
                    inputs = new ItemStack[] {new ItemStack(Material.GRAVEL)};
                } else if (c.getMachineRecipes().isEmpty()) {
                    log.add("FAIL no recipes " + m.model());
                    continue;
                } else {
                    MachineRecipe r = c.getMachineRecipes().get(0);
                    inputs = r.getInput();
                    log.add("info " + m.model() + " recipes=" + c.getMachineRecipes().size() + " feeding recipe 0: "
                        + describeAll(r.getInput()) + " expecting " + describeAll(r.getOutput()));
                }
                for (int k = 0; k < inputs.length && k < in.length; k++) {
                    menu.replaceExistingItem(in[k], inputs[k].clone());
                }
            }
        }
    }

    private static void collect(List<String> log, List<Location> locs) {
        for (int i = 0; i < locs.size(); i++) {
            SfBlocks.Machine m = SfBlocks.MACHINES.get(i);
            BlockMenu menu = StorageCacheUtils.getMenu(locs.get(i));
            if (menu == null || !(SlimefunItem.getById(m.id()) instanceof AContainer c)) {
                continue;
            }
            List<String> outs = new ArrayList<>();
            for (int s : c.getOutputSlots()) {
                ItemStack it = menu.getItemInSlot(s);
                if (it != null && !it.getType().isAir()) {
                    outs.add(describe(it));
                }
            }
            log.add((outs.isEmpty() ? "FAIL " : "ok   ") + "process " + m.model() + " after 10 s: " + outs);
        }
    }

    private static String describeAll(ItemStack[] items) {
        List<String> l = new ArrayList<>();
        for (ItemStack s : items) {
            l.add(describe(s));
        }
        return l.toString();
    }

    static String describe(ItemStack s) {
        if (s == null || s.getType().isAir()) {
            return "nothing";
        }
        SlimefunItem sf = SlimefunItem.getByItem(s);
        return (sf != null ? sf.getId() : s.getType().name()) + " x" + s.getAmount();
    }

    private static void later(SfBlocks plugin, long ticks, Runnable r) {
        Bukkit.getScheduler().runTaskLater(plugin, r, ticks);
    }
}
