package com.xulai.dnfenhance.block;

import com.xulai.dnfenhance.enhance.EnhanceConfig;
import com.xulai.dnfenhance.enhance.EnhanceLogic;
import com.xulai.dnfenhance.enhance.KaiLiPigHelper;
import com.xulai.dnfenhance.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import com.geckolib.animatable.GeoBlockEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.RawAnimation;
import com.geckolib.util.GeckoLibUtil;

import java.util.UUID;

public class EnhancementFurnaceBlockEntity extends BaseContainerBlockEntity implements WorldlyContainer, GeoBlockEntity {
    public static final int SLOT_CARBON = 0;
    public static final int SLOT_EQUIP = 1;
    public static final int SLOT_PROTECT = 2;
    public static final int ANIM_IDLE = 0;
    public static final int ANIM_ENHANCING = 1;
    public static final int ANIM_SUCCESS = 2;
    public static final int ANIM_FAILURE = 3;
    private static final int OUTCOME_NONE = 0;
    private static final int OUTCOME_SUCCESS = 1;
    private static final int OUTCOME_FAILURE = 2;

    private static final RawAnimation RAW_IDLE = RawAnimation.begin().thenLoop("animation.enhancement_furnace.idle");
    private static final RawAnimation RAW_ENHANCING = RawAnimation.begin().thenLoop("animation.enhancement_furnace.enhancing");
    private static final RawAnimation RAW_SUCCESS = RawAnimation.begin().thenPlayAndHold("animation.enhancement_furnace.success");
    private static final RawAnimation RAW_FAILURE = RawAnimation.begin().thenPlayAndHold("animation.enhancement_furnace.failure");

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    private NonNullList<ItemStack> items = NonNullList.withSize(3, ItemStack.EMPTY);
    private int autoTarget = 0;
    private boolean autoCompleted = false;
    private int tickCounter = 0;
    private int litTimer = 0;
    private UUID autoOwner = null;
    private double kaiLiLuck = 0.0;
    private boolean pityReady = false;
    private int auraCount = 0;
    private int auraVariant = -1;
    private int animPhase = ANIM_IDLE;
    private int phaseTicks = 0;
    private int pendingOutcome = OUTCOME_NONE;

    public EnhancementFurnaceBlockEntity(BlockPos pos, BlockState state) {
        super(com.xulai.dnfenhance.registry.ModBlockEntities.ENHANCEMENT_FURNACE.get(), pos, state);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, EnhancementFurnaceBlockEntity be) {
        if (level.isClientSide()) return;
        KaiLiPigHelper.NearbyAura aura = KaiLiPigHelper.scanAura(level, pos);
        be.auraCount = aura.count();
        be.auraVariant = aura.variant() == null ? -1 : aura.variant().ordinal();
        boolean powered = EnhanceLogic.hasMachineSignal(level, pos);
        boolean autoActive = be.autoTarget > 0 && powered;
        if (powered && be.litTimer < 2) {
            be.litTimer = 2;
        }
        if (autoActive) {
            be.litTimer = 40;
        }
        be.updateLit();
        be.tickAnimation(autoActive);
        if (be.autoTarget <= 0) return;
        if (!powered) return;
        be.tickCounter++;
        if (be.tickCounter % 20 != 0) return;

        ItemStack equip = be.getItem(SLOT_EQUIP);
        if (!EnhanceLogic.canEnhance(equip)) {
            be.autoTarget = 0;
            be.setChanged();
            return;
        }
        int current = EnhanceLogic.getLevel(equip);
        int effectiveTarget = Math.min(be.autoTarget, EnhanceLogic.maxLevel());
        if (current >= effectiveTarget) {
            be.autoTarget = 0;
            be.autoCompleted = true;
            be.setChanged();
            return;
        }

        if (current + 1 > EnhanceLogic.maxLevel()) {
            be.autoTarget = 0;
            be.autoCompleted = true;
            be.setChanged();
            return;
        }

        int target = current + 1;
        boolean wouldDestroy = EnhanceLogic.penaltyType(target) == EnhanceLogic.Penalty.DESTROY
                && !EnhanceLogic.isProtectionCharm(be.getItem(SLOT_PROTECT));
        if (wouldDestroy) {
            be.autoTarget = 0;
            be.setChanged();
            if (be.autoOwner != null && be.level != null && be.level.getServer() != null) {
                ServerPlayer owner = be.level.getServer().getPlayerList().getPlayer(be.autoOwner);
                if (owner != null) {
                    owner.sendSystemMessage(
                            Component.translatable("dnfenhance.msg.auto_stopped", equip.getHoverName())
                                    .withStyle(ChatFormatting.YELLOW));
                }
            }
            return;
        }

        KaiLiPigHelper.NearbyAura nearby = KaiLiPigHelper.scanAura(level, pos);
        if (EnhanceLogic.aura(nearby.variant(), nearby.count()).mustFail()) {
            be.autoTarget = 0;
            be.setChanged();
            if (be.autoOwner != null && be.level != null && be.level.getServer() != null) {
                ServerPlayer owner = be.level.getServer().getPlayerList().getPlayer(be.autoOwner);
                if (owner != null) {
                    owner.sendSystemMessage(
                            Component.translatable("dnfenhance.msg.auto_stopped_aura")
                                    .withStyle(ChatFormatting.YELLOW));
                }
            }
            return;
        }

        // 成功/失败动画播放期间暂停自动强化节奏，避免刚播几 tick 就被下一次强化打断
        if (be.animPhase == ANIM_SUCCESS || be.animPhase == ANIM_FAILURE) {
            return;
        }

        be.enhanceOnce(null);
    }

