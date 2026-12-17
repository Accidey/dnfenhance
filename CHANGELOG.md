# 更新日志 / Changelog

## 2026-11-13

### 新增 / Added

**中文**

- **怪物装备黑名单**：黑名单内的物品不会发放给怪物，也不会触发怪物自带装备的强化；默认已屏蔽全部钻石与下界合金装备，名单可在配置文件中修改。名单外的物品行为不变，怪物死亡后的装备掉落规则不变。
- **怪物装备白名单**：填写后只有名单内的物品才会被怪物强化或获得，其余物品一律不受强化系统影响。
- 名单支持完整物品 ID 与通配符（例如 `diamond*`、`*:_sword`、`minecraft*`）；两份名单同时填写时过滤整体停用。
- **快速编辑命令**：手持装备使用 `/dnfenhance itemBlacklist add|remove|list` 或 `/dnfenhance itemWhitelist add|remove|list` 即可增删与查看名单，名单条目支持点击复制。
- **怪物装备池扩展**：怪物获得的随机强化装备不再限于原版物品，已安装模组的武器与装备会自动纳入随机范围。
- **猪灵专属规则**：猪灵只会获得金质装备；其自带装备照常参与强化，且不会被替换。
- **强化装备掉落开关**：新增配置项，关闭后敌对生物死亡时不再掉落身上的强化装备；未强化装备与炉岩碳的掉落不受影响。

**English**

- **Mob gear blacklist**: items on the blacklist are never given to mobs and never trigger enhancement on gear mobs already carry; all diamond and netherite gear is blocked by default, and the list can be edited in the config file. Items outside the list behave as before, and gear drop rules on mob death are unchanged.
- **Mob gear whitelist**: once filled, only items on the whitelist can be enhanced or given to mobs; everything else is left untouched by the enhancement system.
- Both lists accept full item IDs and wildcards (e.g. `diamond*`, `*:_sword`, `minecraft*`). If both lists are non-empty, filtering is disabled entirely.
- **Quick-edit commands**: hold the equipment and use `/dnfenhance itemBlacklist add|remove|list` or `/dnfenhance itemWhitelist add|remove|list` to edit or view the lists; list entries can be clicked to copy.
- **Expanded mob gear pool**: random enhanced gear given to mobs is no longer limited to vanilla items - weapons and equipment from installed mods are included in the random pool automatically.
- **Piglin-specific rule**: piglins only receive golden gear; gear they already carry still takes part in enhancement and is never replaced.
- **Enhanced gear drop toggle**: a new config option; when disabled, hostile mobs no longer drop the enhanced gear they carry on death. Unenhanced gear and furnace carbon drops are unaffected.

### 调整 / Changed

**中文**

- 所有 `/dnfenhance` 命令现在都需要 OP 权限。

**English**

- All `/dnfenhance` commands now require OP permission.


## 2026-09-11

### 新增 / Added

**中文**

- **装备强化券**：+10 ～ +15 共六种，一只手拿装备、另一只手拿券，右键即可把装备**一次性直接强化到券面等级**（例如从 +7 直冲 +13）。券无法用材料合成，只能由「凯莉·黑化」与「凯莉·强化大师」掉落。
- 强化券的成功率可在配置中调整，**默认全部为 100%**；失败只消耗券，装备保持原等级，不掉级也不损毁。
- **9 张同等级的强化券可合成 1 张高一级的强化券**（+10 → +11 → … → +15），低阶券不会堆积无用。
- 强化券的名字带与强化装备相同的等级配色与动画（+10 橙色、+11 ～ +13 红色律动、+14 ～ +15 流动彩虹）。
- **凯莉·黑化**被攻击后会反击：朝你投掷点燃的 TNT，并召唤携带强化武器的强化生物。
- 凯莉·黑化 与 凯莉·强化大师 现身时会在聊天栏提醒本维度所有玩家，**自动强化时同样会提示**。
- 凯莉·强化大师与凯莉·黑化死亡会掉落强化券。

**English**

