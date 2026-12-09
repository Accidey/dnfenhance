package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.enhance.MiasmaHelper;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

@EventBusSubscriber(modid = DnfEnhanceMod.MODID, value = Dist.CLIENT)
public final class MiasmaTooltipHandler {

    private MiasmaTooltipHandler() {}

    @SubscribeEvent
    public static void onItemTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (!MiasmaHelper.isActive(stack)) return;

        int level = MiasmaHelper.level(stack);
        int damage = (int) Math.round(MiasmaHelper.damageBonus(level) * 100.0D);
        if (damage <= 0) return;

        event.getToolTip().add(Component.empty());
        event.getToolTip().add(Component.translatable("dnfenhance.miasma.header", level)
                .withStyle(ChatFormatting.LIGHT_PURPLE));
        event.getToolTip().add(Component.translatable("dnfenhance.miasma.damage", damage)
                .withStyle(ChatFormatting.LIGHT_PURPLE));
    }
}
