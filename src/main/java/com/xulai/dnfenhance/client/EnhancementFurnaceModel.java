package com.xulai.dnfenhance.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.resources.Identifier;

/**
 * 强化炉 GeckoLib 模型（GeckoLib 5.x）：
 * - 几何：assets/dnfenhance/geo/enhancement_furnace.geo.json
 * - 动画：assets/dnfenhance/animations/enhancement_furnace.animation.json
 * - 贴图：点亮时用 steampunk_atlas.png，空闲用 steampunk_atlas_off.png
 *   5.x 中 getTextureResource 只拿到 GeoRenderState，故通过 DataTicket 传递点亮状态。
 */
public class EnhancementFurnaceModel extends GeoModel<EnhancementFurnaceBlockEntity> {
    public static final DataTicket<Boolean> LIT = DataTicket.create(
            DnfEnhanceMod.MODID + ":enhancement_furnace_lit", Boolean.class);

    private static final Identifier MODEL = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "geo/enhancement_furnace.geo.json");
    private static final Identifier TEXTURE_LIT = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/steampunk_atlas.png");
    private static final Identifier TEXTURE_OFF = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "textures/block/steampunk_atlas_off.png");
    private static final Identifier ANIMATION = Identifier.fromNamespaceAndPath(
            DnfEnhanceMod.MODID, "animations/enhancement_furnace.animation.json");

    @Override
    public void addAdditionalStateData(EnhancementFurnaceBlockEntity animatable, Object context,
            GeoRenderState renderState) {
        renderState.addGeckolibData(LIT, animatable.isLitVisual());
    }

    @Override
    public Identifier getModelResource(GeoRenderState renderState) {
        return MODEL;
    }

    @Override
    public Identifier getTextureResource(GeoRenderState renderState) {
        Boolean lit = renderState.getGeckolibData(LIT);
        return Boolean.TRUE.equals(lit) ? TEXTURE_LIT : TEXTURE_OFF;
    }

    @Override
    public Identifier getAnimationResource(EnhancementFurnaceBlockEntity animatable) {
        return ANIMATION;
    }
}
