package com.xulai.dnfenhance.enhance;

import com.xulai.dnfenhance.DnfEnhanceMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;

public final class MiasmaHelper {
    private MiasmaHelper() {}

    private static final ResourceLocation DAMAGE_ID =
            ResourceLocation.fromNamespaceAndPath(DnfEnhanceMod.MODID, "miasma_breath_wooden_axe_damage");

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
        ItemStack stack = event.getItemStack();
        if (!isActive(stack)) return;

        double bonus = damageBonus(level(stack));
        if (bonus <= 0.0) return;

        double base = EnhanceLogic.baseAttackDamage(event.getDefaultModifiers().modifiers());
        if (base <= 0.0) return;

        event.addModifier(Attributes.ATTACK_DAMAGE,
                new AttributeModifier(DAMAGE_ID, base * bonus, AttributeModifier.Operation.ADD_VALUE),
                EquipmentSlotGroup.MAINHAND);
    }
}
