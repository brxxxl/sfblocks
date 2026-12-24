package sfblocks;

import io.github.thebusybiscuit.slimefun4.api.events.PlayerRightClickEvent;
import io.github.thebusybiscuit.slimefun4.api.items.ItemGroup;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import io.github.thebusybiscuit.slimefun4.api.items.groups.FlexItemGroup;
import io.github.thebusybiscuit.slimefun4.api.recipes.RecipeType;
import io.github.thebusybiscuit.slimefun4.core.guide.SlimefunGuide;
import io.github.thebusybiscuit.slimefun4.core.guide.SlimefunGuideMode;
import io.github.thebusybiscuit.slimefun4.implementation.Slimefun;
import io.github.thebusybiscuit.slimefun4.implementation.listeners.SlimefunGuideListener;
import io.github.thebusybiscuit.slimefun4.utils.SlimefunUtils;
import java.io.File;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.text.Normalizer;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.function.Predicate;
import net.kyori.adventure.inventory.Book;
import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.ComponentLike;
import net.kyori.adventure.text.JoinConfiguration;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.event.HoverEvent;
import net.kyori.adventure.text.event.HoverEventSource;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.ShadowColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.ChatColor;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.RegisteredListener;
import org.bukkit.plugin.java.JavaPlugin;

/**
 * The Slimefun guide as a real book: the vanilla book screen, with item icons and recipe grids drawn by glyphs of the
 * resource pack's sfblocks:guide font. Java players with the pack get it from the guide item and /sfguide; Bedrock
 * players and anyone without the pack keep Slimefun's own guide, which shift + right click still opens for everyone.
 *
 * <p>Icons: guide.txt in the plugin folder numbers every icon the book can show (a Slimefun item or a vanilla
 * material); make_packs.py reads it and gives icon k four characters of the guide font: E000+k drawn 16 px high, E400+k
 * 8 px high, and E800+k / EC00+k spaces that pad each one to exactly 18 / 10 px, whatever the texture's width.
 */
final class Guide implements Listener {

    private static final Key FONT = Key.key(SfBlocks.NS, "guide");
    private static final TextColor INK = TextColor.color(0x2A1F14);
    private static final TextColor SOFT = TextColor.color(0x6E5E4E);
    private static final TextColor LINK = TextColor.color(0x1F4F99);
    private static final int LINES = 14;
    private static final int WIDTH = 114;
    private static final int MAX_ICONS = 1024;
    private static final int MAX_PAGES = 100;
    // The recipe grid glyph: three rows of three 18 px slots, an arrow, the output slot at x 78; 96 px wide.
    private static final char GRID = '\uF000';
    private static final int GRID_ADVANCE = 97;
    private static final int SLOT = 18;
    private static final int OUTPUT_X = 78;
    private static final String COMMAND = "/sfguide ";

    private final JavaPlugin plugin;
    private final Lang lang;
    private final Predicate<Player> canDraw;
    private final Map<String, Integer> icons = new HashMap<>();
    private final Map<UUID, Deque<String>> history = new HashMap<>();
    private Map<String, List<SlimefunItem>> usedIn;

    Guide(JavaPlugin plugin, Lang lang, Predicate<Player> canDraw) {
        this.plugin = plugin;
        this.lang = lang;
        this.canDraw = canDraw;
        loadIcons();
    }

    // Slimefun opens its guide from a PlayerRightClickEvent handler that ignores cancellation: take that handler's
    // place, open the book when we can, and hand the event back to it otherwise.
    void takeOverGuideItem() {
        for (RegisteredListener rl : PlayerRightClickEvent.getHandlerList().getRegisteredListeners()) {
            if (rl.getListener() instanceof SlimefunGuideListener original) {
                PlayerRightClickEvent.getHandlerList().unregister(rl);
                Bukkit.getPluginManager().registerEvent(PlayerRightClickEvent.class, this, rl.getPriority(), (l, event) -> {
                    if (event instanceof PlayerRightClickEvent e && !openFromItem(e)) {
                        original.onInteract(e);
                    }
                }, plugin, rl.isIgnoringCancelled());
                return;
            }
        }
        plugin.getLogger().warning("Slimefun's guide listener not found: the guide item keeps opening Slimefun's guide");
    }

