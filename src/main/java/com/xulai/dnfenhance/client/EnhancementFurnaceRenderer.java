package com.xulai.dnfenhance.client;

import com.geckolib.renderer.GeoBlockRenderer;
import com.geckolib.renderer.base.RenderPassInfo;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlockEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;

public class EnhancementFurnaceRenderer
        extends GeoBlockRenderer<EnhancementFurnaceBlockEntity, BlockEntityRenderState> {
    public EnhancementFurnaceRenderer(BlockEntityRendererProvider.Context context) {
        super(context, new EnhancementFurnaceModel());
        withScale(2.0f);
    }

    @Override
    public void preRenderPass(RenderPassInfo renderPassInfo,
            SubmitNodeCollector submitNodeCollector) {
    }
}
