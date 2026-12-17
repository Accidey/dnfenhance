package com.xulai.dnfenhance.enhance;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.registry.ModItems;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.animal.Pig;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.piglin.Piglin;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.AnvilUpdateEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.ArrayList;
import java.util.List;

@EventBusSubscriber(modid = DnfEnhanceMod.MODID)
public final class EnhanceEvents {
    private EnhanceEvents() {}

    /**
     * 强化炉 / 分解机底座刚好占满 2x2（机器方块位于 +x/+z 角，
     * 占用 (x-1..x) x (z-1..z) 四格）。禁止把任何方块放进这 2x2 区域。
     */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onEntityPlace(BlockEvent.EntityPlaceEvent event) {
        if (!(event.getLevel() instanceof net.minecraft.world.level.Level level)
                || level.isClientSide()) {
            return;
        }
        var placedState = event.getPlacedBlock();
        boolean selfIsMachine = placedState.getBlock() instanceof com.xulai.dnfenhance.block.EnhancementFurnaceBlock
                || placedState.getBlock() instanceof com.xulai.dnfenhance.block.DecomposerBlock;
        var pos = event.getPos();
        for (int dx = 0; dx <= 1; dx++) {
            for (int dz = 0; dz <= 1; dz++) {
                var m = pos.offset(dx, 0, dz);
                if (m.equals(pos) && selfIsMachine) {
                    continue; // 机器自己不算占用冲突
                }
                var st = level.getBlockState(m);
                if (st.getBlock() instanceof com.xulai.dnfenhance.block.EnhancementFurnaceBlock
                        || st.getBlock() instanceof com.xulai.dnfenhance.block.DecomposerBlock) {
                    event.setCanceled(true);
                    return;
                }
            }
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onItemAttributes(ItemAttributeModifierEvent event) {
        ItemStack stack = event.getItemStack();
        if (QingquanHelper.isActive(stack)) {
            QingquanHelper.applyAttributes(event);
            return;
        }

        int level = EnhanceLogic.getLevel(stack);
        if (level <= 0) return;

        scaleItemAttributes(event, level);
        MiasmaHelper.applyAttributes(event);
    }

    private static void scaleItemAttributes(ItemAttributeModifierEvent event, int level) {
        double percent = EnhanceLogic.bonusForLevel(level);
        if (percent <= 0) return;

        List<ItemAttributeModifiers.Entry> entries = List.copyOf(event.getModifiers());

        for (ItemAttributeModifiers.Entry entry : entries) {
            Holder<Attribute> attribute = entry.attribute();
            if (!EnhanceLogic.isEnhanceable(attribute)) continue;

            AttributeModifier modifier = entry.modifier();
            if (modifier.id().getNamespace().equals(DnfEnhanceMod.MODID)) continue;

            double base = modifier.amount();
            if (base <= 0.0) continue;

            event.replaceModifier(attribute,
                    new AttributeModifier(modifier.id(), base * (1.0 + percent), modifier.operation()),
                    entry.slot());
        }
    }

    @SubscribeEvent
    public static void onArrowFired(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide()) return;
        if (!(event.getEntity() instanceof AbstractArrow arrow)) return;
        if (!(arrow.getOwner() instanceof Player player)) return;

        ItemStack weapon = player.getMainHandItem();
        if (!(weapon.getItem() instanceof ProjectileWeaponItem)) {
            weapon = player.getOffhandItem();
        }
        if (!(weapon.getItem() instanceof ProjectileWeaponItem)) return;

        int level = EnhanceLogic.getLevel(weapon);
        if (level <= 0) return;

        double multiplier = 1.0 + EnhanceLogic.bonusForLevel(level);
        arrow.setBaseDamage(arrow.getBaseDamage() * multiplier);
    }

    private static final EquipmentSlot[] GEAR_SLOTS = {
            EquipmentSlot.MAINHAND, EquipmentSlot.OFFHAND,
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };
    private static final String MOB_GEAR_DONE = "DnfEnhance_MobGearDone";

    @SubscribeEvent
    public static void onMobGearJoinLevel(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide()) return;
        if (event.loadedFromDisk()) return;
        if (!(event.getEntity() instanceof Monster monster)) return;
        if (monster.getPersistentData().getBoolean(MOB_GEAR_DONE)) return;
        if (monster.getSpawnType() == null || monster.getSpawnType() == MobSpawnType.SPAWNER) return;
        if (EnhanceLogic.isMobBlacklisted(monster.getType())) return;

        RandomSource random = monster.getRandom();
        boolean hit = random.nextFloat() < EnhanceConfig.MOB_GEAR_CHANCE.get().floatValue();
        monster.getPersistentData().putBoolean(MOB_GEAR_DONE, true);
        if (!hit) return;

        List<EquipmentSlot> occupied = new ArrayList<>();
        for (EquipmentSlot slot : GEAR_SLOTS) {
            if (!monster.getItemBySlot(slot).isEmpty()) occupied.add(slot);
        }

        if (occupied.isEmpty()) {
            giveRandomEnhancedGear(monster, random);
            return;
        }

        ItemStack guaranteed = null;
        for (EquipmentSlot slot : GEAR_SLOTS) {
            ItemStack stack = monster.getItemBySlot(slot);
            if (stack.isEmpty() || !EnhanceLogic.isItemAllowed(stack)) continue;
            if (guaranteed == null) guaranteed = stack;
            if (random.nextBoolean()) {
                EnhanceLogic.applyLevel(stack, randomMobEnhanceLevel(random));
            }
        }
        if (guaranteed != null && EnhanceLogic.getLevel(guaranteed) == 0) {
            EnhanceLogic.applyLevel(guaranteed, randomMobEnhanceLevel(random));
        }
    }

