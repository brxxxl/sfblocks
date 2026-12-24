package sfblocks;

import com.xzavier0722.mc.plugin.slimefun4.storage.util.StorageCacheUtils;
import io.github.thebusybiscuit.slimefun4.api.items.ItemGroup;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItemStack;
import io.github.thebusybiscuit.slimefun4.api.recipes.RecipeType;
import io.github.thebusybiscuit.slimefun4.core.multiblocks.MultiBlockMachine;
import io.github.thebusybiscuit.slimefun4.core.networks.energy.EnergyNetComponentType;
import io.github.thebusybiscuit.slimefun4.implementation.handlers.SimpleBlockBreakHandler;
import io.github.thebusybiscuit.slimefun4.implementation.items.electric.machines.ElectricDustWasher;
import io.github.thebusybiscuit.slimefun4.implementation.items.electric.machines.ElectricGoldPan;
import io.github.thebusybiscuit.slimefun4.implementation.items.electric.machines.ElectricOreGrinder;
import io.github.thebusybiscuit.slimefun4.implementation.items.electric.machines.ElectricSmeltery;
import io.github.thebusybiscuit.slimefun4.utils.ChestMenuUtils;
import io.github.thebusybiscuit.slimefun4.utils.SlimefunUtils;
import java.util.ArrayList;
import java.util.List;
import me.mrCookieSlime.Slimefun.Objects.SlimefunItem.abstractItems.AContainer;
import me.mrCookieSlime.Slimefun.api.inventory.BlockMenu;
import me.mrCookieSlime.Slimefun.api.inventory.BlockMenuPreset;
import me.mrCookieSlime.Slimefun.api.item_transport.ItemTransportFlow;
import org.bukkit.Location;
import org.bukkit.ChatColor;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Sound;
import org.bukkit.block.Block;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

/** The compact machines. The process ones reuse Slimefun's electric machines with the power need taken out. */
final class Compact {

    private Compact() {}

    /** Fills a decorative slot: invisible and without tooltip, so the menu the pack draws shows through on Java. */
    static final ItemStack FILLER = filler();

    private static ItemStack filler() {
        ItemStack s = new ItemStack(Material.GRAY_STAINED_GLASS_PANE);
        ItemMeta meta = s.getItemMeta();
        meta.setDisplayName(" ");
        meta.setItemModel(NamespacedKey.minecraft("air"));
        meta.setHideTooltip(true);
        s.setItemMeta(meta);
        return s;
    }

    // Everything but the input and output slots; the progress slot too, which only shows an item while working.
    static void hideDecoration(BlockMenuPreset preset, AContainer machine) {
        for (int s = 0; s < 45; s++) {
            if (!Table.contains(machine.getInputSlots(), s) && !Table.contains(machine.getOutputSlots(), s)) {
                preset.addItem(s, FILLER, ChestMenuUtils.getEmptyClickHandler());
            }
        }
    }

    // An idle machine puts a black pane in the progress slot; the drawn arrow is nicer.
    static void hideIdleProgress(Block b) {
        BlockMenu menu = StorageCacheUtils.getMenu(b.getLocation());
        ItemStack progress = menu == null ? null : menu.getItemInSlot(PROGRESS);
        if (progress != null && progress.getType() == Material.BLACK_STAINED_GLASS_PANE) {
            menu.replaceExistingItem(PROGRESS, FILLER);
        }
    }

    static final int PROGRESS = 22;

    // Power-free: the tick asks takeCharge(Location) before each step, and NONE keeps them off the energy network.

    static final class Smeltery extends ElectricSmeltery {
        Smeltery(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r) {
            super(g, i, t, r);
        }

        @Override
        protected boolean takeCharge(Location l) {
            return true;
        }

        @Override
        public EnergyNetComponentType getEnergyComponentType() {
            return EnergyNetComponentType.NONE;
        }

        @Override
        public String getInventoryTitle() {
            return ChatColor.stripColor(getItemName());
        }

        @Override
        protected void constructMenu(BlockMenuPreset preset) {
            super.constructMenu(preset);
            hideDecoration(preset, this);
        }

        @Override
        protected void tick(Block b) {
            super.tick(b);
            hideIdleProgress(b);
        }
    }

    static final class OreGrinder extends ElectricOreGrinder {
        OreGrinder(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r) {
            super(g, i, t, r);
        }

        @Override
        protected boolean takeCharge(Location l) {
            return true;
        }

        @Override
        public EnergyNetComponentType getEnergyComponentType() {
            return EnergyNetComponentType.NONE;
        }

        @Override
        public String getInventoryTitle() {
            return ChatColor.stripColor(getItemName());
        }

