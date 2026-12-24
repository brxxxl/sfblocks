package sfblocks;

import com.xzavier0722.mc.plugin.slimefun4.storage.util.StorageCacheUtils;
import io.github.thebusybiscuit.slimefun4.api.SlimefunAddon;
import io.github.thebusybiscuit.slimefun4.api.events.SlimefunItemRegistryFinalizedEvent;
import io.github.thebusybiscuit.slimefun4.api.items.ItemGroup;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItemStack;
import io.github.thebusybiscuit.slimefun4.api.recipes.RecipeType;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import me.mrCookieSlime.Slimefun.Objects.SlimefunItem.abstractItems.AContainer;
import me.mrCookieSlime.Slimefun.api.inventory.BlockMenu;
import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import org.bukkit.Bukkit;
import org.bukkit.Instrument;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Note;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.block.data.BlockData;
import org.bukkit.block.data.type.NoteBlock;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockPhysicsEvent;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.block.NotePlayEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.InventoryOpenEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerResourcePackStatusEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.ShapedRecipe;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.java.JavaPlugin;
import org.geysermc.geyser.api.GeyserApi;

/**
 * Single-block, power-free versions of the Slimefun multiblocks. Each one is a note block held in a state of its own
 * (powered, mob-head instrument), which the server resource pack and Geyser's custom blocks draw as the machine.
 */
public final class SfBlocks extends JavaPlugin implements SlimefunAddon, Listener {

    static final String NS = "sfblocks";
    static final BlockFace[] FACINGS = {BlockFace.NORTH, BlockFace.EAST, BlockFace.SOUTH, BlockFace.WEST};
    // Bedrock (through Geyser) wants at most 16 values per block property, so 16 notes per instrument.
    private static final Instrument[] STATE_INSTRUMENTS = {Instrument.ZOMBIE, Instrument.SKELETON, Instrument.CREEPER};
    private static final int NOTES = 16;

    /** One compact machine: its id, the multiblock it stands for, and how it works. Names and lore are in lang/. */
    record Machine(String id, String multiblock, Kind kind) {
        String model() {
            return id.toLowerCase(Locale.ROOT);
        }
    }

    enum Kind { TABLE, SMELTERY, ORE_GRINDER, DUST_WASHER, GOLD_PAN, PROCESSOR }

    // The order fixes each machine's note block states: never reorder, only append.
    static final List<Machine> MACHINES = List.of(
        new Machine("COMPACT_ENHANCED_CRAFTING_TABLE", "ENHANCED_CRAFTING_TABLE", Kind.TABLE),
        new Machine("COMPACT_MAGIC_WORKBENCH", "MAGIC_WORKBENCH", Kind.TABLE),
        new Machine("COMPACT_ARMOR_FORGE", "ARMOR_FORGE", Kind.TABLE),
        new Machine("COMPACT_SMELTERY", "SMELTERY", Kind.SMELTERY),
        new Machine("COMPACT_ORE_GRINDER", "ORE_CRUSHER", Kind.ORE_GRINDER),
        new Machine("COMPACT_ORE_WASHER", "ORE_WASHER", Kind.DUST_WASHER),
        new Machine("COMPACT_PANNING_MACHINE", "AUTOMATED_PANNING_MACHINE", Kind.GOLD_PAN),
        new Machine("COMPACT_COMPRESSOR", "COMPRESSOR", Kind.PROCESSOR),
        new Machine("COMPACT_PRESSURE_CHAMBER", "PRESSURE_CHAMBER", Kind.PROCESSOR),
        new Machine("COMPACT_JUICER", "JUICER", Kind.PROCESSOR),
        new Machine("COMPACT_TABLE_SAW", "TABLE_SAW", Kind.PROCESSOR));