    private boolean openFromItem(PlayerRightClickEvent e) {
        Player p = e.getPlayer();
        ItemStack item = e.getItem();
        if (item == null || p.isSneaking() || !canDraw.test(p) || icons.isEmpty()
            || !SlimefunUtils.isItemSimilar(item, SlimefunGuide.getItem(SlimefunGuideMode.SURVIVAL_MODE), true, false)) {
            return false;
        }
        e.cancel();
        Deque<String> h = history.get(p.getUniqueId());
        String last = h == null || h.isEmpty() ? "home" : h.peek();
        show(p, last, false);
        return true;
    }

    @org.bukkit.event.EventHandler
    public void onQuit(PlayerQuitEvent e) {
        history.remove(e.getPlayer().getUniqueId());
    }

    /** /sfguide [group|item|mc|search|back|classic] ... */
    void command(Player p, String[] args) {
        if (!canDraw.test(p) || icons.isEmpty()) {
            SlimefunGuide.openGuide(p, SlimefunGuideMode.SURVIVAL_MODE);
            return;
        }
        String sub = args.length == 0 ? "home" : args[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "back", "voltar" -> {
                Deque<String> h = history.computeIfAbsent(p.getUniqueId(), k -> new ArrayDeque<>());
                h.poll();
                show(p, h.isEmpty() ? "home" : h.peek(), false);
            }
            case "classic", "classico", "clássico" -> SlimefunGuide.openGuide(p, SlimefunGuideMode.SURVIVAL_MODE);
            case "buscar" -> show(p, "search " + String.join(" ", List.of(args).subList(1, args.length)), true);
            default -> show(p, String.join(" ", args), true);
        }
    }

    private void show(Player p, String screen, boolean remember) {
        String[] parts = screen.split(" ", 2);
        String arg = parts.length > 1 ? parts[1].strip() : "";
        List<Component> pages = switch (parts[0]) {
            case "group" -> group(p, arg);
            case "item" -> item(p, arg);
            case "mc" -> vanilla(arg);
            case "search" -> search(arg);
            default -> null;
        };
        if (pages == null) {
            screen = "home";
            pages = home(p);
        }
        if (remember) {
            Deque<String> h = history.computeIfAbsent(p.getUniqueId(), k -> new ArrayDeque<>());
            if (!screen.equals(h.peek())) {
                h.push(screen);
            }
            while (h.size() > 30) {
                h.removeLast();
            }
        }
        p.openBook(Book.book(Component.text(lang.get("guide_title")), Component.text("Slimefun"),
            pages.size() > MAX_PAGES ? pages.subList(0, MAX_PAGES) : pages));
    }

    /** Builds every screen for a player without opening any: the screens that throw, for /sfblocks guidetest. */
    String selfTest(Player p) {
        List<String> screens = new ArrayList<>();
        screens.add("home");
        screens.add("search a");
        for (ItemGroup g : Slimefun.getRegistry().getAllItemGroups()) {
            screens.add("group " + g.getKey());
        }
        for (SlimefunItem item : Slimefun.getRegistry().getEnabledSlimefunItems()) {
            screens.add("item " + item.getId());
        }
        for (String key : icons.keySet()) {
            if (key.startsWith("mc:")) {
                screens.add("mc " + key.substring(3));
            }
        }
        List<String> failed = new ArrayList<>();
        int pages = 0;
        for (String screen : screens) {
            String[] parts = screen.split(" ", 2);
            String arg = parts.length > 1 ? parts[1] : "";
            try {
                List<Component> built = switch (parts[0]) {
                    case "group" -> group(p, arg);
                    case "item" -> item(p, arg);
                    case "mc" -> vanilla(arg);
                    case "search" -> search(arg);
                    default -> home(p);
                };
                pages += built == null ? 0 : built.size();
            } catch (RuntimeException e) {
                failed.add(screen + ": " + e);
            }
        }
        failed.forEach(f -> plugin.getLogger().warning("guidetest " + f));
        return "guidetest: " + screens.size() + " screens, " + pages + " pages, " + failed.size() + " failed"
            + (failed.isEmpty() ? "" : " (first: " + failed.get(0) + ")");
    }

    // ---- screens ----

