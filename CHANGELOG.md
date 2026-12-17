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

