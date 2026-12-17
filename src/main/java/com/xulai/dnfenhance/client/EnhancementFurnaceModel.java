package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class EnhancementFurnaceModel extends GeoModel<EnhancementFurnaceBlockEntity> {
    private static final ResourceLocation MODEL = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "geo/enhancement_furnace.geo.json");
    private static final ResourceLocation TEXTURE_LIT = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/steampunk_atlas.png");
    private static final ResourceLocation TEXTURE_OFF = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/steampunk_atlas_off.png");
    private static final ResourceLocation ANIMATION = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "animations/enhancement_furnace.animation.json");

    @Override
    public ResourceLocation getModelResource(EnhancementFurnaceBlockEntity animatable) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(EnhancementFurnaceBlockEntity animatable) {
        return animatable.isLitVisual() ? TEXTURE_LIT : TEXTURE_OFF;
    }

    @Override
    public ResourceLocation getAnimationResource(EnhancementFurnaceBlockEntity animatable) {
        return ANIMATION;
    }
}
