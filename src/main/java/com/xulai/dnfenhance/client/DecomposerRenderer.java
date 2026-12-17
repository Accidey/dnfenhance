package com.xulai.dnfenhance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.xulai.dnfenhance.block.DecomposerBlockEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoBlockRenderer;

import javax.annotation.Nullable;

public class DecomposerRenderer extends GeoBlockRenderer<DecomposerBlockEntity> {
    private static final float MODEL_SCALE = 2.0f;
    private static final double TRANSLATE_COMPENSATION = -1.0;

    public DecomposerRenderer(BlockEntityRendererProvider.Context context) {
        super(new DecomposerModel());
        withScale(MODEL_SCALE);
    }

    @Override
    public void preRender(PoseStack poseStack, DecomposerBlockEntity animatable, BakedGeoModel model,
            @Nullable MultiBufferSource bufferSource, @Nullable VertexConsumer buffer, boolean isReRender,
            float partialTick, int packedLight, int packedOverlay, float renderTick,
            float distX, float distY, float distZ) {
        this.blockRenderTranslations = new org.joml.Matrix4f(poseStack.last().pose());
        poseStack.translate(TRANSLATE_COMPENSATION, 0.0, TRANSLATE_COMPENSATION);
        scaleModelForRender(this.scaleWidth, this.scaleHeight, poseStack, animatable, model, isReRender,
                partialTick, packedLight, packedOverlay);
    }

    @Override
    public boolean shouldRenderOffScreen(DecomposerBlockEntity blockEntity) {
        return true;
    }
}