- **Enhancement Tickets**: six tickets, one for each level from +10 to +15. Hold your equipment in one hand and a ticket in the other, then right-click the ticket to enhance the item **straight to the ticket's level in one go** (for example +7 → +13). Tickets cannot be crafted from materials - they only drop from the Darkened Kai'li and the Enhance Master.
- The success rate of each ticket tier is configurable and **defaults to 100%**. A failed attempt only consumes the ticket: the equipment keeps its level - no downgrade, no destruction.
- **9 tickets of the same level can be combined into 1 ticket of the next level** (+10 → +11 → … → +15), so low-tier tickets never pile up uselessly.
- Ticket names use the same level colours and animations as enhanced equipment (+10 orange, +11 – +13 pulsing red, +14 – +15 flowing rainbow).
- **Darkened Kai'li** fights back when attacked: it throws lit TNT at you and summons enhanced mobs carrying enhanced weapons.
- When the Darkened Kai'li or the Enhance Master appears, every player in the dimension is warned in chat - **including while the furnace is auto-enhancing**.
- The Enhance Master and the Darkened Kai'li drop enhancement tickets when killed.

### 调整 / Changed

**中文**

- 凯莉·强化大师的战斗方式重做：被攻击后先用音波把你击退，再朝你被击退的位置投一枚点燃的 TNT，随后召唤强化生物；此后每 5 秒朝附近玩家投一枚 TNT；玩家靠近 2 格以内会被音波击退（10 秒冷却）；它召唤的小队全部死亡 10 秒后会再召唤一批。
- 凯莉投出的 TNT 不会破坏方块，也不会伤到凯莉家族自己。
- 凯莉·黑化 与 凯莉·强化大师 的掉落大幅提升：高级炉岩碳与装备保护石的数量都上调（大师最多可掉到 64 个炉岩碳 / 30 个保护石）。
- 强化券的掉落数量与档次分布可配置：大师默认掉 5 张（偏 +13 ～ +15），黑化默认掉 3 张（偏 +10 ～ +12）。
- 强化券的描述更新：不再标注“仅由凯莉掉落”，改为提示“9 张可合成升级”。
- 凯莉的光环现在也会影响手持强化券的强化：在黑化或大师附近使用券必定失败。

**English**

- The Enhance Master's combat behaviour has been reworked: when attacked it first knocks you back with a sonic boom, then throws lit TNT at the spot you were knocked to, and then summons enhanced mobs. From that moment on it lobs lit TNT at nearby players every 5 seconds; anyone who comes within 2 blocks is knocked back by a sonic boom (10-second cooldown); and after its summoned squad is wiped out it summons a new one 10 seconds later.
- TNT thrown by the Kai'li never breaks blocks and never harms the Kai'li family itself.
- Drops from the Darkened Kai'li and the Enhance Master have been greatly increased: advanced furnace carbon and protection stones now drop in much larger amounts (the Enhance Master can drop up to 64 carbon / 30 protection stones).
- Ticket drop amounts and tier distribution are configurable: the Enhance Master drops 5 by default (biased towards +13 – +15) and the Darkened Kai'li drops 3 (biased towards +10 – +12).
- Ticket descriptions updated: they no longer say "dropped by Kai'li only" and now hint that 9 tickets can be combined into one of the next tier.
- The Kai'li aura now also affects enhancement tickets used by hand: near a Darkened Kai'li or an Enhance Master, using a ticket always fails.

### 修复 / Fixed

**中文**

- 修复「凯莉·黑化」与「凯莉·强化大师」在玩家**没有攻击它们**时也会朝玩家投掷 TNT、使用音波攻击的问题——现在只有你先攻击它们，它们才会反击。
- 修复 26.2 版本上模组无法加载的问题。
- 修复强化券提示里百分号会多显示一个的问题（原先会显示成“100%%”）。
- 补齐配置界面中新增选项的中英文名称，不再显示未翻译的英文键名。

**English**

- Fixed the Darkened Kai'li and the Enhance Master throwing TNT and using sonic attacks on players who had **not attacked them** - they now only fight back after you strike first.
- Fixed the mod failing to load on 26.2.
- Fixed the extra percent sign shown in the enhancement ticket tooltip (it used to display "100%%").
- Added the missing Chinese and English names for the new options in the config screen, which no longer show untranslated key names.

---

## 更早更新 / Earlier

强化时会有概率出现一头命名为“凯莉”的猪，它会捣乱降低强化成功率。

During enhancement, there is a chance that a pig named "Kai'li" will appear; it makes trouble and lowers the enhancement success rate.
