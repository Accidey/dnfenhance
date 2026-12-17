package com.xulai.dnfenhance.client;

import com.xulai.dnfenhance.DnfEnhanceMod;
import com.xulai.dnfenhance.block.DecomposerBlock;
import com.xulai.dnfenhance.block.EnhancementFurnaceBlock;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = DnfEnhanceMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class MachineInteractionHandler {
    private static final double REACH = 4.5;
    private static final double SEARCH_MARGIN = 1.5;
    private static final double HIT_MARGIN = 0.95;

    private MachineInteractionHandler() {
    }

    @SubscribeEvent
    public static void onInteraction(InputEvent.InteractionKeyMappingTriggered event) {
        if (!event.isUseItem() || event.isAttack()) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null || minecraft.level == null || minecraft.gameMode == null) {
            return;
        }
        Vec3 eye = minecraft.player.getEyePosition(1.0F);
        Vec3 end = eye.add(minecraft.player.getViewVector(1.0F).scale(REACH));
        BlockHitResult machineHit = findMachineHit(minecraft, eye, end);
        if (machineHit == null) {
            return;
        }
        double machineDistance = machineHit.getLocation().distanceToSqr(eye);
        HitResult vanillaHit = minecraft.hitResult;
        if (vanillaHit != null && vanillaHit.getType() != HitResult.Type.MISS) {
            boolean vanillaIsMachine = false;
            if (vanillaHit.getType() == HitResult.Type.BLOCK) {
                BlockState vanillaState = minecraft.level.getBlockState(((BlockHitResult) vanillaHit).getBlockPos());
                vanillaIsMachine = vanillaState.getBlock() instanceof EnhancementFurnaceBlock
                        || vanillaState.getBlock() instanceof DecomposerBlock;
            }
            if (!vanillaIsMachine && vanillaHit.getLocation().distanceToSqr(eye) < machineDistance) {
                return;
            }
        }
        event.setSwingHand(false);
        event.setCanceled(true);
        minecraft.gameMode.useItemOn(minecraft.player, event.getHand(), clampHit(machineHit));
    }

    private static BlockHitResult clampHit(BlockHitResult hit) {
        BlockPos pos = hit.getBlockPos();
        double centerX = pos.getX() + 0.5;
        double centerY = pos.getY() + 0.5;
        double centerZ = pos.getZ() + 0.5;
        Vec3 location = hit.getLocation();
        double x = clampAxis(location.x, centerX);
        double y = clampAxis(location.y, centerY);
        double z = clampAxis(location.z, centerZ);
        if (x == location.x && y == location.y && z == location.z) {
            return hit;
        }
        return new BlockHitResult(new Vec3(x, y, z), hit.getDirection(), pos, hit.isInside());
    }

    private static double clampAxis(double value, double center) {
        double delta = value - center;
        if (delta > HIT_MARGIN) {
            return center + HIT_MARGIN;
        }
        if (delta < -HIT_MARGIN) {
            return center - HIT_MARGIN;
        }
        return value;
    }

    private static BlockHitResult findMachineHit(Minecraft minecraft, Vec3 start, Vec3 end) {
        double margin = SEARCH_MARGIN;
        BlockPos min = BlockPos.containing(
                Math.min(start.x, end.x) - margin, Math.min(start.y, end.y) - margin, Math.min(start.z, end.z) - margin);
        BlockPos max = BlockPos.containing(
                Math.max(start.x, end.x) + margin, Math.max(start.y, end.y) + margin, Math.max(start.z, end.z) + margin);
        BlockHitResult closest = null;
        double closestDistance = Double.MAX_VALUE;
        for (BlockPos pos : BlockPos.betweenClosed(min, max)) {
            BlockState state = minecraft.level.getBlockState(pos);
            if (!(state.getBlock() instanceof EnhancementFurnaceBlock)
                    && !(state.getBlock() instanceof DecomposerBlock)) {
                continue;
            }
            BlockPos immutablePos = pos.immutable();
            VoxelShape shape = state.getShape(minecraft.level, immutablePos);
            BlockHitResult hit = shape.clip(start, end, immutablePos);
            if (hit == null) {
                continue;
            }
            double distance = hit.getLocation().distanceToSqr(start);
            if (distance < closestDistance) {
                closestDistance = distance;
                closest = hit;
            }
        }
        return closest;
    }
}