    private List<Component> home(Player p) {
        List<Component> head = new ArrayList<>();
        head.add(Component.text(lang.get("guide_title"), INK).decorate(TextDecoration.BOLD));
        head.add(new Line()
            .add(Component.text(lang.get("guide_search"), LINK).decorate(TextDecoration.UNDERLINED)
                .clickEvent(ClickEvent.suggestCommand(lang.get("guide_search_command")))
                .hoverEvent(HoverEvent.showText(Component.text(lang.get("guide_search_hint")))), 0)
            .add(Component.text("   ", INK), 0)
            .add(Component.text(lang.get("guide_classic"), LINK).decorate(TextDecoration.UNDERLINED)
                .clickEvent(ClickEvent.runCommand(COMMAND + "classic")), 0).build());
        head.add(Component.empty());
        List<Component> entries = new ArrayList<>();
        for (ItemGroup g : Slimefun.getRegistry().getAllItemGroups()) {
            // A FlexItemGroup draws a menu of its own and has no item list.
            if (g instanceof FlexItemGroup || g.isHidden(p) || visible(g.getItems()).isEmpty()) {
                continue;
            }
            entries.add(entry(g.getItem(p), strip(g.getDisplayName(p)), COMMAND + "group " + g.getKey(), null));
        }
        return paginate(head, entries);
    }

    private List<Component> group(Player p, String key) {
        ItemGroup g = null;
        for (ItemGroup candidate : Slimefun.getRegistry().getAllItemGroups()) {
            if (candidate.getKey().toString().equals(key)) {
                g = candidate;
            }
        }
        if (g == null || g instanceof FlexItemGroup || g.isHidden(p)) {
            return null;
        }
        List<Component> head = new ArrayList<>();
        head.add(new Line().add(smallIcon(g.getItem(p), null), 10)
            .add(Component.text(fit(strip(g.getDisplayName(p)), WIDTH - 10, true), INK).decorate(TextDecoration.BOLD), 0).build());
        head.add(nav());
        head.add(Component.empty());
        List<Component> entries = new ArrayList<>();
        for (SlimefunItem item : visible(g.getItems())) {
            entries.add(itemEntry(item));
        }
        return paginate(head, entries);
    }

    private List<Component> item(Player p, String id) {
        SlimefunItem sf = SlimefunItem.getById(id);
        if (sf == null || sf.isDisabled()) {
            return null;
        }
        ItemStack stack = sf.getItem();
        List<Component> first = new ArrayList<>();
        // Lines 0-1: the big icon, the name beside it, the group under the name.
        first.add(new Line().add(bigIcon(stack), SLOT).move(2)
            .add(Component.text(fit(name(sf), WIDTH - SLOT - 2, true), INK).decorate(TextDecoration.BOLD), 0).build());
        ItemGroup g = sf.getItemGroup();
        first.add(new Line().add(pad(stack, SLOT), SLOT).move(2)
            .add(link(fit(strip(g.getDisplayName(p)), WIDTH - SLOT - 2, false), COMMAND + "group " + g.getKey()), 0).build());
        // Lines 2-3: where it is made, and the compact machine that makes it too.
        RecipeType type = sf.getRecipeType();
        SlimefunItem machine = type == null ? null : type.getMachine();
        if (machine != null) {
            first.add(new Line().add(smallIcon(machine.getItem(), machine), 10)
                .add(link(fit(name(machine), WIDTH - 10, false), COMMAND + "item " + machine.getId()), 0).build());
        } else {
            first.add(Component.text(fit(type == null ? "?" : typeName(type), WIDTH, false), SOFT));
        }
        SlimefunItem compact = compactFor(type, machine);
        if (compact != null) {
            String or = lang.get("guide_or") + " ";
            first.add(new Line().add(Component.text(or, SOFT), width(or, false)).add(smallIcon(compact.getItem(), compact), 10)
                .add(link(fit(name(compact), WIDTH - 10 - width(or, false), false), COMMAND + "item " + compact.getId()), 0).build());
        } else {
            first.add(Component.empty());
        }
        // Lines 4-9: the recipe.
        ItemStack output = sf.getRecipeOutput() == null ? stack : sf.getRecipeOutput();
        first.addAll(grid(sf.getRecipe(), output));
        first.add(Component.empty());
        // Lines 11-12: the start of the description; line 13: back and home.
        List<String> desc = wrap(lore(sf));
        for (int i = 0; i < 2; i++) {
            first.add(i < desc.size() ? Component.text(desc.get(i), SOFT) : Component.empty());
        }
        first.add(nav());
        List<Component> pages = new ArrayList<>();
        pages.add(page(first));
        // Next pages: the rest of the description, then what it is used in.
        List<Component> more = new ArrayList<>();
        if (desc.size() > 2) {
            more.add(Component.text(lang.get("guide_description"), INK).decorate(TextDecoration.BOLD));
            for (String line : desc.subList(2, desc.size())) {
                more.add(Component.text(line, SOFT));
            }
            more.add(Component.empty());
        }
        more.addAll(usedInSection("sf:" + sf.getId()));
        pages.addAll(paginate(List.of(), more));
        return pages;
    }

