package com.xulai.dnfenhance.enhance;

import com.google.common.collect.Multimap;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.event.ItemAttributeModifierEvent;

import java.util.UUID;

public final class QingquanHelper {
    private QingquanHelper() {}

    private static final UUID BASE_ATTACK_DAMAGE_UUID =
            UUID.fromString("CB3F55D3-645C-4F38-A497-9C13A33DB5CF");
    private static final UUID DAMAGE_UUID =
            UUID.fromString("0f6e3a4c-9b1d-4a7e-8c2f-5d6b7a8c9e01");
    private static final UUID ATTACK_SPEED_UUID =
            UUID.fromString("1a7f4b5d-8c2e-4b6f-9d3a-6e7c8b9d0f12");
    private static final UUID MOVEMENT_SPEED_UUID =
            UUID.fromString("2b8a5c6e-9d3f-4c7a-8e4b-7f8d9c0e1a23");

    public static boolean isActive(ItemStack stack) {
        if (!stack.is(Items.WOODEN_SWORD)) return false;
        if (!EnhanceConfig.QINGQUAN_ENABLED.get()) return false;
        return level(stack) > 0;
    }

    public static int level(ItemStack stack) {
        return Math.min(Math.max(EnhanceLogic.getLevel(stack), 0), EnhanceConfig.QINGQUAN_MAX_LEVEL.get());
    }

    public static double damageGrowth(int level) {
        return EnhanceConfig.QINGQUAN_DAMAGE_CURVE_MULTIPLIER.get() * EnhanceLogic.bonusForLevel(level);
    }

    public static double speedBonus(int level) {
        return Math.min(EnhanceConfig.QINGQUAN_SPEED_CAP.get(), level * EnhanceConfig.QINGQUAN_SPEED_PER_LEVEL.get());
    }

    public static void applyAttributes(ItemAttributeModifierEvent event) {
        if (event.getSlotType() != EquipmentSlot.MAINHAND) return;

        int level = level(event.getItemStack());
        if (level <= 0) return;

        Multimap<Attribute, AttributeModifier> defaults = event.getOriginalModifiers();
        AttributeModifier baseModifier = null;
        double base = 0.0D;
        for (AttributeModifier modifier : defaults.get(Attributes.ATTACK_DAMAGE)) {
            if (!modifier.getId().equals(BASE_ATTACK_DAMAGE_UUID)) continue;
            if (modifier.getAmount() > base) {
                base = modifier.getAmount();
                baseModifier = modifier;
            }
        }

        if (base > 0.0D && baseModifier != null) {
            event.removeModifier(Attributes.ATTACK_DAMAGE, baseModifier);
            event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(DAMAGE_UUID,
                    "Qingquan Flow damage", base * (1.0D + damageGrowth(level)),
                    AttributeModifier.Operation.ADDITION));
        }

        double speed = speedBonus(level);
        if (speed > 0.0D) {
            event.addModifier(Attributes.ATTACK_SPEED, new AttributeModifier(ATTACK_SPEED_UUID,
                    "Qingquan Flow attack speed", speed, AttributeModifier.Operation.MULTIPLY_TOTAL));
            event.addModifier(Attributes.MOVEMENT_SPEED, new AttributeModifier(MOVEMENT_SPEED_UUID,
                    "Qingquan Flow movement speed", speed, AttributeModifier.Operation.MULTIPLY_TOTAL));
        }
    }
}
