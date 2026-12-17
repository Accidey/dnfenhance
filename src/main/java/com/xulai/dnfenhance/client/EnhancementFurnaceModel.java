package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

/**
 * 强化炉 GeckoLib 模型：
 * - 几何：assets/dnfenhance/geo/enhancement_furnace.geo.json（Blockbench GeckoLib 导出）
 * - 动画：assets/dnfenhance/animations/enhancement_furnace.animation.json
 * - 贴图：激活/红石点亮时用亮灯图集，空闲时用未点亮图集（仅换贴图，不使用自发光 RenderType，兼容光影）
 */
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