    private static int randomMobEnhanceLevel(RandomSource random) {
        int max = Math.min(15, EnhanceLogic.maxLevel());
        if (max <= 10) return 1 + random.nextInt(max);
        if (random.nextFloat() < 0.9f) return 1 + random.nextInt(10);
        return 11 + random.nextInt(max - 10);
    }

    private static final EquipmentSlot[] GIVE_SLOTS = {
            EquipmentSlot.MAINHAND, EquipmentSlot.HEAD,
            EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    private static void giveRandomEnhancedGear(Monster monster, RandomSource random) {
        boolean piglin = monster instanceof Piglin;
        List<Item> pool = new ArrayList<>();
        for (Item item : MobGearPool.gearPool()) {
            if (piglin && !MobGearPool.isGolden(item)) continue;
            ItemStack candidate = new ItemStack(item);
            if (EnhanceLogic.isItemAllowed(candidate)) pool.add(item);
        }
        if (pool.isEmpty()) return;
        boolean gave = false;
        for (EquipmentSlot slot : GIVE_SLOTS) {
            if (random.nextBoolean()) {
                gave |= giveEnhancedGear(monster, random, pool, slot);
            }
        }
        if (!gave) giveEnhancedGear(monster, random, pool, EquipmentSlot.MAINHAND);
    }

    private static boolean giveEnhancedGear(Monster monster, RandomSource random, List<Item> pool,
            EquipmentSlot target) {
        if (!monster.getItemBySlot(target).isEmpty()) return false;
        for (int attempt = 0; attempt < 8; attempt++) {
            ItemStack stack = new ItemStack(pool.get(random.nextInt(pool.size())));
            if (monster.getEquipmentSlotForItem(stack) != target) continue;
            EnhanceLogic.applyLevel(stack, randomMobEnhanceLevel(random));
            monster.setItemSlot(target, stack);
            monster.setGuaranteedDrop(target);
            return true;
        }
        return false;
    }

    private static boolean hasElementalEnchantment(ItemStack stack) {
        for (Holder<Enchantment> holder : stack.getEnchantments().keySet()) {
            if (holder.unwrapKey().map(key -> key.location().getNamespace()).orElse("").equals("elementalcraft")) {
                return true;
            }
        }
        return false;
    }

    @SubscribeEvent
    public static void onLivingDeath(LivingDeathEvent event) {
        if (event.getEntity().level().isClientSide()) return;
        if (!(event.getEntity().level() instanceof ServerLevel level)) return;

        KaiLiPigHelper.KaiLiVariant variant = KaiLiPigHelper.getVariant(event.getEntity());
        if (variant != null) {
            if (!KaiLiPigHelper.isSummoned(event.getEntity())) return;
            KaiLiPigHelper.onMasterDied(event.getEntity());
            Player killer = playerResponsibleFor(event.getSource());
            if (killer == null) return;
            var lootingHolder = level.registryAccess()
                    .lookupOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT)
                    .getOrThrow(Enchantments.LOOTING);
            int looting = killer.getMainHandItem().getEnchantmentLevel(lootingHolder);
            KaiLiPigHelper.dropLoot(level, event.getEntity(), variant, looting);
            return;
        }

        if (!(event.getEntity() instanceof Monster monster)) return;

        boolean carriedEnhancedGear = false;
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            if (slot == EquipmentSlot.OFFHAND || slot == EquipmentSlot.BODY) continue;
            ItemStack gear = monster.getItemBySlot(slot);
            if (!gear.isEmpty() && EnhanceLogic.getLevel(gear) > 0) {
                carriedEnhancedGear = true;
                if (hasElementalEnchantment(gear)) continue;
                monster.setItemSlot(slot, ItemStack.EMPTY);
                if (EnhanceConfig.MOB_ENHANCED_GEAR_DROP.get()) {
                    level.addFreshEntity(new ItemEntity(level,
                            monster.getX(), monster.getY() + 0.4, monster.getZ(), gear));
                }
            }
        }