    private final Map<String, Machine> byId = new LinkedHashMap<>();
    private final List<Compact.Processor> processors = new ArrayList<>();
    private final Set<UUID> packLoaded = ConcurrentHashMap.newKeySet();
    private Lang lang;
    private Guide guide;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        lang = Lang.load(this, getConfig().getString("language", "en"));
        ItemStack icon = new ItemStack(Material.NOTE_BLOCK);
        ItemMeta iconMeta = icon.getItemMeta();
        iconMeta.setDisplayName("§b" + lang.get("group"));
        iconMeta.setItemModel(new NamespacedKey(NS, "compact_enhanced_crafting_table"));
        icon.setItemMeta(iconMeta);
        ItemGroup group = new ItemGroup(new NamespacedKey(this, "compact_machines"), icon);
        group.register(this);

        for (Machine m : MACHINES) {
            byId.put(m.id(), m);
            SlimefunItemStack stack = new SlimefunItemStack(m.id(), Material.NOTE_BLOCK, "&b" + lang.name(m.id()), meta -> {
                meta.setLore(List.of("§7" + lang.lore(m.id()), "§7" + lang.get("machine_lore")));
                meta.setItemModel(new NamespacedKey(NS, m.model()));
            });
            ItemStack[] recipe = structure(m.multiblock());
            switch (m.kind()) {
                case TABLE -> new Compact.Table(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe, m.multiblock(), lang).register(this);
                case SMELTERY -> noPower(new Compact.Smeltery(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe), 4);
                case ORE_GRINDER -> noPower(new Compact.OreGrinder(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe), 2);
                case DUST_WASHER -> noPower(new Compact.DustWasher(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe), 2);
                case GOLD_PAN -> noPower(new Compact.GoldPan(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe), 2);
                case PROCESSOR -> {
                    Compact.Processor p = new Compact.Processor(group, stack, RecipeType.ENHANCED_CRAFTING_TABLE, recipe, m.multiblock());
                    processors.add(p);
                    noPower(p, 1);
                }
            }
        }
        // So nobody has to build the multiblock first: a crafting table over a dispenser, in a plain crafting table.
        ShapedRecipe table = new ShapedRecipe(new NamespacedKey(this, "compact_enhanced_crafting_table"),
            SlimefunItem.getById("COMPACT_ENHANCED_CRAFTING_TABLE").getItem().clone());
        table.shape("C", "D");
        table.setIngredient('C', Material.CRAFTING_TABLE);
        table.setIngredient('D', Material.DISPENSER);
        Bukkit.addRecipe(table);