    private List<Component> vanilla(String material) {
        Material m = Material.matchMaterial(material);
        if (m == null || !m.isItem()) {
            return null;
        }
        ItemStack stack = new ItemStack(m);
        List<Component> head = new ArrayList<>();
        head.add(new Line().add(bigIcon(stack), SLOT).move(2).add(Component.translatable(stack.translationKey(), INK)
            .decorate(TextDecoration.BOLD), 0).build());
        head.add(new Line().add(pad(stack, SLOT), SLOT).build());
        head.add(nav());
        head.add(Component.empty());
        return paginate(head, usedInSection("mc:" + m.getKey().getKey()));
    }

    private List<Component> search(String query) {
        String q = fold(query);
        List<Component> head = new ArrayList<>();
        head.add(Component.text(fit(lang.get("guide_results") + " \"" + query + "\"", WIDTH, true), INK).decorate(TextDecoration.BOLD));
        head.add(nav());
        head.add(Component.empty());
        List<Component> entries = new ArrayList<>();
        if (!q.isEmpty()) {
            for (SlimefunItem item : visible(Slimefun.getRegistry().getEnabledSlimefunItems())) {
                if (fold(name(item)).contains(q) || fold(item.getId()).contains(q)) {
                    entries.add(itemEntry(item));
                }
            }
        }
        if (entries.isEmpty()) {
            entries.add(Component.text(lang.get("guide_no_results"), SOFT));
        }
        return paginate(head, entries);
    }

    private List<Component> usedInSection(String key) {
        List<Component> lines = new ArrayList<>();
        lines.add(Component.text(lang.get("guide_used_in"), INK).decorate(TextDecoration.BOLD));
        List<SlimefunItem> users = usedIn().getOrDefault(key, List.of());
        if (users.isEmpty()) {
            lines.add(Component.text(lang.get("guide_unused"), SOFT));
        }
        for (SlimefunItem item : users) {
            lines.add(itemEntry(item));
        }
        return lines;
    }

    // ---- pieces ----

    /** Six lines: each grid row is an icon line and, under it, a line of blanks carrying the same hover and click. */
    private List<Component> grid(ItemStack[] recipe, ItemStack output) {
        List<Component> rows = new ArrayList<>();
        for (int r = 0; r < 3; r++) {
            Line icons = new Line();
            Line pads = new Line();
            if (r == 0) {
                icons.add(Component.text(String.valueOf(GRID)).font(FONT).color(NamedTextColor.WHITE), GRID_ADVANCE).move(-GRID_ADVANCE);
            }
            for (int c = 0; c < 3; c++) {
                int i = r * 3 + c;
                ItemStack s = recipe != null && i < recipe.length ? recipe[i] : null;
                if (s == null || s.getType().isAir()) {
                    continue;
                }
                icons.to(c * SLOT + 1).add(bigIcon(s), SLOT);
                pads.to(c * SLOT + 1).add(pad(s, SLOT), SLOT);
            }
            if (r == 1 && output != null) {
                icons.to(OUTPUT_X + 1).add(bigIcon(output), SLOT);
                pads.to(OUTPUT_X + 1);
                if (output.getAmount() > 1) {
                    // The count sits on the lower half of the output slot, like an inventory's.
                    String n = String.valueOf(output.getAmount());
                    int w = 6 * n.length();
                    pads.add(pad(output, SLOT - 1 - w), SLOT - 1 - w).add(Component.text(n, NamedTextColor.WHITE)
                        .shadowColor(ShadowColor.shadowColor(0xFF3F3F3F)).hoverEvent(output.asHoverEvent()), w);
                } else {
                    pads.add(pad(output, SLOT), SLOT);
                }
            }
            rows.add(icons.build());
            rows.add(pads.build());
        }
        return rows;
    }