        @Override
        protected void constructMenu(BlockMenuPreset preset) {
            super.constructMenu(preset);
            hideDecoration(preset, this);
        }

        @Override
        protected void tick(Block b) {
            super.tick(b);
            hideIdleProgress(b);
        }
    }

    static final class DustWasher extends ElectricDustWasher {
        DustWasher(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r) {
            super(g, i, t, r);
        }

        @Override
        protected boolean takeCharge(Location l) {
            return true;
        }

        @Override
        public EnergyNetComponentType getEnergyComponentType() {
            return EnergyNetComponentType.NONE;
        }

        @Override
        public String getInventoryTitle() {
            return ChatColor.stripColor(getItemName());
        }

        @Override
        protected void constructMenu(BlockMenuPreset preset) {
            super.constructMenu(preset);
            hideDecoration(preset, this);
        }

        @Override
        protected void tick(Block b) {
            super.tick(b);
            hideIdleProgress(b);
        }
    }

    static final class GoldPan extends ElectricGoldPan {
        GoldPan(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r) {
            super(g, i, t, r);
        }

        @Override
        protected boolean takeCharge(Location l) {
            return true;
        }

        @Override
        public EnergyNetComponentType getEnergyComponentType() {
            return EnergyNetComponentType.NONE;
        }

        @Override
        public String getInventoryTitle() {
            return ChatColor.stripColor(getItemName());
        }

        @Override
        protected void constructMenu(BlockMenuPreset preset) {
            super.constructMenu(preset);
            hideDecoration(preset, this);
        }

        @Override
        protected void tick(Block b) {
            super.tick(b);
            hideIdleProgress(b);
        }
    }

    /** Compressor, pressure chamber, juicer and table saw: the multiblock's recipes, in a machine GUI. */
    static final class Processor extends AContainer {
        private final String multiblock;

        Processor(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r, String multiblock) {
            super(g, i, t, r);
            this.multiblock = multiblock;
        }

        // The multiblock's list alternates input and output arrays. The table saw keeps none (it reads the log in
        // hand), only its guide pairs: log, planks.
        void loadRecipes() {
            if (!(SlimefunItem.getById(multiblock) instanceof MultiBlockMachine mb)) {
                return;
            }
            List<ItemStack[]> r = mb.getRecipes();
            for (int i = 0; i + 1 < r.size(); i += 2) {
                ItemStack[] in = nonEmpty(r.get(i));
                ItemStack[] out = nonEmpty(r.get(i + 1));
                if (in.length > 0 && in.length <= getInputSlots().length && out.length > 0) {
                    registerRecipe(3, in, out);
                }
            }
            if (r.isEmpty()) {
                List<ItemStack> d = mb.getDisplayRecipes();
                for (int i = 0; i + 1 < d.size(); i += 2) {
                    if (d.get(i) != null && d.get(i + 1) != null) {
                        registerRecipe(3, d.get(i).clone(), d.get(i + 1).clone());
                    }
                }
            }
        }

        @Override
        public ItemStack getProgressBar() {
            return new ItemStack(Material.PISTON);
        }

        @Override
        public String getMachineIdentifier() {
            return getId();
        }

        @Override
        protected boolean takeCharge(Location l) {
            return true;
        }

        @Override
        public EnergyNetComponentType getEnergyComponentType() {
            return EnergyNetComponentType.NONE;
        }

        @Override
        public String getInventoryTitle() {
            return ChatColor.stripColor(getItemName());
        }

        @Override
        protected void constructMenu(BlockMenuPreset preset) {
            super.constructMenu(preset);
            hideDecoration(preset, this);
        }

        @Override
        protected void tick(Block b) {
            super.tick(b);
            hideIdleProgress(b);
        }
    }

    static ItemStack[] nonEmpty(ItemStack[] items) {
        List<ItemStack> l = new ArrayList<>();
        for (ItemStack s : items) {
            if (s != null && !s.getType().isAir()) {
                l.add(s.clone());
            }
        }
        return l.toArray(new ItemStack[0]);
    }

    /** Enhanced crafting table, magic workbench and armor forge: a 3x3 grid, an arrow that crafts, an output slot. */
    static final class Table extends SlimefunItem {
        static final int[] GRID = {10, 11, 12, 19, 20, 21, 28, 29, 30};
        static final int[] CRAFT = {22, 23};  // under the arrow the pack draws
        static final int OUTPUT = 24;
        private final String multiblock;
        private final Lang lang;

