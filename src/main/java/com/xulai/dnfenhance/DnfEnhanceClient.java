package com.xulai.dnfenhance;

import com.xulai.dnfenhance.client.DecomposerRenderer;
import com.xulai.dnfenhance.client.DecomposerScreen;
import com.xulai.dnfenhance.client.EnhancementFurnaceRenderer;
import com.xulai.dnfenhance.client.EnhancementScreen;
import com.xulai.dnfenhance.registry.ModBlockEntities;
import com.xulai.dnfenhance.registry.ModMenus;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid = DnfEnhanceMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class DnfEnhanceClient {

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            MenuScreens.register(ModMenus.ENHANCEMENT_MENU.get(), EnhancementScreen::new);
            MenuScreens.register(ModMenus.DECOMPOSER_MENU.get(), DecomposerScreen::new);
            BlockEntityRenderers.register(ModBlockEntities.ENHANCEMENT_FURNACE.get(),
                    EnhancementFurnaceRenderer::new);
            BlockEntityRenderers.register(ModBlockEntities.DECOMPOSER.get(),
                    DecomposerRenderer::new);
        });
    }
}
