> This document defines the evolution of the Skill Designer Templating System from initial CLI tools to eventual web-based UI. The system enables designers to add new skills, branches, and dependencies in under 5 minutes through progressively sophisticated interfaces.

---

## Evolution Roadmap

### Phase 1: CLI Templates (Current)
**Goal:** Designers can copy-paste SQL templates with guided modifications
**Tools:** Bash scripts, SQL templates, validation tools
**Time to add new skill:** ~15-30 minutes (with SQL knowledge)

### Phase 2: Interactive CLI (Next)
**Goal:** Designers answer questions, system generates SQL
**Tools:** Interactive CLI scripts with prompts
**Time to add new skill:** ~10 minutes (minimal SQL knowledge)

### Phase 3: TUI (Terminal UI)
**Goal:** Visual tree editing in terminal
**Tools:** curses-based interface, tree visualization
**Time to add new skill:** ~5 minutes (no SQL knowledge)

### Phase 4: Web UI (Future)
**Goal:** Drag-and-drop skill tree builder
**Tools:** Browser-based React/Vue app, real-time validation
**Time to add new skill:** ~2 minutes (intuitive visual editing)

---

## Phase 1: CLI Template System (Current Implementation)

### Architecture

The CLI tools live in the [`dev-tools/build_characters/scripts/`](https://github.com/HidekiAI/sidescroll-towerdefense/tree/trunk/dev-tools/build_characters/scripts) directory of the main source repository:

- [`generate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh) — Main entry point
- [`validate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate.sh) — SQL validation

### Core Workflow

1. **Designer runs**: [`./generate.sh new_character`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh)
2. **System creates**: `output/new_character/` with:
   - `00_setup.sql` - Entity and category setup
   - `01_nodes.sql` - Skill node definitions  
   - `02_prerequisites.sql` - Dependency chains
   - `03_verify.sql` - Validation queries
   - `README.md` - Customization instructions

3. **Designer customizes** the SQL files
4. **Designer validates**: [`./validate.sh output/new_character/*.sql`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate.sh)
5. **Designer applies**: `./apply.sh output/new_character/ game.db`

### Template Language Features

#### 1. Variable Substitution
```sql
-- In template:
INSERT INTO entities (key, name_id, entity_type) VALUES
    ('{{ENTITY_KEY}}', 'entity.{{ENTITY_KEY}}.name', '{{ENTITY_TYPE}}');

-- Generated:
INSERT INTO entities (key, name_id, entity_type) VALUES
    ('time_mage', 'entity.time_mage.name', 'support_staff');
```

#### 2. Conditional Blocks
```sql
{{#if HAS_RANKS}}
INSERT INTO support_ranks (entity_id, rank_key, display_name_id, level_threshold, sort_order)
SELECT 
    (SELECT id FROM entities WHERE key = '{{ENTITY_KEY}}'),
    '{{RANK_KEY}}',
    'rank.{{ENTITY_KEY}}.{{RANK_KEY}}.name',
    {{LEVEL_THRESHOLD}},
    {{SORT_ORDER}}
{{/if}}
```

#### 3. Loops for Multiple Nodes
```sql
{{#each SKILL_NODES}}
INSERT INTO skill_nodes (...) VALUES
    ('{{ENTITY_KEY}}.{{key}}', '{{name}}', {{max_level}}, {{base_cost}}, {{per_level_cost}});
{{/each}}
```

#### 4. Dependency Resolution
```sql
-- Auto-resolves references using natural keys
INSERT INTO skill_node_prerequisites (...) VALUES
    ((SELECT id FROM skill_nodes WHERE node_key = '{{TARGET_NODE}}'),
     '{{PREREQ_TYPE}}',
     {{#if REF_ENTITY}}(SELECT id FROM entities WHERE key = '{{REF_ENTITY}}'){{else}}NULL{{/if}},
     {{#if REF_NODE}}(SELECT id FROM skill_nodes WHERE node_key = '{{REF_NODE}}'){{else}}NULL{{/if}},
     {{REQ_VALUE}});
```

### Validation Pipeline

```bash
# Three-stage validation
./validate_syntax.sh *.sql              # SQL syntax
./validate_references.sh *.sql game.db  # Foreign key references  
./validate_cycles.sh *.sql game.db      # Circular dependencies
```

### Example: Time Mage Generation

```bash
# Generate template
scripts/generate.sh time_mage --category time_magic --branches 3

# Output structure
Created: time_mage/
├── 00_setup.sql           # Entity: time_mage, Category: time_magic
├── 01_nodes.sql           # 3 branches with A/B/C nodes
├── 02_prerequisites.sql   # Branch progression chains
├── 03_verify.sql          # Validation queries
└── README.md              # "Next: customize costs and descriptions"
```

---

## Phase 2: Interactive CLI

### Question-Driven Interface

```
$ ./designer interactive

🎮 Skill Tree Designer - Interactive Mode
=========================================

1. What's the name of your new character? 
   > time_mage

2. What category do they specialize in?
   Available: [blacksmithing, alchemy, architecture, clockwork_engineering, fairy_magic, maid_operations]
   > time_magic (new)

3. How many skill branches? (1-4)
   > 3

4. Branch 1: Foundation skill name?
   > time_dilation

5. Max level for time_dilation? (1-10)
   > 5

6. SP cost formula? 
   Options: [3+1/lv, 4+2/lv, 5+3/lv, Custom]
   > 4+2/lv

7. Branch 1 → Intermediate skill name?
   > temporal_stasis

[... continues through all branches ...]

✅ Generating SQL...
📊 Summary:
- Entity: time_mage (support_staff)
- Category: time_magic (new)
- Nodes: a1, b1, c1, a2, b2, c2, a3, b3, c3 (9 total)
- Total SP if maxed: 85 SP
- Cross-entity dependencies: 0 (add with --dependencies)

📁 Output: time_mage_v1/
🚀 Next: Customize descriptions in localization files
```

### Features

1. **Contextual Help**: Each question shows examples from existing characters
2. **Input Validation**: Rejects invalid node keys, duplicate names
3. **Cost Suggestions**: Recommends SP costs based on similar existing skills
4. **Preview**: Shows generated tree structure before writing files
5. **Undo/Redo**: Can go back to previous questions

### Configuration Files

```yaml
# designer_config.yaml
defaults:
  max_levels:
    foundation: 5
    intermediate: 3  
    advanced: 1
  sp_costs:
    foundation: "3+1/lv"
    intermediate: "4+2/lv"
    advanced: "8 flat"
  sort_order_ranges:
    a_nodes: [10, 19]
    b_nodes: [20, 29]
    c_nodes: [30, 39]
    
validations:
  node_key_pattern: "^[a-z_]+\\.[a-z_]+$"
  max_name_length: 60  localization_prefix: "skill.{entity}.{node}"
  
templates:
  entity_setup: "templates/entity_setup.sql.j2"
  skill_node: "templates/skill_node.sql.j2"
  prerequisite: "templates/prerequisite.sql.j2"
```

### Smart Defaults Engine

```rust
fn suggest_sp_cost(node_type: &str, similarity_to_existing: Option<&[SkillNode]>) -> SpCost {
    let base_costs = HashMap::from([
        ("foundation",   SpCost { base: 3, per_level: 1 }),
        ("intermediate", SpCost { base: 4, per_level: 2 }),
        ("advanced",     SpCost { base: 8, per_level: 0 }),
        ("master",       SpCost { base: 12, per_level: 0 }),
    ]);

    if let Some(similar) = similarity_to_existing {
        let similar_skills = find_similar_skills(node_type);
        if !similar_skills.is_empty() {
            return weighted_average(&similar_skills);
        }
    }

    *base_costs.get(node_type).unwrap_or(&SpCost { base: 3, per_level: 1 })
}
```

---

## Phase 3: TUI (Terminal UI)

### Interface Design

```
┌─────────────────────────────────────────────────────┐
│  Skill Tree Designer - time_mage                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────┐  ┌─────┐  ┌─────┐                         │
│  │  A1 │  │  A2 │  │  A3 │  Foundation Skills      │
│  └──┬──┘  └──┬──┘  └──┬──┘  [time_dilation]        │
│     │        │        │      3+1/lv SP (max: Lv5)   │
│  ┌──▼──┐  ┌──▼──┐  ┌──▼──┐                         │
│  │  B1 │  │  B2 │  │  B3 │  Intermediate Skills    │
│  └──┬──┘  └──┬──┘  └──┬──┘  [temporal_stasis]      │
│     │        │        │      4+2/lv SP (max: Lv3)   │
│  ┌──▼──┐  ┌──▼──┐  ┌──▼──┐                         │
│  │  C1 │  │  C2 │  │  C3 │  Advanced Skills        │
│  └─────┘  └─────┘  └─────┘  [time_lock]            │
│                           8 SP (one-time)          │
│                                                     │
├─────────────────────────────────────────────────────┤
│ [A]dd Node  [E]dit  [D]elete  [L]ink  [V]alidate   │
│ [P]review  [S]ave  [Q]uit                         │
└─────────────────────────────────────────────────────┘
```

### Key Features

1. **Visual Tree Editing**: Navigate with arrow keys, edit nodes in-place
2. **Real-time Validation**: Syntax errors highlighted immediately
3. **Drag-and-Drop Prerequisites**: Visually link nodes to create dependencies
4. **Multiple Views**: Tree, list, or detail views of skills
5. **Bulk Operations**: Copy-paste entire branches, mass edit SP costs
6. **Search and Filter**: Find similar existing skills across all characters

### Navigation

- **Arrow Keys**: Move between nodes
- **Enter**: Edit selected node
- **Tab**: Switch between tree view and detail panel
- **Ctrl+L**: Create link between nodes
- **Ctrl+D**: Delete node (with confirmation)
- **Ctrl+C**: Copy branch structure

### Edit Dialog

```
┌─────────────────────────────────────┐
│ Edit: time_mage.temporal_stasis     │
├─────────────────────────────────────┤
│ Name:      temporal_stasis          │
│ Max Level: ▒ 3 ▒ (1-10)             │
│ SP Cost:   ▒ 4+2/lv ▒               │
│            ▒ 5+3/lv ▒               │
│            ▒ Custom... ▒            │
│                                     │
│ Prerequisites:                      │
│ ☑ time_mage.time_dilation (Lv3)     │
│ ☐ nia.powder_base (Lv2)             │
│ ☐ Add Dependency...                 │
│                                     │
│ [OK]  [Cancel]  [Advanced>>]        │
└─────────────────────────────────────┘
```

### Advanced Features

1. **Template Library**: Save and reuse branch patterns
2. **Balance Calculator**: Predict total SP costs and progression pacing
3. **Comparison View**: Side-by-side with existing characters
4. **Import/Export**: JSON/YAML for version control
5. **Collaboration Mode**: Multiple designers on same tree

---

## Phase 4: Web UI

### Architecture

```
frontend/ (React/Vue)
├── components/
│   ├── SkillTree.vue      # Main tree visualization
│   ├── NodeEditor.vue     # Node property editor
│   ├── DependencyGraph.vue # Graph view of dependencies
│   └── ValidationPanel.vue # Real-time error display
├── stores/
│   └── skillStore.js      # Centralized state management
└── services/
    ├── api.js             # Backend communication
    └── validation.js      # Client-side validation

backend/ (Rust/TypeScript)
├── api/
│   ├── generate.rs        # SQL generation
│   ├── validate.rs        # Validation engine
│   └── export.rs          # Export to SQLite
├── database/
│   └── schema.rs          # Database interface
└── templates/
    └── jinja_templates/   # SQL template rendering
```

### User Experience

1. **Zero Installation**: Access via browser
2. **Real-time Collaboration**: Multiple designers, live updates
3. **Visual Feedback**: Drag nodes, see connections snap
4. **Rich Editing**: WYSIWYG with instant preview
5. **Version History**: Git-like commit history of changes
6. **Export Options**: SQL, JSON, YAML, PDF documentation

### Key Workflows

#### 1. Quick Start
```javascript
// One-click template
const quickTemplates = {
  '3-branch': { branches: 3, nodesPerBranch: [1, 1, 1] },
  'deep-tree': { branches: 1, nodesPerBranch: [1, 2, Sheet] },
  'wide-tree': { branches: 4, nodesPerBranch: [1, 1, 0] }
};
```

#### 2. Smart Suggestions
```javascript
// AI-assisted suggestions
const suggestions = await aiSuggest({
  entityType: 'support_staff',
  category: 'time_magic',
  similarTo: ['nia', 'bunnira'],
  balanceTarget: 'medium' // low/medium/high complexity
});
```

#### 3. Real-time Validation
```javascript
// Validate on every change
useEffect(() => {
  const errors = validateSkillTree(treeState);
  setValidationErrors(errors);
}, [treeState]);

// Highlight issues in UI
<div className={`skill-node ${hasErrors ? 'error' : ''}`}>
```

#### 4. Export Pipeline
```javascript
// Generate complete package
const exportPackage = {
  sql: generateSQL(treeState),
  localization: generateLocalization(treeState),
  icons: requestIcons(treeState), // Auto-generates ticket for art team
  documentation: generateDocumentation(treeState),
  tests: generateTestQueries(treeState)
};
```

### Advanced Features

1. **Balance Simulation**: Predict gameplay impact of new skills
2. **A/B Testing**: Create variations, compare statistical impact
3. **Player Analytics Integration**: See how similar skills perform
4. **Localization Workflow**: Integrated with translation system
5. **Art Pipeline**: Auto-generates icon requests for art team
6. **Deployment Pipeline**: One-click deploy to test servers

---

## Implementation Timeline

### Milestone 1: CLI Foundation (Week 1-2)
- [ ] Template generation scripts
- [ ] Basic validation
- [ ] Documentation
- **Deliverable**: Designers can generate SQL templates in 15 minutes

### Milestone 2: Interactive CLI (Week 3-4)
- [ ] Question-driven interface
- [ ] Smart defaults
- [ ] Enhanced validation
- **Deliverable**: Designers can generate SQL in 10 minutes with guidance

### Milestone 3: TUI Prototype (Week 5-8)
- [ ] Terminal UI framework
- [ ] Visual tree editing
- [ ] Real-time validation
- **Deliverable**: Designers can create skills in 5 minutes visually

### Milestone 4: Web UI MVP (Week 9-12)
- [ ] Basic React frontend
- [ ] Rust/TS backend
- [ ] SQL generation API
- **Deliverable**: Team can collaborate on skill design via browser

### Milestone 5: Production Web UI (Week 13-16)
- [ ] Advanced features
- [ ] Integration with existing tools
- [ ] Performance optimization
- **Deliverable**: Complete skill design platform, 2-minute skill creation

---

## Integration Points

### 1. Database Integration
```rust
// Live database connection for validation
struct DatabaseValidator {
    conn: SqliteConnection,
    cache: SkillCache
}

impl DatabaseValidator {
    fn validate_references(&self, tree: &SkillTree) -> Vec<ValidationError> {
        // Check all referenced entities/nodes exist
    }
    
    fn detect_cycles(&self, tree: &SkillTree) -> Vec<CycleError> {
        // Graph algorithm for circular dependencies
    }
}
```

### 2. Localization System
```javascript
// Auto-generate localization keys
function generateLocalizationKeys(tree) {
    return {
        [`entity.${tree.entity}.name`]: tree.displayName,
        ...tree.nodes.flatMap(node => ({
            [`skill.${tree.entity}.${node.key}.name`]: node.displayName,
            [`skill.${tree.entity}.${node.key}.desc`]: node.description
        }))
    };
}
```

### 3. GM Config Integration
```yaml
# Auto-extract configurable parameters
extracted_configs:
  sp_per_level: { default: 3, min: 1, max: 10 }
  respec_tax_rate: { default: 0.25, min: 0, max: 0.5 }
  
# Becomes GM Config entries
INSERT INTO sp (key, value, default_value, description_id) VALUES
    ('sp_per_level', '3', '3', 'sp.sp_per_level.desc');
```

### 4. Testing Framework
```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_time_mage_skills() {
        // Verify entity exists
        assert!(entity_exists("time_mage"));

        // Verify all prerequisites resolvable
        for node in get_skill_nodes("time_mage") {
            assert!(prerequisites_resolvable(&node));
        }

        // Verify no circular dependencies
        assert!(!has_circular_dependencies("time_mage"));

        // Verify cost calculations
        assert!(calculate_total_sp("time_mage") <= 200); // Balance constraint
    }
}
```

---

## Success Metrics

### Quantitative
- **Time to create new skill tree**: 15min → 10min → 5min → 2min
- **Error rate**: SQL errors reduced by 90%
- **Adoption**: 100% of designers using tool within 1 month
- **Collaboration**: Multiple designers working simultaneously

### Qualitative
- **Designer satisfaction**: "This makes my job easier"
- **Code quality**: Generated SQL follows best practices
- **Maintainability**: Easy to update tool as game evolves
- **Learning curve**: New designers productive in 1 hour

---

## Risk Mitigation

### Technical Risks
1. **SQL injection**: Use parameterized queries, never string concatenation
2. **Performance**: Cache database queries, lazy validation
3. **Complexity**: Start simple, add features incrementally

### Adoption Risks  
1. **Resistance to change**: Involve designers in development
2. **Learning curve**: Comprehensive documentation, video tutorials
3. **Tool fatigue**: Integrate with existing workflows

### Game Balance Risks
1. **Overpowered skills**: Validation rules based on existing balance
2. **Progression pacing**: SP cost calculators based on game data
3. **Dependency complexity**: Limit cross-entity dependencies

---

## Conclusion

The Skill Designer Templating System transforms skill creation from a manual SQL editing task to a streamlined visual design process. By evolving through CLI → TUI → Web UI phases, we ensure:

1. **Immediate utility** with simple templates
2. **Gradual sophistication** as needs grow  
3. **Maximum accessibility** for all skill levels
4. **Seamless integration** with existing systems

The end goal: any designer, regardless of SQL knowledge, can create balanced, validated skill trees in under 5 minutes.

---

## Next Steps

1. **Implement Phase 1 CLI tools** (this week)
2. **Gather designer feedback** on workflow pain points
3. **Prioritize Phase 2 features** based on feedback
4. **Begin TUI prototyping** once CLI adoption validated

Start with: [`scripts/generate.sh --help`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh)