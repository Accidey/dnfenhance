package com.xulai.dnfenhance.enhance;

import com.xulai.dnfenhance.DnfEnhanceMod;
import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;

public final class MiasmaHelper {
    private MiasmaHelper() {}

    private static final Identifier DAMAGE_ID =
            Identifier.fromNamespaceAndPath(DnfEnhanceMod.MODID, "miasma_breath_wooden_axe_damage");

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
        if (bonus <= 0.0D) return;

        double base = baseAttackDamage(event.getDefaultModifiers().modifiers());
        if (base <= 0.0D) return;

        event.addModifier(Attributes.ATTACK_DAMAGE,
                new AttributeModifier(DAMAGE_ID, base * bonus, AttributeModifier.Operation.ADD_VALUE),
                EquipmentSlotGroup.MAINHAND);
    }

    private static double baseAttackDamage(java.util.List<ItemAttributeModifiers.Entry> entries) {
        double base = 0.0D;
        for (ItemAttributeModifiers.Entry entry : entries) {
            Holder<Attribute> attribute = entry.attribute();
            if (!attribute.equals(Attributes.ATTACK_DAMAGE)) continue;
            AttributeModifier modifier = entry.modifier();
            if (!modifier.id().equals(Item.BASE_ATTACK_DAMAGE_ID)) continue;
            if (modifier.amount() > base) base = modifier.amount();
        }
        return base;
    }
}
