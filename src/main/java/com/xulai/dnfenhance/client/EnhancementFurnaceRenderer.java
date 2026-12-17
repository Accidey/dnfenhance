package com.xulai.dnfenhance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoBlockRenderer;

import javax.annotation.Nullable;

public class EnhancementFurnaceRenderer extends GeoBlockRenderer<EnhancementFurnaceBlockEntity> {
    public EnhancementFurnaceRenderer(BlockEntityRendererProvider.Context context) {
        super(new EnhancementFurnaceModel());
        withScale(2.0f);
    }

    @Override
    public void preRender(PoseStack poseStack, EnhancementFurnaceBlockEntity animatable, BakedGeoModel model,
            @Nullable MultiBufferSource bufferSource, @Nullable VertexConsumer buffer, boolean isReRender,
            float partialTick, int packedLight, int packedOverlay, int colour) {
        this.blockRenderTranslations = new org.joml.Matrix4f(poseStack.last().pose());
        scaleModelForRender(this.scaleWidth, this.scaleHeight, poseStack, animatable, model, isReRender,
                partialTick, packedLight, packedOverlay);
    }

    @Override
    public AABB getRenderBoundingBox(EnhancementFurnaceBlockEntity blockEntity) {
        BlockPos pos = blockEntity.getBlockPos();
        return new AABB(pos.getX() - 1.2, pos.getY(), pos.getZ() - 1.2,
                pos.getX() + 2.2, pos.getY() + 3.0, pos.getZ() + 2.2);
    }
}