        Table(ItemGroup g, SlimefunItemStack i, RecipeType t, ItemStack[] r, String multiblock, Lang lang) {
            super(g, i, t, r);
            this.multiblock = multiblock;
            this.lang = lang;
            new BlockMenuPreset(getId(), ChatColor.stripColor(getItemName())) {
                @Override
                public void init() {
                    for (int s = 0; s < 45; s++) {
                        if (s != OUTPUT && !Table.contains(GRID, s) && !Table.contains(CRAFT, s)) {
                            addItem(s, FILLER, ChestMenuUtils.getEmptyClickHandler());
                        }
                    }
                    // Invisible on Java, where the arrow is drawn; a crafting table on Bedrock.
                    ItemStack button = new ItemStack(Material.CRAFTING_TABLE);
                    ItemMeta meta = button.getItemMeta();
                    meta.setDisplayName("§a" + lang.get("craft"));
                    meta.setLore(List.of("§7" + lang.get("craft_hint")));
                    meta.setItemModel(NamespacedKey.minecraft("air"));
                    button.setItemMeta(meta);
                    for (int s : CRAFT) {
                        addItem(s, button, ChestMenuUtils.getEmptyClickHandler());
                    }
                }

                @Override
                public void newInstance(BlockMenu menu, Block b) {
                    for (int s : CRAFT) {
                        menu.addMenuClickHandler(s, (p, slot, item, action) -> {
                            craft(menu, p);
                            return false;
                        });
                    }
                }

                @Override
                public boolean canOpen(Block b, Player p) {
                    return p.hasPermission("slimefun.inventory.bypass") || canUse(p, true);
                }

                @Override
                public int[] getSlotsAccessedByItemTransport(ItemTransportFlow flow) {
                    return flow == ItemTransportFlow.INSERT ? GRID : new int[] {OUTPUT};
                }
            };
            addItemHandler(new SimpleBlockBreakHandler() {
                @Override
                public void onBlockBreak(Block b) {
                    BlockMenu menu = StorageCacheUtils.getMenu(b.getLocation());
                    if (menu != null) {
                        menu.dropItems(b.getLocation(), GRID);
                        menu.dropItems(b.getLocation(), OUTPUT);
                    }
                }
            });
        }

        int recipeCount() {
            return SlimefunItem.getById(multiblock) instanceof MultiBlockMachine mb ? mb.getRecipes().size() / 2 : -1;
        }

        private void craft(BlockMenu menu, Player p) {
            String error = craft(menu);
            if (error == null) {
                p.playSound(p.getLocation(), Sound.BLOCK_ANVIL_USE, 0.6f, 1.4f);
            } else {
                p.sendMessage("§c" + error);
            }
        }

        // Same rule as the multiblock: every slot matches the recipe's slot exactly; one of each is used. Null when crafted.
        String craft(BlockMenu menu) {
            if (!(SlimefunItem.getById(multiblock) instanceof MultiBlockMachine mb)) {
                return lang.get("machine_unavailable");
            }
            ItemStack[] grid = new ItemStack[9];
            for (int s = 0; s < 9; s++) {
                grid[s] = menu.getItemInSlot(GRID[s]);
            }
            List<ItemStack[]> r = mb.getRecipes();
            for (int i = 0; i + 1 < r.size(); i += 2) {
                if (!matches(grid, r.get(i))) {
                    continue;
                }
                ItemStack[] outs = nonEmpty(r.get(i + 1));
                if (outs.length == 0) {
                    return lang.get("recipe_without_result");
                }
                ItemStack out = outs[0].clone();
                if (!menu.fits(out, OUTPUT)) {
                    return lang.get("output_full");
                }
                for (int s = 0; s < 9; s++) {
                    if (grid[s] != null && !grid[s].getType().isAir()) {
                        menu.consumeItem(GRID[s]);
                    }
                }
                menu.pushItem(out, OUTPUT);
                return null;
            }
            return lang.get("no_recipe");
        }

        List<ItemStack[]> recipes() {
            return SlimefunItem.getById(multiblock) instanceof MultiBlockMachine mb ? mb.getRecipes() : List.of();
        }

        private static boolean matches(ItemStack[] grid, ItemStack[] recipe) {
            for (int s = 0; s < 9; s++) {
                ItemStack want = s < recipe.length ? recipe[s] : null;
                ItemStack have = grid[s];
                boolean wantEmpty = want == null || want.getType().isAir();
                boolean haveEmpty = have == null || have.getType().isAir();
                if (wantEmpty != haveEmpty) {
                    return false;
                }
                if (!wantEmpty && !SlimefunUtils.isItemSimilar(have, want, true)) {
                    return false;
                }
            }
            return true;
        }

        static boolean contains(int[] a, int v) {
            for (int x : a) {
                if (x == v) {
                    return true;
                }
            }
            return false;
        }
    }
}
