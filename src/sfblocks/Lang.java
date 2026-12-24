package sfblocks;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import org.bukkit.plugin.java.JavaPlugin;

/** The in-game text, from lang/<language>.json inside the jar (config.yml picks the language). */
final class Lang {

    private final JsonObject root;

    private Lang(JsonObject root) {
        this.root = root;
    }

    static Lang load(JavaPlugin plugin, String language) {
        InputStream in = plugin.getResource("lang/" + language + ".json");
        if (in == null) {
            throw new IllegalArgumentException("language: " + language + " has no lang/" + language + ".json (en, pt_BR)");
        }
        try (Reader reader = new InputStreamReader(in, StandardCharsets.UTF_8)) {
            return new Lang(JsonParser.parseReader(reader).getAsJsonObject());
        } catch (IOException e) {
            throw new IllegalStateException("lang/" + language + ".json", e);
        }
    }

    String get(String key) {
        return root.get(key).getAsString();
    }

    String name(String machineId) {
        return root.getAsJsonObject("machines").getAsJsonArray(machineId).get(0).getAsString();
    }

    String lore(String machineId) {
        return root.getAsJsonObject("machines").getAsJsonArray(machineId).get(1).getAsString();
    }
}
