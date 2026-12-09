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

public final class MiasmaHelper {
    private MiasmaHelper() {}

    private static final UUID BASE_ATTACK_DAMAGE_UUID =
            UUID.fromString("CB3F55D3-645C-4F38-A497-9C13A33DB5CF");
    private static final UUID DAMAGE_UUID =
            UUID.fromString("3c9d1e7f-a2b4-4d8c-9e1f-6a2b3c4d5e60");

    public static boolean isActive(ItemStack stack) {
        if (!stack.is(Items.WOODEN_AXE)) return false;
        if (!EnhanceConfig.MIASMA_ENABLED.get()) return false;
        return level(stack) > 0;
    }

    public static int level(ItemStack stack) {
        return Math.min(Math.max(EnhanceLogic.getLevel(stack), 0), EnhanceConfig.MIASMA_MAX_LEVEL.get());
    }

    public static double damageBonus(int level) {
        return level * EnhanceConfig.MIASMA_DAMAGE_PER_LEVEL.get();
    }

    public static void applyAttributes(ItemAttributeModifierEvent event) {
        if (event.getSlotType() != EquipmentSlot.MAINHAND) return;

        ItemStack stack = event.getItemStack();
        if (!isActive(stack)) return;

        double bonus = damageBonus(level(stack));
        if (bonus <= 0.0D) return;

        double base = 0.0D;
        Multimap<Attribute, AttributeModifier> defaults = event.getOriginalModifiers();
        for (AttributeModifier modifier : defaults.get(Attributes.ATTACK_DAMAGE)) {
            if (!modifier.getId().equals(BASE_ATTACK_DAMAGE_UUID)) continue;
            if (modifier.getAmount() > base) base = modifier.getAmount();
        }
        if (base <= 0.0D) return;

        event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(DAMAGE_UUID,
                "Miasma Breath damage", base * bonus, AttributeModifier.Operation.ADDITION));
    }
}
