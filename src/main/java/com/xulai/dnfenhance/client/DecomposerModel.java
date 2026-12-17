package com.xulai.dnfenhance.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.DecomposerBlockEntity;
import net.minecraft.resources.Identifier;

/**
 * 分解机 GeckoLib 模型（GeckoLib 5.x）：
 * - 几何：assets/dnfenhance/geo/decomposer.geo.json
 * - 动画：assets/dnfenhance/animations/decomposer.animation.json
 *   - animation.decomposer.idle    未通红石
 *   - animation.decomposer.working 通红石信号（齿轮旋转/冲压/排汽）
 * - 贴图：工作用 decomposer_atlas.png，断电用 decomposer_atlas_off.png
 */
public class DecomposerModel extends GeoModel<DecomposerBlockEntity> {
    public static final DataTicket<Boolean> POWERED = DataTicket.create(
            DnfEnhanceMod.MODID + ":decomposer_powered", Boolean.class);

    private static final Identifier MODEL = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "geo/decomposer.geo.json");
    private static final Identifier TEXTURE_ON = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/decomposer_atlas.png");
    private static final Identifier TEXTURE_OFF = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/decomposer_atlas_off.png");
    private static final Identifier ANIMATION = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "animations/decomposer.animation.json");

    @Override
    public void addAdditionalStateData(DecomposerBlockEntity animatable, Object context,
            GeoRenderState renderState) {
        renderState.addGeckolibData(POWERED, animatable.isPowered());
    }

    @Override
    public Identifier getModelResource(GeoRenderState renderState) {
        return MODEL;
    }

    @Override
    public Identifier getTextureResource(GeoRenderState renderState) {
        Boolean powered = renderState.getGeckolibData(POWERED);
        return Boolean.TRUE.equals(powered) ? TEXTURE_ON : TEXTURE_OFF;
    }

    @Override
    public Identifier getAnimationResource(DecomposerBlockEntity animatable) {
        return ANIMATION;
    }
}
