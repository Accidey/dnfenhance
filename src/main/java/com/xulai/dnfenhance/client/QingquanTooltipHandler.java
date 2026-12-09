package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.enhance.QingquanHelper;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = DnfEnhanceMod.MODID, value = Dist.CLIENT)
public final class QingquanTooltipHandler {
    private QingquanTooltipHandler() {}

    @SubscribeEvent
    public static void onItemTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (!QingquanHelper.isActive(stack)) return;

        int level = QingquanHelper.level(stack);
        int damage = (int) Math.round(QingquanHelper.damageGrowth(level) * 100.0D);
        int speed = (int) Math.round(QingquanHelper.speedBonus(level) * 100.0D);
        if (damage <= 0 && speed <= 0) return;

        event.getToolTip().add(Component.empty());
        event.getToolTip().add(Component.translatable("dnfenhance.qingquan.header", level)
                .withStyle(ChatFormatting.LIGHT_PURPLE));
        event.getToolTip().add(Component.translatable("dnfenhance.qingquan.damage", damage)
                .withStyle(ChatFormatting.LIGHT_PURPLE));
        event.getToolTip().add(Component.translatable("dnfenhance.qingquan.speed", speed, speed)
                .withStyle(ChatFormatting.LIGHT_PURPLE));
    }
}
