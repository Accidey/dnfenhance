package com.xulai.dnfenhance.registry;

import com.xulai.dnfenhance.DnfEnhanceMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModSounds {
    private ModSounds() {}

    public static final DeferredRegister<SoundEvent> SOUNDS =
            DeferredRegister.create(Registries.SOUND_EVENT, DnfEnhanceMod.MODID);

    public static final DeferredHolder<SoundEvent, SoundEvent> STRENGTHEN_SUCCESS = register("strengthen_success");
    public static final DeferredHolder<SoundEvent, SoundEvent> STRENGTHEN_FAIL = register("strengthen_fail");
    public static final DeferredHolder<SoundEvent, SoundEvent> EQUIP_STRENGTHEN = register("equip_strengthen");

    private static DeferredHolder<SoundEvent, SoundEvent> register(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(
                ResourceLocation.fromNamespaceAndPath(DnfEnhanceMod.MODID, name)));
    }

    public static void register(IEventBus modEventBus) {
        SOUNDS.register(modEventBus);
    }
}
