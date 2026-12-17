package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.DecomposerBlockEntity;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

/**
 * 分解机 GeckoLib 模型：
 * - 几何：assets/dnfenhance/geo/decomposer.geo.json（Blockbench GeckoLib 导出）
 * - 动画：assets/dnfenhance/animations/decomposer.animation.json
 *   - animation.decomposer.idle    没通红石信号
 *   - animation.decomposer.working 通红石信号（10 枚核心齿轮旋转/冲压/抽屉/排汽）
 * - 贴图：通电工作用点亮图集 decomposer_atlas.png，断电用熄灭图集 decomposer_atlas_off.png
 */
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