        getServer().getPluginManager().registerEvents(this, this);
        getServer().getPluginManager().registerEvents(new Tweaks(this), this);
        guide = new Guide(this, lang, p -> !isBedrock(p) && packLoaded.contains(p.getUniqueId()));
        getServer().getPluginManager().registerEvents(guide, this);
        guide.takeOverGuideItem();
        writeInstruments();
    }

    private void noPower(AContainer machine, int speed) {
        machine.setCapacity(1).setEnergyConsumption(1).setProcessingSpeed(speed).register(this);
    }

    // The multiblock's own structure, as the compact machine's recipe; fire cannot be held, so it becomes flint and steel.
    private static ItemStack[] structure(String multiblock) {
        ItemStack[] shape = SlimefunItem.getById(multiblock).getRecipe();
        ItemStack[] recipe = new ItemStack[9];
        for (int i = 0; i < 9 && i < shape.length; i++) {
            if (shape[i] == null || shape[i].getType().isAir()) {
                continue;
            }
            Material m = shape[i].getType() == Material.FIRE ? Material.FLINT_AND_STEEL : shape[i].getType();
            recipe[i] = new ItemStack(m);
        }
        return recipe;
    }

    @EventHandler
    public void onRegistryFinalized(SlimefunItemRegistryFinalizedEvent e) {
        for (Compact.Processor p : processors) {
            p.loadRecipes();
        }
        getLogger().info("Compact machines and their recipes:" + recipeCounts());
        // Slimefun hands the smeltery and ore grinder recipes out after this event.
        Bukkit.getScheduler().runTaskLater(this, () -> getLogger().info("Recipes a bit later:" + recipeCounts()), 100);
    }

    private String recipeCounts() {
        StringBuilder sb = new StringBuilder();
        for (Machine m : MACHINES) {
            SlimefunItem item = SlimefunItem.getById(m.id());
            int n = item instanceof AContainer c ? c.getMachineRecipes().size()
                : item instanceof Compact.Table t ? t.recipeCount() : -1;
            sb.append(' ').append(m.model()).append('=').append(item == null || item.isDisabled() ? "DISABLED" : n);
        }
        return sb.toString();
    }

    // Note block state for machine index i facing f: powered, a mob-head instrument, one note per state.
    static NoteBlock state(int machine, int facing) {
        int k = machine * 4 + facing;
        NoteBlock nb = (NoteBlock) Material.NOTE_BLOCK.createBlockData();
        nb.setInstrument(STATE_INSTRUMENTS[k / NOTES]);
        nb.setNote(new Note(k % NOTES));
        nb.setPowered(true);
        return nb;
    }

    // The machine index of a note block state of ours, or -1.
    static int machineOf(BlockData data) {
        if (!(data instanceof NoteBlock nb) || !nb.isPowered()) {
            return -1;
        }
        int base = -1;
        for (int i = 0; i < STATE_INSTRUMENTS.length; i++) {
            if (STATE_INSTRUMENTS[i] == nb.getInstrument()) {
                base = i * NOTES;
            }
        }
        int note = nb.getNote().getId();
        if (base < 0 || note >= NOTES) {
            return -1;
        }
        int k = base + note;
        return k < MACHINES.size() * 4 ? k / 4 : -1;
    }

    private boolean isOurBlock(Block b) {
        if (b.getType() != Material.NOTE_BLOCK) {
            return false;
        }
        SlimefunItem sf = StorageCacheUtils.getSlimefunItem(b.getLocation());
        return sf != null && byId.containsKey(sf.getId());
    }

    private final java.util.Set<Block> pendingRepair = new java.util.HashSet<>();

    // A neighbour's shape update (head on top, block below) rewrites the instrument after the physics event, and
    // Paper reports no event for it: put the state back on the next tick.
    private void repairLater(Block b) {
        BlockData now = b.getBlockData();
        SlimefunItem sf = StorageCacheUtils.getSlimefunItem(b.getLocation());
        if (sf == null || !pendingRepair.add(b)) {
            return;
        }
        BlockData expected = machineOf(now) >= 0 ? now : state(MACHINES.indexOf(byId.get(sf.getId())), 0);
        Bukkit.getScheduler().runTask(this, () -> {
            pendingRepair.remove(b);
            if (isOurBlock(b) && !b.getBlockData().equals(expected)) {
                b.setBlockData(expected, false);
            }
        });
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onPlace(BlockPlaceEvent e) {
        SlimefunItem sf = SlimefunItem.getByItem(e.getItemInHand());
        if (sf == null || !byId.containsKey(sf.getId())) {
            return;
        }
        int machine = MACHINES.indexOf(byId.get(sf.getId()));
        BlockFace front = e.getPlayer().getFacing().getOppositeFace();
        int facing = 0;
        for (int f = 0; f < 4; f++) {
            if (FACINGS[f] == front) {
                facing = f;
            }
        }
        e.getBlockPlaced().setBlockData(state(machine, facing), false);
    }

    // A note block of ours must keep its state: no instrument change from neighbours, no redstone, no notes.
    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onPhysics(BlockPhysicsEvent e) {
        if (isOurBlock(e.getBlock())) {
            e.setCancelled(true);
            repairLater(e.getBlock());
        }
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onInteract(PlayerInteractEvent e) {
        if (e.getClickedBlock() != null && isOurBlock(e.getClickedBlock())) {
            repairLater(e.getClickedBlock());
        }
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onNote(NotePlayEvent e) {
        if (isOurBlock(e.getBlock())) {
            e.setCancelled(true);
        }
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent e) {
        sendPack(e.getPlayer());
    }

    private void sendPack(Player p) {
        String url = getConfig().getString("pack-url", "").strip();
        String sha1 = getConfig().getString("pack-sha1", "").strip();
        if (url.isEmpty() || sha1.length() != 40) {
            return;
        }
        p.addResourcePack(UUID.nameUUIDFromBytes((NS + sha1).getBytes(StandardCharsets.UTF_8)), url,
            HexFormat.of().parseHex(sha1), lang.get("pack_prompt"), false);
    }

    @EventHandler
    public void onPackStatus(PlayerResourcePackStatusEvent e) {
        switch (e.getStatus()) {
            case SUCCESSFULLY_LOADED -> packLoaded.add(e.getPlayer().getUniqueId());
            case DECLINED, FAILED_DOWNLOAD, FAILED_RELOAD, INVALID_URL, DISCARDED -> {
                packLoaded.remove(e.getPlayer().getUniqueId());
                getLogger().info("Resource pack " + e.getStatus() + " for " + e.getPlayer().getName());
            }
            default -> { }
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        packLoaded.remove(e.getPlayer().getUniqueId());
    }

    // A Java player with the pack sees the drawn menu: the title starts with the background, a glyph of the pack's font.
    // A Bedrock player gets a marker at the start of the title instead: the Bedrock pack's chest screen draws the
    // background when it sees one and hides it from the title.
    @EventHandler(ignoreCancelled = true)
    public void onOpen(InventoryOpenEvent e) {
        if (!(e.getInventory().getHolder() instanceof BlockMenu menu) || !(e.getPlayer() instanceof Player p)) {
            return;
        }
        Machine m = byId.get(menu.getPreset().getID());
        if (m == null) {
            return;
        }
        if (isBedrock(p)) {
            String marker = switch (m.kind()) {
                case TABLE -> "sfb_table";
                case SMELTERY -> "sfb_smeltery";
                default -> "sfb_machine";
            };
            e.titleOverride(Component.text(marker + lang.name(m.id())));
            return;
        }
        if (!packLoaded.contains(p.getUniqueId())) {
            return;
        }
        char background = switch (m.kind()) {
            case TABLE -> '\uE000';
            case SMELTERY -> '\uE002';
            default -> '\uE001';
        };
        // F001 steps back to the menu's left edge, F002 back to where the title text starts.
        e.titleOverride(Component.text("\uF001" + background + "\uF002", NamedTextColor.WHITE).font(Key.key(NS, "gui"))
            .append(Component.text(lang.name(m.id()), TextColor.color(0x404040)).font(Key.key("minecraft", "default"))));
    }

    // Geyser answers the Java pack as loaded for Bedrock players, who can't draw it.
    private static boolean isBedrock(Player p) {
        try {
            return GeyserApi.api().isBedrockPlayer(p.getUniqueId());
        } catch (NoClassDefFoundError | IllegalStateException e) {
            return false;
        }
    }

    // Every note block state string the server knows, for the resource pack generator.
    private void writeInstruments() {
        List<String> lines = new ArrayList<>();
        for (Instrument i : Instrument.values()) {
            try {
                NoteBlock nb = (NoteBlock) Material.NOTE_BLOCK.createBlockData();
                nb.setInstrument(i);
                lines.add(nb.getAsString());
            } catch (RuntimeException ignored) {
                // Not a note block instrument in this version.
            }
        }
        for (int m = 0; m < MACHINES.size(); m++) {
            for (int f = 0; f < 4; f++) {
                lines.add("machine " + MACHINES.get(m).model() + " " + FACINGS[f].name().toLowerCase(Locale.ROOT) + " " + state(m, f).getAsString());
            }
        }
        try {
            getDataFolder().mkdirs();
            Files.write(new File(getDataFolder(), "states.txt").toPath(), lines, StandardCharsets.UTF_8);
        } catch (IOException ex) {
            getLogger().warning("states.txt: " + ex);
        }
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (command.getName().equals("sfguide")) {
            if (sender instanceof Player p) {
                guide.command(p, args);
            }
            return true;
        }
        // /sfblocks guidetest <player>: builds every guide screen for that player and reports the ones that throw.
        if (args.length == 2 && args[0].equals("guidetest")) {
            Player p = Bukkit.getPlayerExact(args[1]);
            sender.sendMessage(p == null ? "SfBlocks guidetest: no such player online" : guide.selfTest(p));
            return true;
        }
        // /sfblocks reload: config.yml again (a new pack-url / pack-sha1 goes to everyone online) and guide.txt.
        if (args.length == 1 && args[0].equals("reload")) {
            String before = getConfig().getString("pack-sha1", "");
            reloadConfig();
            guide.loadIcons();
            if (!before.equals(getConfig().getString("pack-sha1", ""))) {
                for (Player p : Bukkit.getOnlinePlayers()) {
                    if (!isBedrock(p)) {
                        p.removeResourcePacks();
                        sendPack(p);
                    }
                }
            }
            sender.sendMessage("SfBlocks reloaded");
            return true;
        }
        // /sfblocks state <x> <y> <z>: the block data there and whether it is one of ours (for tests).
        if (args.length == 4 && args[0].equals("state")) {
            Block b = Bukkit.getWorlds().get(0).getBlockAt(Integer.parseInt(args[1]), Integer.parseInt(args[2]), Integer.parseInt(args[3]));
            SlimefunItem sf = StorageCacheUtils.getSlimefunItem(b.getLocation());
            sender.sendMessage("SfBlocks state: " + b.getBlockData().getAsString() + " sf=" + (sf == null ? "none" : sf.getId())
                + " ours=" + isOurBlock(b));
            return true;
        }
        if (args.length == 4 && args[0].equals("selftest")) {
            SelfTest.run(this, sender, Bukkit.getWorlds().get(0), Integer.parseInt(args[1]), Integer.parseInt(args[2]), Integer.parseInt(args[3]));
            sender.sendMessage("SfBlocks selftest started");
            return true;
        }
        // /sfblocks items: every Slimefun item with its material and the custom_model_data number Slimefun gave it,
        // which the resource pack matches to draw the item (items.txt), and the guide's icons (guide.txt); both are
        // read by make_packs.py.
        if (args.length == 1 && args[0].equals("items")) {
            List<String> lines = new ArrayList<>();
            for (SlimefunItem item : io.github.thebusybiscuit.slimefun4.implementation.Slimefun.getRegistry().getAllSlimefunItems()) {
                ItemStack stack = item.getItem();
                List<Float> floats = stack.hasItemMeta() ? stack.getItemMeta().getCustomModelDataComponent().getFloats() : List.of();
                lines.add(item.getId() + " " + stack.getType().getKey() + " " + (floats.isEmpty() ? "-" : String.valueOf(floats.get(0).intValue())));
            }
            int icons;
            try {
                Files.write(new File(getDataFolder(), "items.txt").toPath(), lines, StandardCharsets.UTF_8);
                icons = guide.writeIcons();
            } catch (IOException ex) {
                sender.sendMessage("items.txt / guide.txt: " + ex);
                return true;
            }
            sender.sendMessage("SfBlocks items: " + lines.size() + ", guide icons: " + icons);
            return true;
        }
        // /sfblocks open <player> <x> <y> <z>: opens the machine menu there for a player (Bedrock tests).
        if (args.length == 5 && args[0].equals("open")) {
            Player p = Bukkit.getPlayerExact(args[1]);
            BlockMenu menu = p == null ? null : StorageCacheUtils.getMenu(p.getWorld().getBlockAt(
                Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4])).getLocation());
            if (menu == null) {
                sender.sendMessage("SfBlocks open: no player or no menu there");
                return true;
            }
            menu.open(p);
            sender.sendMessage("SfBlocks open: ok");
            return true;
        }
        if (args.length == 1 && args[0].equals("recipes")) {
            ItemStack sample = SlimefunItem.getById(MACHINES.get(0).id()).getItem();
            sender.sendMessage("SfBlocks recipes:" + recipeCounts() + " | item_model=" + sample.getItemMeta().getItemModel()
                + " vanilla recipe=" + (Bukkit.getRecipe(new NamespacedKey(this, "compact_enhanced_crafting_table")) != null));
            return true;
        }
        sender.sendMessage("SfBlocks: " + MACHINES.size() + " compact machines");
        return true;
    }

    @Override
    public JavaPlugin getJavaPlugin() {
        return this;
    }

    @Override
    public String getBugTrackerURL() {
        return null;
    }
}
