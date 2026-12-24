package sfblocks;

import io.github.thebusybiscuit.slimefun4.api.events.ExplosiveToolBreakBlocksEvent;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import io.github.thebusybiscuit.slimefun4.implementation.items.tools.ExplosivePickaxe;
import io.github.thebusybiscuit.slimefun4.implementation.items.weapons.IcyBow;
import org.bukkit.NamespacedKey;
import org.bukkit.Particle;
import org.bukkit.Tag;
import org.bukkit.entity.Arrow;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityShootBowEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;

/** Two Slimefun tools made to behave as players expect. */
final class Tweaks implements Listener {

    private static final int ICY_TICKS = 60;

    private final Plugin plugin;
    private final NamespacedKey icyArrow;

    Tweaks(Plugin plugin) {
        this.plugin = plugin;
        this.icyArrow = new NamespacedKey(plugin, "icy_arrow");
    }

    // The explosive pickaxe breaks the 3x3 around the block whatever it is (dirt, sand, logs); keep the blocks a
    // pickaxe mines. The explosive shovel already keeps to its own blocks.
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onExplosiveTool(ExplosiveToolBreakBlocksEvent e) {
        if (e.getExplosiveTool() instanceof ExplosivePickaxe) {
            e.getAdditionalBlocks().removeIf(b -> !Tag.MINEABLE_PICKAXE.isTagged(b.getType()));
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onShoot(EntityShootBowEvent e) {
        if (e.getEntity() instanceof Player && e.getProjectile() instanceof Arrow arrow
            && SlimefunItem.getByItem(e.getBow()) instanceof IcyBow) {
            arrow.getPersistentDataContainer().set(icyArrow, PersistentDataType.BOOLEAN, true);
        }
    }

    // Slimefun's icy bow freezes only players; a mob just gets two seconds of slowness, which barely shows. Freeze
    // the mob too (it shakes with frost) and hold it still for three seconds.
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onIcyHit(EntityDamageByEntityEvent e) {
        if (!(e.getDamager() instanceof Arrow arrow) || !arrow.getPersistentDataContainer().has(icyArrow)
            || !(e.getEntity() instanceof LivingEntity target) || target instanceof Player) {
            return;
        }
        target.setFreezeTicks(target.getMaxFreezeTicks());
        target.lockFreezeTicks(true);
        target.addPotionEffect(new PotionEffect(PotionEffectType.SLOWNESS, ICY_TICKS, 10));
        target.getWorld().spawnParticle(Particle.SNOWFLAKE, target.getLocation().add(0, target.getHeight() / 2, 0),
            25, 0.3, 0.4, 0.3, 0.02);
        plugin.getServer().getScheduler().runTaskLater(plugin, () -> target.lockFreezeTicks(false), ICY_TICKS);
    }
}
