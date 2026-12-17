package com.xulai.dnfenhance.client;

import com.geckolib.renderer.GeoBlockRenderer;
import com.geckolib.renderer.base.RenderPassInfo;
import com.xulai.dnfenhance.block.DecomposerBlockEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;

public class DecomposerRenderer
        extends GeoBlockRenderer<DecomposerBlockEntity, BlockEntityRenderState> {
    public DecomposerRenderer(BlockEntityRendererProvider.Context context) {
        super(context, new DecomposerModel());
        withScale(2.0f);
    }

    @Override
    public void preRenderPass(RenderPassInfo renderPassInfo,
            SubmitNodeCollector submitNodeCollector) {
    }
}
