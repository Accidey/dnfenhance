package com.xulai.dnfenhance;

import com.xulai.dnfenhance.client.DecomposerRenderer;
import com.xulai.dnfenhance.client.DecomposerScreen;
import com.xulai.dnfenhance.client.EnhancementFurnaceRenderer;
import com.xulai.dnfenhance.client.EnhancementScreen;
import com.xulai.dnfenhance.registry.ModBlockEntities;
import com.xulai.dnfenhance.registry.ModMenus;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;

@Mod(value = DnfEnhanceMod.MODID, dist = Dist.CLIENT)
public class DnfEnhanceClient {
    public DnfEnhanceClient(IEventBus modEventBus, ModContainer container) {
        modEventBus.addListener((RegisterMenuScreensEvent event) -> {
            event.register(ModMenus.ENHANCEMENT_MENU.get(), EnhancementScreen::new);
            event.register(ModMenus.DECOMPOSER_MENU.get(), DecomposerScreen::new);
        });

        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) -> {
            event.registerBlockEntityRenderer(ModBlockEntities.ENHANCEMENT_FURNACE.get(),
                    EnhancementFurnaceRenderer::new);
            event.registerBlockEntityRenderer(ModBlockEntities.DECOMPOSER.get(),
                    DecomposerRenderer::new);
        });

        container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
    }
}