        if (carriedEnhancedGear && event.getSource().getEntity() instanceof Player killer) {
            var lootingHolder = level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT)
                    .getOrThrow(Enchantments.LOOTING);
            float chance = EnhanceConfig.CARBON_DROP_CHANCE.get().floatValue()
                    + 0.05f * killer.getMainHandItem().getEnchantmentLevel(lootingHolder);
            RandomSource random = level.getRandom();
            if (random.nextFloat() < chance) {
                int count = 1 + random.nextInt(3);
                ItemStack carbon = new ItemStack(ModItems.FURNACE_CARBON.get(), count);
                level.addFreshEntity(new ItemEntity(level,
                        monster.getX(), monster.getY() + 0.4, monster.getZ(), carbon));
            }
        }
    }

    private static Player playerResponsibleFor(net.minecraft.world.damagesource.DamageSource source) {
        Entity direct = source.getEntity();
        if (direct instanceof Player player) {
            return player;
        }
        if (direct instanceof net.minecraft.world.entity.projectile.Projectile projectile
                && projectile.getOwner() instanceof Player owner) {
            return owner;
        }
        if (direct instanceof net.minecraft.world.entity.TamableAnimal tameable
                && tameable.getOwner() instanceof Player owner) {
            return owner;
        }
        Entity indirect = source.getDirectEntity();
        if (indirect != direct && indirect instanceof Player player) {
            return player;
        }
        return null;
    }

    @SubscribeEvent
    public static void onLivingDamage(LivingDamageEvent.Post event) {
        if (event.getEntity().level().isClientSide()) return;
        if (!(event.getEntity() instanceof Pig pig)) return;
        KaiLiPigHelper.KaiLiVariant variant = KaiLiPigHelper.combatVariantOf(pig);
        if (variant == null) return;
        if (!KaiLiPigHelper.isSummoned(pig)) return;
        if (!(event.getSource().getEntity() instanceof Player attacker)) return;
        if (!(pig.level() instanceof ServerLevel level)) return;
        KaiLiPigHelper.onKaiLiAttacked(level, pig, variant, attacker);
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        KaiLiPigHelper.tickMasters(event.getServer());
        if (++nameRepairTimer < 20) return;
        nameRepairTimer = 0;
        KaiLiPigHelper.tickLeash(event.getServer());
        for (ServerPlayer player : event.getServer().getPlayerList().getPlayers()) {
            repairInventory(player);
        }
    }

    private static int nameRepairTimer;

    private static void repairInventory(Player player) {
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            EnhanceLogic.repairDisplayName(player.getInventory().getItem(i));
        }
    }

    @SubscribeEvent
    public static void onEntityJoinLevel(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide()) return;
        if (!(event.getEntity() instanceof Pig pig)) return;

        KaiLiPigHelper.KaiLiVariant variant = KaiLiPigHelper.combatVariantOf(pig);
        if (variant == null) return;
        if (!KaiLiPigHelper.isSummoned(pig)) return;
        if (!KaiLiPigHelper.isCombatActive(pig)) return;
        if (event.getLevel() instanceof ServerLevel level) {
            KaiLiPigHelper.registerCombat(level, pig, variant);
        }
    }

    @SubscribeEvent
    public static void onExplosionDetonate(ExplosionEvent.Detonate event) {
        var source = event.getExplosion().getDirectSourceEntity();
        if (source != null && source.getTags().contains(KaiLiPigHelper.TAG_TNT)) {
            event.getExplosion().getToBlow().clear();
            event.getAffectedEntities().removeIf(entity ->
                    entity instanceof Pig pig && KaiLiPigHelper.getVariant(pig) != null);
        }
    }

    @SubscribeEvent
    public static void onAnvilUpdate(AnvilUpdateEvent event) {
        ItemStack left = event.getLeft();
        int level = EnhanceLogic.getLevel(left);
        if (level <= 0) return;
        if (!event.getRight().isEmpty()) return;

        String name = event.getName();
        if (name == null || name.isBlank()) return;
        if (name.equals(left.getHoverName().getString())) return;

        int repairCost = left.getOrDefault(DataComponents.REPAIR_COST, 0);
        if (repairCost + 1 >= 40 && !event.getPlayer().getAbilities().instabuild) return;

        ItemStack output = left.copy();
        output.set(DataComponents.CUSTOM_NAME,
                EnhanceLogic.buildDisplayName(level, EnhanceLogic.stripLevelMarker(name)));
        event.setOutput(output);
        event.setCost(repairCost + 1L);
        event.setMaterialCost(0);
    }
}