    private Component itemEntry(SlimefunItem item) {
        return entry(item.getItem(), name(item), COMMAND + "item " + item.getId(), item.getItem());
    }

    private Component entry(ItemStack icon, String label, String command, HoverEventSource<?> hover) {
        Component text = Component.text(fit(label, WIDTH - 10, false), INK).clickEvent(ClickEvent.runCommand(command));
        if (hover != null) {
            text = text.hoverEvent(hover);
        }
        Component iconPart = smallIcon(icon, null).clickEvent(ClickEvent.runCommand(command));
        return new Line().add(iconPart, 10).add(text, 0).build();
    }

    private Component nav() {
        return new Line().add(link("\u2039 " + lang.get("guide_back"), COMMAND + "back"), 0)
            .add(Component.text("   ", INK), 0).add(link(lang.get("guide_home"), COMMAND.strip()), 0).build();
    }

    private static Component link(String text, String command) {
        return Component.text(text, LINK).decorate(TextDecoration.UNDERLINED).clickEvent(ClickEvent.runCommand(command));
    }

    private Component bigIcon(ItemStack s) {
        int k = iconOf(s);
        String glyphs = k < 0 ? spaces(SLOT) : "" + (char) (0xE000 + k) + (char) (0xE800 + k);
        return interactive(Component.text(glyphs).font(FONT).color(NamedTextColor.WHITE), s);
    }

    private Component smallIcon(ItemStack s, SlimefunItem target) {
        int k = s == null ? -1 : iconOf(s);
        String glyphs = k < 0 ? spaces(10) : "" + (char) (0xE400 + k) + (char) (0xEC00 + k);
        Component c = Component.text(glyphs).font(FONT).color(NamedTextColor.WHITE);
        if (s != null) {
            c = c.hoverEvent(s.asHoverEvent());
        }
        return target == null ? c : c.clickEvent(ClickEvent.runCommand(COMMAND + "item " + target.getId()));
    }

    private Component pad(ItemStack s, int width) {
        return interactive(Component.text(spaces(width)).font(FONT), s);
    }

    private static Component interactive(Component c, ItemStack s) {
        SlimefunItem sf = SlimefunItem.getByItem(s);
        String command = sf != null ? COMMAND + "item " + sf.getId() : COMMAND + "mc " + s.getType().getKey().getKey();
        return c.hoverEvent(s.asHoverEvent()).clickEvent(ClickEvent.runCommand(command));
    }

    /** Builds one book line: glyphs, text and spaces of the guide font, keeping track of the pen's x. */
    private static final class Line {
        private final List<ComponentLike> parts = new ArrayList<>();
        private int pen;

        Line move(int px) {
            if (px != 0) {
                parts.add(Component.text(spaces(px)).font(FONT));
                pen += px;
            }
            return this;
        }

        Line to(int x) {
            return move(x - pen);
        }

        Line add(Component c, int width) {
            parts.add(c);
            pen += width;
            return this;
        }

        Component build() {
            return parts.isEmpty() ? Component.empty() : Component.textOfChildren(parts.toArray(ComponentLike[]::new));
        }
    }

    // Guide font spaces: F100+i moves the pen 2^i px right, F110+i 2^i px left.
    private static String spaces(int px) {
        StringBuilder sb = new StringBuilder();
        char base = px < 0 ? '\uF110' : '\uF100';
        int n = Math.abs(px);
        for (int i = 0; n > 0; i++, n >>= 1) {
            if ((n & 1) != 0) {
                sb.append((char) (base + i));
            }
        }
        return sb.toString();
    }

    private static Component page(List<Component> lines) {
        return Component.join(JoinConfiguration.newlines(), lines);
    }

    private static List<Component> paginate(List<Component> head, List<Component> entries) {
        List<Component> pages = new ArrayList<>();
        List<Component> current = new ArrayList<>(head);
        for (Component e : entries) {
            if (current.size() == LINES) {
                pages.add(page(current));
                current = new ArrayList<>();
            }
            current.add(e);
        }
        if (!current.isEmpty() || pages.isEmpty()) {
            pages.add(page(current));
        }
        return pages;
    }

