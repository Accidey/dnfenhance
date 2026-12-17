package com.xulai.dnfenhance.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.resources.Identifier;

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
