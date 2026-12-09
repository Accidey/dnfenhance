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

import java.util.List;

public final class QingquanHelper {
    private QingquanHelper() {}

    private static final Identifier DAMAGE_ID =
            Identifier.fromNamespaceAndPath(DnfEnhanceMod.MODID, "qingquan_wooden_sword_damage");
    private static final Identifier ATTACK_SPEED_ID =
            Identifier.fromNamespaceAndPath(DnfEnhanceMod.MODID, "qingquan_wooden_sword_attack_speed");
    private static final Identifier MOVEMENT_SPEED_ID =
            Identifier.fromNamespaceAndPath(DnfEnhanceMod.MODID, "qingquan_wooden_sword_movement_speed");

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
        int level = level(event.getItemStack());
        if (level <= 0) return;

        double base = baseAttackDamage(event.getDefaultModifiers().modifiers());
        if (base > 0.0D) {
            event.removeModifier(Attributes.ATTACK_DAMAGE, Item.BASE_ATTACK_DAMAGE_ID);
            event.replaceModifier(Attributes.ATTACK_DAMAGE,
                    new AttributeModifier(DAMAGE_ID, base * (1.0D + damageGrowth(level)),
                            AttributeModifier.Operation.ADD_VALUE),
                    EquipmentSlotGroup.MAINHAND);
        }

        double speed = speedBonus(level);
        if (speed > 0.0D) {
            event.replaceModifier(Attributes.ATTACK_SPEED,
                    new AttributeModifier(ATTACK_SPEED_ID, speed, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL),
                    EquipmentSlotGroup.MAINHAND);
            event.replaceModifier(Attributes.MOVEMENT_SPEED,
                    new AttributeModifier(MOVEMENT_SPEED_ID, speed, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL),
                    EquipmentSlotGroup.MAINHAND);
        }
    }

    private static double baseAttackDamage(List<ItemAttributeModifiers.Entry> entries) {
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