    // ---- text ----

    private static String name(SlimefunItem item) {
        return strip(item.getItemName());
    }

    private static String strip(String legacy) {
        String s = ChatColor.stripColor(ChatColor.translateAlternateColorCodes('&', legacy == null ? "" : legacy));
        return s == null ? "" : s.strip();
    }

    private static String typeName(RecipeType type) {
        ItemStack item = type.toItem();
        ItemMeta meta = item == null ? null : item.getItemMeta();
        return meta != null && meta.hasDisplayName() ? strip(meta.getDisplayName()) : type.getKey().getKey();
    }

    private static List<String> lore(SlimefunItem item) {
        ItemMeta meta = item.getItem().getItemMeta();
        List<String> out = new ArrayList<>();
        if (meta != null && meta.getLore() != null) {
            for (String line : meta.getLore()) {
                String s = strip(line);
                if (!s.isEmpty()) {
                    out.add(s);
                }
            }
        }
        return out;
    }

    private static List<String> wrap(List<String> paragraphs) {
        List<String> lines = new ArrayList<>();
        for (String p : paragraphs) {
            StringBuilder line = new StringBuilder();
            for (String word : p.split(" ")) {
                String next = line.isEmpty() ? word : line + " " + word;
                if (width(next, false) > WIDTH && !line.isEmpty()) {
                    lines.add(line.toString());
                    line = new StringBuilder(fit(word, WIDTH, false));
                } else {
                    line = new StringBuilder(fit(next, WIDTH, false));
                }
            }
            if (!line.isEmpty()) {
                lines.add(line.toString());
            }
        }
        return lines;
    }

    private static String fit(String s, int max, boolean bold) {
        if (width(s, bold) <= max) {
            return s;
        }
        String cut = s;
        while (!cut.isEmpty() && width(cut + "\u2026", bold) > max) {
            cut = cut.substring(0, cut.length() - 1);
        }
        return cut.stripTrailing() + "\u2026";
    }

    // The default font's advance per character, near enough to keep book lines from wrapping.
    static int width(String s, boolean bold) {
        int w = 0;
        for (char c : Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toCharArray()) {
            int a;
            if ("i!.,:;|'".indexOf(c) >= 0) {
                a = 2;
            } else if ("l`".indexOf(c) >= 0) {
                a = 3;
            } else if ("It[] ".indexOf(c) >= 0) {
                a = 4;
            } else if ("fk<>\"(){}*".indexOf(c) >= 0) {
                a = 5;
            } else if (c == '\u2026' || c == '@' || c == '~') {
                a = 7;
            } else {
                a = 6;
            }
            w += a + (bold ? 1 : 0);
        }
        return w;
    }

    private static String fold(String s) {
        return Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase(Locale.ROOT).strip();
    }

    // ---- data ----

    private static List<SlimefunItem> visible(List<SlimefunItem> items) {
        List<SlimefunItem> out = new ArrayList<>();
        for (SlimefunItem item : items) {
            if (!item.isHidden() && !item.isDisabled()) {
                out.add(item);
            }
        }
        return out;
    }

    private static SlimefunItem compactFor(RecipeType type, SlimefunItem machine) {
        String multiblock = machine != null ? machine.getId() : null;
        if (type == RecipeType.GRIND_STONE) {
            multiblock = "ORE_CRUSHER";  // the compact grinder does the grind stone's recipes too
        } else if (type == RecipeType.GOLD_PAN) {
            multiblock = "AUTOMATED_PANNING_MACHINE";
        }
        for (SfBlocks.Machine m : SfBlocks.MACHINES) {
            if (m.multiblock().equals(multiblock)) {
                SlimefunItem compact = SlimefunItem.getById(m.id());
                return compact == null || compact.isDisabled() ? null : compact;
            }
        }
        return null;
    }

    private static String keyOf(ItemStack s) {
        SlimefunItem sf = SlimefunItem.getByItem(s);
        return sf != null ? "sf:" + sf.getId() : "mc:" + s.getType().getKey().getKey();
    }

    private int iconOf(ItemStack s) {
        Integer k = icons.get(keyOf(s));
        if (k == null) {
            k = icons.get("mc:" + s.getType().getKey().getKey());
        }
        return k == null ? -1 : k;
    }

