package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.DecomposerBlockEntity;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class DecomposerModel extends GeoModel<DecomposerBlockEntity> {
    private static final ResourceLocation MODEL = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "geo/decomposer.geo.json");
    private static final ResourceLocation TEXTURE_ON = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/decomposer_atlas.png");
    private static final ResourceLocation TEXTURE_OFF = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/decomposer_atlas_off.png");
    private static final ResourceLocation ANIMATION = ResourceLocation.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "animations/decomposer.animation.json");

    @Override
    public ResourceLocation getModelResource(DecomposerBlockEntity animatable) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(DecomposerBlockEntity animatable) {
        return animatable.isPowered() ? TEXTURE_ON : TEXTURE_OFF;
    }

    @Override
    public ResourceLocation getAnimationResource(DecomposerBlockEntity animatable) {
        return ANIMATION;
    }
}