    public void enhanceOnce(ServerPlayer player) {
        ItemStack equip = this.getItem(SLOT_EQUIP);
        if (!EnhanceLogic.canEnhance(equip)) return;
        this.litTimer = 40;

        int current = EnhanceLogic.getLevel(equip);
        int target = current + 1;
        if (target > EnhanceLogic.maxLevel()) {
            this.autoTarget = 0;
            if (player != null) {
                player.sendSystemMessage(Component.translatable("dnfenhance.msg.max_level"), true);
            }
            return;
        }

        ItemStack carbon = this.getItem(SLOT_CARBON);
        int cost = EnhanceLogic.carbonCost(target);
        if (!EnhanceLogic.isCarbon(carbon) || carbon.getCount() < cost) {
            if (player != null) {
                player.sendSystemMessage(Component.translatable("dnfenhance.msg.not_enough_carbon", cost), true);
            }
            return;
        }

        boolean advanced = EnhanceLogic.isAdvancedCarbon(carbon);
        int pityMinLevel = EnhanceConfig.PITY_MIN_LEVEL.get();
        boolean pityApplies = this.pityReady && target >= pityMinLevel;
        double rate = EnhanceLogic.successRate(target) + (advanced ? EnhanceConfig.ADVANCED_BONUS.get() : 0.0)
                + (pityApplies ? EnhanceConfig.FAILURE_BONUS.get() : 0.0);
        ServerPlayer luckHolder = player;
        if (luckHolder == null && this.autoOwner != null && this.level != null && this.level.getServer() != null) {
            luckHolder = this.level.getServer().getPlayerList().getPlayer(this.autoOwner);
        }
        if (luckHolder != null && luckHolder.hasEffect(MobEffects.LUCK)) {
            rate += EnhanceConfig.LUCK_BONUS.get();
        }
        rate = Math.max(0.0, Math.min(1.0, rate));

        Level level = this.level;
        BlockPos pos = this.worldPosition;

        KaiLiPigHelper.NearbyAura nearby = KaiLiPigHelper.scanAura(level, pos);
        EnhanceLogic.AuraResult aura = EnhanceLogic.aura(nearby.variant(), nearby.count());
        rate = aura.mustFail() ? 0.0 : EnhanceLogic.applyAura(rate, aura.count());

        carbon.shrink(cost);

        boolean success = (player != null ? player.getRandom() : level.getRandom()).nextDouble() < rate;
        if (pityApplies) {
            this.pityReady = false;
        }
        if (player != null) {
            this.autoCompleted = false;
        }

        boolean summoned = maybeSummonKaiLi(level, pos, player);

        if (success) {
            this.playOutcomeAnim(OUTCOME_SUCCESS);
            if (!summoned) {
                this.kaiLiLuck = Math.min(1.0, this.kaiLiLuck + EnhanceConfig.PIG_LUCK_PER_SUCCESS.get());
            }
            EnhanceLogic.applyLevel(equip, target);
            level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.PLAYERS, 1.0f, 1.1f);
            level.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.7f, 1.6f);
            if (level instanceof ServerLevel serverLevel) {
                serverLevel.sendParticles(ParticleTypes.HAPPY_VILLAGER,
                        pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 20, 0.4, 0.6, 0.4, 0.02);
                serverLevel.sendParticles(ParticleTypes.END_ROD,
                        pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 12, 0.3, 0.5, 0.3, 0.05);
            }
            if (player != null) {
                player.sendSystemMessage(
                        Component.translatable("dnfenhance.msg.success", target).withStyle(ChatFormatting.GREEN), false);
            }
        } else if (aura.resetToZero()) {
                this.playOutcomeAnim(OUTCOME_FAILURE);
                EnhanceLogic.applyLevel(equip, 0);
                this.autoTarget = 0;
                level.playSound(null, pos, SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 1.0f, 0.6f);
                if (level instanceof ServerLevel serverLevel) {
                    serverLevel.sendParticles(ParticleTypes.SMOKE,
                            pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 15, 0.3, 0.4, 0.3, 0.02);
                }
                if (player != null) {
                    player.sendSystemMessage(
                            Component.translatable("dnfenhance.msg.fail_reset").withStyle(ChatFormatting.DARK_RED), false);
                }
            } else {
            this.playOutcomeAnim(OUTCOME_FAILURE);
            switch (EnhanceLogic.penaltyType(target)) {
                case DESTROY -> {
                    ItemStack protect = this.getItem(SLOT_PROTECT);
                    if (EnhanceLogic.isProtectionCharm(protect)) {
                        if (EnhanceConfig.PROTECTION_CONSUME.get()) {
                            protect.shrink(1);
                        }
                        level.playSound(null, pos, SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 1.0f, 1.0f);
                        if (level instanceof ServerLevel serverLevel) {
                            serverLevel.sendParticles(ParticleTypes.TOTEM_OF_UNDYING,
                                    pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 40, 0.5, 0.6, 0.5, 0.05);
                            serverLevel.sendParticles(ParticleTypes.END_ROD,
                                    pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 10, 0.4, 0.5, 0.4, 0.03);
                        }
                        if (player != null) {
                            player.sendSystemMessage(
                                    Component.translatable("dnfenhance.msg.protected").withStyle(ChatFormatting.AQUA), false);
                        }
                    } else {
                        this.setItem(SLOT_EQUIP, net.minecraft.world.item.ItemStack.EMPTY);
                        this.autoTarget = 0;
                        level.playSound(null, pos, SoundEvents.ITEM_BREAK.value(), SoundSource.PLAYERS, 1.0f, 0.8f);
                        level.playSound(null, pos, SoundEvents.ANVIL_BREAK, SoundSource.PLAYERS, 1.0f, 0.9f);
                        if (level instanceof ServerLevel serverLevel) {
                            serverLevel.sendParticles(ParticleTypes.LARGE_SMOKE,
                                    pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 30, 0.4, 0.5, 0.4, 0.02);
                        }
                        if (player != null) {
                            player.sendSystemMessage(
                                    Component.translatable("dnfenhance.msg.destroy").withStyle(ChatFormatting.RED), false);
                        }
                    }
                }
                case DOWNGRADE -> {
                    int newLevel = Math.max(0, current - EnhanceLogic.penaltyDowngrade(target));
                    EnhanceLogic.applyLevel(equip, newLevel);
                    level.playSound(null, pos, SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 1.0f, 0.6f);
                    if (level instanceof ServerLevel serverLevel) {
                        serverLevel.sendParticles(ParticleTypes.SMOKE,
                                pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 15, 0.3, 0.4, 0.3, 0.02);
                    }
                    if (player != null) {
                        player.sendSystemMessage(
                                Component.translatable("dnfenhance.msg.fail_down", newLevel).withStyle(ChatFormatting.RED), false);
                    }
                }
                default -> {
                    level.playSound(null, pos, SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.6f, 1.2f);
                    if (player != null) {
                        player.sendSystemMessage(
                                Component.translatable("dnfenhance.msg.fail_safe").withStyle(ChatFormatting.YELLOW), false);
                    }
                }
            }
        }

        if (!success && !pityApplies && !aura.mustFail() && target >= pityMinLevel) {
            this.pityReady = true;
        }

        this.setChanged();
    }

    private boolean maybeSummonKaiLi(Level level, BlockPos pos, ServerPlayer player) {
        if (!(level instanceof ServerLevel serverLevel)) return false;
        if (!EnhanceConfig.PIG_ENABLED.get()) return false;
        if (KaiLiPigHelper.atCapacity(serverLevel, pos)) return false;

        double luck = Math.max(0.0, Math.min(1.0, this.kaiLiLuck));
        double roll = serverLevel.getRandom().nextDouble();
        KaiLiPigHelper.KaiLiVariant variant;
        if (roll < EnhanceConfig.PIG_MASTER_CHANCE.get() + luck) {
            variant = KaiLiPigHelper.KaiLiVariant.MASTER;
        } else if (roll < EnhanceConfig.PIG_BLACKENED_CHANCE.get() + luck) {
            variant = KaiLiPigHelper.KaiLiVariant.BLACKENED;
        } else if (roll < EnhanceConfig.PIG_SUMMON_CHANCE.get() + luck) {
            variant = KaiLiPigHelper.KaiLiVariant.NORMAL;
        } else {
            return false;
        }

        var pig = KaiLiPigHelper.summon(serverLevel, pos, variant);
        if (pig == null) return false;
        this.kaiLiLuck = 0.0;

        serverLevel.playSound(null, pos, SoundEvents.PIG_AMBIENT_BABY.value(), SoundSource.PLAYERS, 1.0f, 0.7f);
        serverLevel.sendParticles(ParticleTypes.CRIT,
                pig.getX(), pig.getY() + 0.6, pig.getZ(), 25, 0.4, 0.4, 0.4, 0.08);
        if (variant == KaiLiPigHelper.KaiLiVariant.BLACKENED
                || variant == KaiLiPigHelper.KaiLiVariant.MASTER) {
            net.minecraft.network.chat.MutableComponent broadcast = Component.translatable(variant
                    == KaiLiPigHelper.KaiLiVariant.BLACKENED
                    ? "dnfenhance.msg.kai_li_blackened_summoned"
                    : "dnfenhance.msg.kai_li_master_summoned").withStyle(ChatFormatting.LIGHT_PURPLE);
            for (ServerPlayer recipient : serverLevel.players()) {
                recipient.sendSystemMessage(broadcast, false);
            }
        } else if (player != null) {
            player.sendSystemMessage(Component.translatable("dnfenhance.msg.kai_li_summoned")
                    .withStyle(ChatFormatting.LIGHT_PURPLE), false);
        }
        return true;
    }

    /** 结果判定的那一刻立即停止当前动画，直接切换到成功/失败动画。 */
    private void playOutcomeAnim(int outcome) {
        this.animPhase = outcome == OUTCOME_SUCCESS ? ANIM_SUCCESS : ANIM_FAILURE;
        this.phaseTicks = outcome == OUTCOME_SUCCESS ? 26 : 27;
        this.pendingOutcome = OUTCOME_NONE;
        this.setChanged();
    }

    private void tickAnimation(boolean holdEnhancing) {
        if (this.animPhase == ANIM_ENHANCING) {
            if (holdEnhancing) {
                this.phaseTicks = 20;
                return;
            }
            if (this.phaseTicks > 0) this.phaseTicks--;
            if (this.phaseTicks <= 0) {
                this.animPhase = ANIM_IDLE;
                this.phaseTicks = 0;
                this.setChanged();
            }
        } else if (this.animPhase == ANIM_SUCCESS || this.animPhase == ANIM_FAILURE) {
            if (--this.phaseTicks <= 0) {
                this.animPhase = ANIM_IDLE;
                this.phaseTicks = 0;
                this.setChanged();
            }
        }
    }

    /** 客户端渲染判定：动画期间或红石点亮（LIT）时点亮灯窗、旋转齿轮。 */
    public boolean isLitVisual() {
        if (this.animPhase != ANIM_IDLE) return true;
        BlockState state = this.getBlockState();
        return state.hasProperty(EnhancementFurnaceBlock.LIT) && state.getValue(EnhancementFurnaceBlock.LIT);
    }

    public int getAnimPhase() {
        return this.animPhase;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>("main", 2, this::animationState));
    }

    private PlayState animationState(AnimationTest<EnhancementFurnaceBlockEntity> state) {
        EnhancementFurnaceBlockEntity be = state.animatable();
        switch (be.animPhase) {
            case ANIM_SUCCESS:
                return state.setAndContinue(RAW_SUCCESS);
            case ANIM_FAILURE:
                return state.setAndContinue(RAW_FAILURE);
            case ANIM_ENHANCING:
                return state.setAndContinue(RAW_ENHANCING);
            default:
                return be.isLitVisual() ? state.setAndContinue(RAW_ENHANCING) : state.setAndContinue(RAW_IDLE);
        }
    }

    private void updateLit() {
        if (this.litTimer > 0) this.litTimer--;
        if (this.level == null) return;
        BlockState current = this.getBlockState();
        boolean lit = this.litTimer > 0;
        if (current.hasProperty(EnhancementFurnaceBlock.LIT)
                && current.getValue(EnhancementFurnaceBlock.LIT) != lit) {
            this.level.setBlockAndUpdate(this.worldPosition, current.setValue(EnhancementFurnaceBlock.LIT, lit));
        }
    }

    public int getAutoTarget() {
        return this.autoTarget;
    }

    public int getAuraCount() {
        return this.auraCount;
    }

    public int getAuraVariant() {
        return this.auraVariant;
    }

    public void setAutoTarget(int target) {
        this.autoTarget = Math.max(0, target);
        if (this.autoTarget > 0) {
            this.autoCompleted = false;
        }
        this.setChanged();
    }

    public void setAutoOwner(UUID owner) {
        this.autoOwner = owner;
        this.setChanged();
    }

    public boolean isAutoCompleted() {
        return this.autoCompleted;
    }

    public boolean hasPityBonus() {
        return this.pityReady;
    }

    @Override
    public int getContainerSize() {
        return this.items.size();
    }

    @Override
    public boolean isEmpty() {
        for (ItemStack stack : this.items) {
            if (!stack.isEmpty()) return false;
        }
        return true;
    }

    @Override
    public ItemStack getItem(int slot) {
        return slot >= 0 && slot < this.items.size() ? this.items.get(slot) : ItemStack.EMPTY;
    }

    @Override
    public ItemStack removeItem(int slot, int amount) {
        ItemStack result = ContainerHelper.removeItem(this.items, slot, amount);
        if (!result.isEmpty()) {
            this.setChanged();
        }
        return result;
    }

    @Override
    public ItemStack removeItemNoUpdate(int slot) {
        return ContainerHelper.takeItem(this.items, slot);
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        this.items.set(slot, stack);
        if (stack.getCount() > this.getMaxStackSize()) {
            stack.setCount(this.getMaxStackSize());
        }
        if (slot == SLOT_EQUIP) {
            this.autoCompleted = false;
        }
        this.setChanged();
    }

    @Override
    public void setChanged() {
        super.setChanged();
        if (this.level != null && !this.level.isClientSide()) {
            this.level.sendBlockUpdated(this.worldPosition, this.getBlockState(), this.getBlockState(), 2);
        }
    }

    @Override
    public boolean stillValid(Player player) {
        return this.level != null && this.level.getBlockEntity(this.worldPosition) == this
                && player.distanceToSqr(this.worldPosition.getX() + 0.5, this.worldPosition.getY() + 0.5,
                        this.worldPosition.getZ() + 0.5) <= 64.0;
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return switch (slot) {
            case SLOT_CARBON -> EnhanceLogic.isCarbon(stack);
            case SLOT_EQUIP -> EnhanceLogic.canEnhance(stack);
            case SLOT_PROTECT -> EnhanceLogic.isProtectionCharm(stack);
            default -> false;
        };
    }

    @Override
    public int[] getSlotsForFace(Direction face) {
        if (face == Direction.DOWN) {
            return new int[]{SLOT_EQUIP};
        }
        if (face == Direction.UP) {
            return new int[]{SLOT_EQUIP};
        }
        BlockState state = this.getBlockState();
        if (!(state.getBlock() instanceof EnhancementFurnaceBlock)) {
            return new int[0];
        }
        Direction facing = state.getValue(EnhancementFurnaceBlock.FACING);
        if (face == facing.getClockWise()) {
            return new int[]{SLOT_CARBON};
        }
        if (face == facing.getCounterClockWise()) {
            return new int[]{SLOT_PROTECT};
        }
        return new int[0];
    }

    @Override
    public boolean canPlaceItemThroughFace(int slot, ItemStack stack, Direction face) {
        if (face == Direction.DOWN) return false;
        return this.canPlaceItem(slot, stack) && this.getSlotsForFace(face) != null
                && contains(this.getSlotsForFace(face), slot);
    }

    @Override
    public boolean canTakeItemThroughFace(int slot, ItemStack stack, Direction face) {
        return face == Direction.DOWN && slot == SLOT_EQUIP && this.autoCompleted
                && !stack.isEmpty() && EnhanceLogic.getLevel(stack) > 0;
    }

    private static boolean contains(int[] slots, int slot) {
        for (int s : slots) {
            if (s == slot) return true;
        }
        return false;
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        ContainerHelper.saveAllItems(output, this.items);
        output.putInt("AutoTarget", this.autoTarget);
        output.putBoolean("AutoCompleted", this.autoCompleted);
        if (this.autoOwner != null) {
            output.putLong("AutoOwnerMost", this.autoOwner.getMostSignificantBits());
            output.putLong("AutoOwnerLeast", this.autoOwner.getLeastSignificantBits());
        }
        output.putDouble("KaiLiLuck", this.kaiLiLuck);
        output.putBoolean("PityReady", this.pityReady);
        output.putInt("AnimPhase", this.animPhase);
        output.putInt("PhaseTicks", this.phaseTicks);
        output.putInt("PendingOutcome", this.pendingOutcome);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.items = NonNullList.withSize(this.getContainerSize(), ItemStack.EMPTY);
        ContainerHelper.loadAllItems(input, this.items);
        this.autoTarget = input.getIntOr("AutoTarget", 0);
        this.autoCompleted = input.getBooleanOr("AutoCompleted", false);
        long ownerMost = input.getLongOr("AutoOwnerMost", 0L);
        long ownerLeast = input.getLongOr("AutoOwnerLeast", 0L);
        this.autoOwner = (ownerMost != 0L || ownerLeast != 0L) ? new UUID(ownerMost, ownerLeast) : null;
        this.kaiLiLuck = Math.max(0.0, Math.min(1.0, input.getDoubleOr("KaiLiLuck", 0.0)));
        this.pityReady = input.getBooleanOr("PityReady", false);
        this.animPhase = Math.max(0, Math.min(3, input.getIntOr("AnimPhase", 0)));
        this.phaseTicks = Math.max(0, input.getIntOr("PhaseTicks", 0));
        this.pendingOutcome = input.getIntOr("PendingOutcome", 0);
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable("container.dnfenhance.enhancement_furnace");
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return this.items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> items) {
        this.items = items;
    }

    @Override
    public net.minecraft.world.inventory.AbstractContainerMenu createMenu(int containerId,
            net.minecraft.world.entity.player.Inventory inventory) {
        return new com.xulai.dnfenhance.menu.EnhancementMenu(containerId, inventory, this, this.worldPosition);
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return this.saveWithoutMetadata(registries);
    }
}