    private Map<String, List<SlimefunItem>> usedIn() {
        if (usedIn == null) {
            Map<String, List<SlimefunItem>> index = new HashMap<>();
            for (SlimefunItem item : visible(Slimefun.getRegistry().getEnabledSlimefunItems())) {
                Set<String> keys = new LinkedHashSet<>();
                for (ItemStack s : item.getRecipe() == null ? new ItemStack[0] : item.getRecipe()) {
                    if (s != null && !s.getType().isAir()) {
                        keys.add(keyOf(s));
                    }
                }
                for (String key : keys) {
                    index.computeIfAbsent(key, k -> new ArrayList<>()).add(item);
                }
            }
            usedIn = index;
        }
        return usedIn;
    }

    private File iconFile() {
        return new File(plugin.getDataFolder(), "guide.txt");
    }

    /** Reads guide.txt: "k key material" per line. */
    void loadIcons() {
        icons.clear();
        File f = iconFile();
        if (!f.isFile() && plugin.getResource("guide.txt") != null) {
            plugin.saveResource("guide.txt", false);  // the list the released pack was built from
        }
        if (!f.isFile()) {
            return;
        }
        try {
            for (String line : Files.readAllLines(f.toPath(), StandardCharsets.UTF_8)) {
                String[] p = line.split(" ");
                if (p.length >= 2) {
                    icons.put(p[1], Integer.parseInt(p[0]));
                }
            }
        } catch (IOException | NumberFormatException e) {
            plugin.getLogger().warning("guide.txt: " + e);
        }
    }

    /**
     * Writes guide.txt for make_packs.py: every icon the book can show. Numbers already given keep their icon, so a
     * pack built before still draws the right ones; new icons go after them.
     */
    int writeIcons() throws IOException {
        Map<String, String> wanted = new TreeMap<>();
        for (SlimefunItem item : Slimefun.getRegistry().getAllSlimefunItems()) {
            wanted.put("sf:" + item.getId(), item.getItem().getType().getKey().getKey());
            for (ItemStack s : item.getRecipe() == null ? new ItemStack[0] : item.getRecipe()) {
                addVanilla(wanted, s);
            }
            addVanilla(wanted, item.getRecipeOutput());
            if (item.getRecipeType() != null) {
                addVanilla(wanted, item.getRecipeType().toItem());
            }
        }
        for (ItemGroup g : Slimefun.getRegistry().getAllItemGroups()) {
            addVanilla(wanted, groupIcon(g));
        }
        Map<String, Integer> numbers = new LinkedHashMap<>(icons);
        int next = numbers.values().stream().mapToInt(Integer::intValue).max().orElse(-1) + 1;
        List<String> lines = new ArrayList<>();
        for (Map.Entry<String, String> e : wanted.entrySet()) {
            if (!numbers.containsKey(e.getKey())) {
                if (next >= MAX_ICONS) {
                    plugin.getLogger().warning("guide.txt: more than " + MAX_ICONS + " icons, the rest get none");
                    break;
                }
                numbers.put(e.getKey(), next++);
            }
        }
        for (Map.Entry<String, Integer> e : numbers.entrySet()) {
            String material = wanted.getOrDefault(e.getKey(), e.getKey().substring(3));
            lines.add(e.getValue() + " " + e.getKey() + " " + (e.getKey().startsWith("mc:") ? e.getKey().substring(3) : material));
        }
        plugin.getDataFolder().mkdirs();
        Files.write(iconFile().toPath(), lines, StandardCharsets.UTF_8);
        loadIcons();
        usedIn = null;
        return lines.size();
    }

    private static void addVanilla(Map<String, String> wanted, ItemStack s) {
        if (s != null && !s.getType().isAir() && SlimefunItem.getByItem(s) == null && s.getType().isItem()) {
            String m = s.getType().getKey().getKey();
            wanted.put("mc:" + m, m);
        }
    }

    // The group's icon without a player to localise it for (the console runs /sfblocks items).
    private static ItemStack groupIcon(ItemGroup g) {
        try {
            Field f = ItemGroup.class.getDeclaredField("item");
            f.setAccessible(true);
            return (ItemStack) f.get(g);
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }
}
