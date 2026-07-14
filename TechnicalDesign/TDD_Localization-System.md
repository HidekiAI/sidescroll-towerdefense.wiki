All user-facing text in SSTD — config tooltips, help screens, hover-text, UI labels, skill tree nodes, character names, item names, enemy names, dialogue, and tutorial hints — is served from a single shared **`localization`** table in `gm_config.db`. This is the same database that holds the [GM Config](TDD_GM-Config), making the entire game localizable from one file.

## Schema

```sql
CREATE TABLE localization (
    id TEXT PRIMARY KEY,        -- dot-path key, e.g. 'inventory.startingSlots.desc'
    en TEXT NOT NULL,            -- English (fallback language)
    jp TEXT NOT NULL,            -- Japanese
    fr TEXT DEFAULT NULL,        -- French
    ko TEXT DEFAULT NULL,        -- Korean
    zh TEXT DEFAULT NULL         -- Chinese
    -- New languages added as additional columns
);
```

### ID Naming Convention

The `id` column uses a hierarchical dot-path that mirrors the feature it describes:

| Category | id pattern | Example |
|---|---|---|
| Config tooltips | `{table}.{key}.desc` | `inventory.startingSlots.desc` |
| UI labels | `ui.{screen}.{element}` | `ui.pause.resumeGame` |
| Help screen text | `help.{topic}` | `help.kantei.overview` |
| Hover-text | `hover.{context}.{element}` | `hover.skillTree.respecTax` |
| Skill tree nodes | `skill.{char}.{node}.label` | `skill.nia.healingPotency.label` |
| Skill tree descriptions | `skill.{char}.{node}.desc` | `skill.nia.healingPotency.desc` |
| Character names | `char.{name}.displayName` | `char.lila.displayName` |
| Character bios | `char.{name}.bio` | `char.gemama.bio` |
| Item names | `item.{rarity}.{name}` | `item.ssr.fireballCatapult` |
| Item descriptions | `item.{rarity}.{name}.desc` | `item.ssr.fireballCatapult.desc` |
| Enemy names | `enemy.{faction}.{type}` | `enemy.human.knight` |
| Dialogue | `dialogue.{char}.{lineId}` | `dialogue.nia.intro` |
| Tutorial hints | `tutorial.{stage}.{hint}` | `tutorial.westEntrance.buildArcher` |

## Relationship with GM Config

Every config domain table (`inventory`, `exp`, `respec`, etc.) includes a `descriptionID` column that references `localization.id`:

```sql
-- Example: the inventory table references localization for its tooltip
CREATE TABLE inventory (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

A `JOIN` at runtime resolves the description in the player's chosen language:

```sql
SELECT c.key, c.value, l.jp AS description
FROM inventory c
JOIN localization l ON c.descriptionID = l.id;
```

This allows the GM Config screen to render descriptions in the active locale without any additional configuration.

## Language Extensibility

Adding a new language requires no schema changes to any other table. Simply add a column to `localization`:

```sql
ALTER TABLE localization ADD COLUMN es TEXT DEFAULT NULL;  -- Spanish
```

The game client selects the column based on the player's locale setting (startup config or options menu). If the column is `NULL` for a given key, the client falls back to `en`.

### Fallback Chain

```
requested locale column
  ├── NOT NULL → use it
  └── NULL → fall back to en
```

This means a partial translation is valid — untranslated strings simply show in English.

## Usage Across the Game

### GM Config Screen

Each config row reads its label and tooltip from the `localization` table via the `descriptionID` foreign key. The config value itself is never localized (it's a number, boolean, or string constant), only its description.

### Help Screens & Hover-Text

Dedicated help panels (e.g. "What is the Inverted ExP Pool?") and hover-text tooltips on UI elements use the same lookup:

```sql
-- Hover-text for the respec tax display on the skill tree screen
SELECT l.en FROM localization l WHERE l.id = 'hover.skillTree.respecTax';
```

### Dynamic Text

All text that appears in the game world — enemy names above health bars, item tooltips in the Dimensional Item Box, dialogue subtitles, tutorial popups — is resolved through this single table. This means a GM can rewrite dialogue or rebalance flavor text without touching code; it is a data change.

## Example Seed Data

```sql
-- Config tooltips
INSERT INTO localization VALUES
('inventory.startingSlots.desc', 'Base slot count at Level 1', 'レベル1での基本スロット数'),
('respec.taxRate.desc',          'Fraction of SP forfeited on branch dissolution (default 25%)', 'ブランチ破棄時に没収されるSPの割合（デフォルト25％）'),
('exp.buffMaxMultiplier.desc',   'Maximum ExP buff multiplier (e.g. x10)', '経験値バフの最大倍率（例：x10）');

-- UI labels
INSERT INTO localization VALUES
('ui.pause.resumeGame',          'Resume Game', 'ゲームを再開'),
('ui.pause.saveAndQuit',         'Save & Quit', '保存して終了');

-- Help screen text
INSERT INTO localization VALUES
('help.kantei.overview',         'Kantei (Appraisal) lets you inspect the detailed status of your support specialists. Higher Maou level reveals more data.', '鑑定を使用すると、サポートスペシャリストの詳細な状態を確認できます。魔王のレベルが高いほど、より多くのデータが表示されます。');

-- Hover-text
INSERT INTO localization VALUES
('hover.skillTree.respecTax',    'Refunding a branch recovers SP at a tax penalty (default 25%). Stat buffs from reverted nodes are stripped.', 'ブランチを放棄すると、税ペナルティ（デフォルト25％）でSPが返金されます。元に戻したノードのステータスバフは剥奪されます。');

-- Character names
INSERT INTO localization VALUES
('char.lila.displayName',        'Lila', 'リラ'),
('char.lila.bio',                'Forest Architect. Designs structural blueprints and village expansions.', '森の建築家。構造設計図と村の拡張を担当。');

-- Dialogue
INSERT INTO localization VALUES
('dialogue.nia.intro',           'Oh, you''re finally awake. I''ve been experimenting with a new gunpowder formula. Want to see?', 'あら、やっと起きたのね。新しい火薬の配合を実験してたところよ。見てみたい？');
```

## Config

The system is entirely data-driven — no code changes are needed to add a language, update a tooltip, or rewrite a line of dialogue. The `localization` table is read at game boot and cached for the session; changes take effect on next restart (or immediately if the game supports hot-reload of the DB).
