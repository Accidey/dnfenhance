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

/** 强化炉方块实体渲染器（统一使用原版 entityCutoutNoCull，不使用自发光层以免与光影冲突）。 */
public class EnhancementFurnaceRenderer extends GeoBlockRenderer<EnhancementFurnaceBlockEntity> {
    public EnhancementFurnaceRenderer(BlockEntityRendererProvider.Context context) {
        super(new EnhancementFurnaceModel());
        // 2 倍放大：底座正好铺满 2x2 格（相当于 4 个熔炉大小），高约 2.6 格
        withScale(2.0f);
    }

    /**
     * 渲染原点保持方块最小角点（= 2x2 底座中心），去掉原版 GeoBlockRenderer
     * translate(0.5, 0, 0.5) 的单格中心平移。这样 2 倍模型正好铺满
     * (x-1..x) x (z-1..z) 四个格子（与 canSurvive 的伴随格一致），
     * 朝向旋转也绕底座中心进行、不会偏移。
     */
    @Override
    public void preRender(PoseStack poseStack, EnhancementFurnaceBlockEntity animatable, BakedGeoModel model,
            @Nullable MultiBufferSource bufferSource, @Nullable VertexConsumer buffer, boolean isReRender,
            float partialTick, int packedLight, int packedOverlay, int colour) {
        this.blockRenderTranslations = new org.joml.Matrix4f(poseStack.last().pose());
        // 原点即方块角点 = 底座中心，无需平移
        scaleModelForRender(this.scaleWidth, this.scaleHeight, poseStack, animatable, model, isReRender,
                partialTick, packedLight, packedOverlay);
    }

    /** 模型放大后占 2x2 格、高约 2.6 格，扩大渲染包围盒避免被裁掉。 */
    @Override
    public AABB getRenderBoundingBox(EnhancementFurnaceBlockEntity blockEntity) {
        BlockPos pos = blockEntity.getBlockPos();
        return new AABB(pos.getX() - 1.2, pos.getY(), pos.getZ() - 1.2,
                pos.getX() + 2.2, pos.getY() + 3.0, pos.getZ() + 2.2);
    }
}
