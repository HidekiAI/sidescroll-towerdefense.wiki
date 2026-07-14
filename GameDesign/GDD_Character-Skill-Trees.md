> This page defines every skill tree in SSTD — all branches, nodes, costs, level caps, prerequisites, and cross-entity gates for every support character and the Maou. See [GDD_Skill-Trees](GDD_Skill-Trees) for the general system rules (unlocking mechanics, SP system, respec tax, visual states).
>
> Each tree below is presented as a **hierarchical overview** showing the branch structure, followed by a **cost matrix** with all numbers for reference. Cross-entity gates are marked with `→ [entity] [node]`.

---

## Node Format

| Notation | Meaning |
|---|---|
| `3+1/lv` | 3 SP base, +1 SP per additional level. Lv3 total = 3+1+1 = 5 SP |
| `2 maseki/lv` | Each level consumes 2 maseki from the shared pool |
| `→ Gemama Fire Handling Lv3` | Cross-entity prerequisite |
| `[Tier 3]` | Requires Maou ascension tier 3 |
| `[Master Blacksmith]` | Requires that support rank |

---

## 1. Nia — Human Alchemist / Chemist

### Tree Overview

```
Root: Basic Alchemy Extraction (Free)
│
├─ Branch 1: Potions (Healing & Restoration)
│  ├─ A: Healing Potency [3+1/lv SP]
│  │  └─ B: Splash Rejuvenation [5+2/lv SP] ── Heal Lv3
│  │     ├─ B1: Lingering Gas [2+1/lv SP, 2 maseki/lv] ── Splash Lv2
│  │     └─ C: Mass Production [8 SP] ── Heal Lv5 → Gemama Anvil Temper Lv1
│  │
├─ Branch 2: Powders (Explosives & Offense)
│  ├─ A: Black Powder Base [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Powder Amplification [5+2/lv SP, 2 maseki/lv] ── Powder Lv3
│  │     └─ C: Fireball Cluster [5+3/lv SP, 3 maseki/lv] ── Amplification Lv2 → Gemama Fire Handling Lv3
│  │        └─ D: Catalyst Research [8 SP, 5 maseki] ── Fireball Lv2 [Tier 3]
│  │
├─ Branch 3: Toxins (Poison & Chemical Warfare)
│  ├─ A: Basic Toxin Refinement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Poison Smoke [4+2/lv SP, 2 maseki/lv] ── Toxin Lv3
│  │     └─ C: Neurotoxin Concentrate [6+3/lv SP, 3 maseki/lv] ── Smoke Lv3
│  │        └─ D: Chemical Cascade [10 SP, 8 maseki] ── Neurotoxin Lv2 → Bunnira Lightning Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Healing Potency | 5 | 3+1/lv | — | Root |
| Splash Rejuvenation | 3 | 5+2/lv | — | Healing Potency Lv3 |
| Lingering Gas | 3 | 2+1/lv | 2/lv | Splash Rejuvenation Lv2 |
| Mass Production | 1 | 8 | — | Healing Potency Lv5, → Gemama Anvil Temper Lv1 |
| Black Powder Base | 5 | 3+1/lv | 1/lv | Root |
| Powder Amplification | 3 | 5+2/lv | 2/lv | Black Powder Base Lv3 |
| Fireball Cluster | 3 | 5+3/lv | 3/lv | Powder Amplification Lv2, → Gemama Fire Handling Lv3 |
| Catalyst Research | 1 | 8 | 5 | Fireball Cluster Lv2, [Tier 3] |
| Basic Toxin Refinement | 5 | 3+1/lv | 1/lv | Root |
| Poison Smoke | 5 | 4+2/lv | 2/lv | Basic Toxin Refinement Lv3 |
| Neurotoxin Concentrate | 3 | 6+3/lv | 3/lv | Poison Smoke Lv3 |
| Chemical Cascade | 1 | 10 | 8 | Neurotoxin Concentrate Lv2, → Bunnira Lightning Lv3 |

---

## 2. Bunnira — Clockwork Engineer / Mechanic

### Tree Overview

```
Root: Basic Clockwork Assembly (Free)
│
├─ Branch 1: Clockwork (Mobility & Precision)
│  ├─ A: Gear Precision [3+1/lv SP]
│  │  └─ B: Payload Balancing [4+2/lv SP] ── Gear Lv3
│  │     └─ C: Rapid Assembly [5+2/lv SP, 1 maseki/lv] ── Payload Lv2
│  │        └─ D: Tension Calculus [8 SP, 3 maseki] ── Rapid Lv2 → Gemama Tool Durability Lv3
│  │
├─ Branch 2: Lightning (Energy & Conduits)
│  ├─ A: Copper Winding [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Lightning Rod [4+2/lv SP, 2 maseki/lv] ── Winding Lv3
│  │     └─ C: Capacitor Bank [6+3/lv SP, 3 maseki/lv] ── Rod Lv3
│  │        └─ D: Storm Generator [10 SP, 8 maseki] ── Capacitor Lv2 [Tier 4]
│  │
├─ Branch 3: Autonomous Machinery (Catapults, Tanks, Golems)
│  ├─ A: Chassis Fabrication [3+1/lv SP, 2 maseki/lv]
│  │  └─ B: Maseki Core Calibration [5+2/lv SP, 3 maseki/lv] ── Chassis Lv3
│  │     └─ C: Golem Frame [8+4/lv SP, 5 maseki/lv] ── Calibration Lv3 → Nia Toxin Refinement Lv3
│  │        └─ D: Siege Automation [10 SP, 6 maseki] ── Golem Lv2 → Lila Barrier Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Gear Precision | 5 | 3+1/lv | — | Root |
| Payload Balancing | 3 | 4+2/lv | — | Gear Precision Lv3 |
| Rapid Assembly | 3 | 5+2/lv | 1/lv | Payload Balancing Lv2 |
| Tension Calculus | 1 | 8 | 3 | Rapid Assembly Lv2, → Gemama Tool Durability Lv3 |
| Copper Winding | 5 | 3+1/lv | 1/lv | Root |
| Lightning Rod | 5 | 4+2/lv | 2/lv | Copper Winding Lv3 |
| Capacitor Bank | 3 | 6+3/lv | 3/lv | Lightning Rod Lv3 |
| Storm Generator | 1 | 10 | 8 | Capacitor Bank Lv2, [Tier 4] |
| Chassis Fabrication | 5 | 3+1/lv | 2/lv | Root |
| Maseki Core Calibration | 5 | 5+2/lv | 3/lv | Chassis Fabrication Lv3 |
| Golem Frame | 3 | 8+4/lv | 5/lv | Maseki Core Calibration Lv3, → Nia Basic Toxin Refinement Lv3 |
| Siege Automation | 1 | 10 | 6 | Golem Frame Lv2, → Lila Barrier Lv3 |

---

## 3. Gemama — Blacksmith / Weaponsmith

### Tree Overview

```
Root: Basic Metallurgy (Free)
│
├─ Branch 1: Fire Handling (Forge & Temper)
│  ├─ A: Fire Handling [3+1/lv SP]
│  │  └─ B: Anvil Temper [4+2/lv SP, 1 maseki/lv] ── Fire Lv3
│  │     └─ C: Alloy Smelting [5+2/lv SP, 2 maseki/lv] ── Anvil Lv2
│  │        └─ D: Maseki Forging [8 SP, 5 maseki] ── Alloy Lv2 → Nia Basic Toxin Refinement Lv3
│  │
├─ Branch 2: Armor & Defense
│  ├─ A: Tool Durability [3+1/lv SP]
│  │  └─ B: Armor Plating [4+2/lv SP, 1 maseki/lv] ── Tool Lv3
│  │     ├─ C: Diamond Socketing [6+3/lv SP, 2 maseki/lv] ── Armor Lv3
│  │     └─ D: Barding Forge [5+2/lv SP, 3 maseki/lv] ── Armor Lv3
│  │
├─ Branch 3: Ballistics (Siege Weapons)
│  ├─ A: Ballista Frame [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Precision Windage [4+2/lv SP, 2 maseki/lv] ── Ballista Lv3
│  │     └─ C: Explosive Tip [6+3/lv SP, 3 maseki/lv] ── Windage Lv3 → Nia Black Powder Base Lv3
│  │        └─ D: Masterwork Socket [10 SP, 6 maseki] ── Explosive Lv2 [Grand Blacksmith]
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Fire Handling | 5 | 3+1/lv | — | Root |
| Anvil Temper | 3 | 4+2/lv | 1/lv | Fire Handling Lv3 |
| Alloy Smelting | 3 | 5+2/lv | 2/lv | Anvil Temper Lv2 |
| Maseki Forging | 1 | 8 | 5 | Alloy Smelting Lv2, → Nia Basic Toxin Refinement Lv3 |
| Tool Durability | 5 | 3+1/lv | — | Root |
| Armor Plating | 5 | 4+2/lv | 1/lv | Tool Durability Lv3 |
| Diamond Socketing | 3 | 6+3/lv | 2/lv | Armor Plating Lv3 |
| Barding Forge | 3 | 5+2/lv | 3/lv | Armor Plating Lv3 |
| Ballista Frame | 5 | 3+1/lv | 1/lv | Root |
| Precision Windage | 5 | 4+2/lv | 2/lv | Ballista Frame Lv3 |
| Explosive Tip | 3 | 6+3/lv | 3/lv | Precision Windage Lv3, → Nia Black Powder Base Lv3 |
| Masterwork Socket | 1 | 10 | 6 | Explosive Tip Lv2, [Grand Blacksmith] |

---

## 4. Lila — Forest Architect

### Tree Overview

```
Root: Basic Blueprinting (Free)
│
├─ Branch 1: Barriers (Defensive Shielding)
│  ├─ A: Structural Reinforcement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Barrier Field [4+2/lv SP, 2 maseki/lv] ── Structure Lv3
│  │     └─ C: Reflective Ward [6+3/lv SP, 3 maseki/lv] ── Barrier Lv3
│  │        └─ D: Fortress Core [10 SP, 8 maseki] ── Ward Lv2 → Gemama Alloy Smelting Lv2
│  │
├─ Branch 2: Fortifications (Structural Upgrades)
│  ├─ A: Mortar Reinforcement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Slot Allocation [5+2/lv SP] ── Mortar Lv3
│  │     └─ C: Maseki Infusion [5+2/lv SP, 3 maseki/lv] ── Slot Lv2
│  │        └─ D: Grand Blueprint [10 SP, 6 maseki] ── Infusion Lv3 [Grand Architect]
│  │
├─ Branch 3: Deployment (Logistics & Speed)
│  ├─ A: Assembly Efficiency [3+1/lv SP]
│  │  └─ B: Resource Allocation [4+2/lv SP] ── Assembly Lv3
│  │     └─ C: Emergency Dispatch [5+2/lv SP, 2 maseki/lv] ── Resource Lv2
│  │        └─ D: Village Network [8 SP, 4 maseki] ── Dispatch Lv2 → Elara Workshop Logistics Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Structural Reinforcement | 5 | 3+1/lv | 1/lv | Root |
| Barrier Field | 5 | 4+2/lv | 2/lv | Structural Reinforcement Lv3 |
| Reflective Ward | 3 | 6+3/lv | 3/lv | Barrier Field Lv3 |
| Fortress Core | 1 | 10 | 8 | Reflective Ward Lv2, → Gemama Alloy Smelting Lv2 |
| Mortar Reinforcement | 5 | 3+1/lv | 1/lv | Root |
| Slot Allocation | 3 | 5+2/lv | — | Mortar Reinforcement Lv3 |
| Maseki Infusion | 5 | 5+2/lv | 3/lv | Slot Allocation Lv2 |
| Grand Blueprint | 1 | 10 | 6 | Maseki Infusion Lv3, [Grand Architect] |
| Assembly Efficiency | 5 | 3+1/lv | — | Root |
| Resource Allocation | 3 | 4+2/lv | — | Assembly Efficiency Lv3 |
| Emergency Dispatch | 3 | 5+2/lv | 2/lv | Resource Allocation Lv2 |
| Village Network | 1 | 8 | 4 | Emergency Dispatch Lv2, → Elara Workshop Logistics Lv3 |

---

## 5. Fheem — Tiny Fairy (Dual Axis)

**Mutually exclusive:** choose Angel or Devil Axis at the root. The other axis is locked for the map.

### Tree Overview

```
Root: Fairy Bond (Free — choose Angel or Devil)
│
├─ ANGEL AXIS (Protection & Restoration)
│  ├─ A: Protective Shielding [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Restoration Pulse [4+2/lv SP, 2 maseki/lv] ── Shield Lv3
│  │     └─ C: Agility Field [5+2/lv SP] ── Pulse Lv3
│  │        └─ D: Sanctuary [10 SP, 6 maseki] ── Agility Lv2 → Lila Barrier Field Lv3
│  │
└─ DEVIL AXIS (Offense & Hexes)
     ├─ A: Destructive Multiplier [3+1/lv SP, 1 maseki/lv]
     │  └─ B: Status Hex [4+2/lv SP, 2 maseki/lv] ── Multiplier Lv3
     │     └─ C: Vulnerability Curse [5+2/lv SP, 2 maseki/lv] ── Hex Lv3
     │        └─ D: Annihilation Aura [10 SP, 8 maseki] ── Curse Lv2 → Nia Chemical Cascade
```

### Cost Matrix

#### Angel Axis

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Protective Shielding | 5 | 3+1/lv | 1/lv | Root (Angel) |
| Restoration Pulse | 5 | 4+2/lv | 2/lv | Protective Shielding Lv3 |
| Agility Field | 3 | 5+2/lv | — | Restoration Pulse Lv3 |
| Sanctuary | 1 | 10 | 6 | Agility Field Lv2, → Lila Barrier Field Lv3 |

#### Devil Axis

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Destructive Multiplier | 5 | 3+1/lv | 1/lv | Root (Devil) |
| Status Hex | 5 | 4+2/lv | 2/lv | Destructive Multiplier Lv3 |
| Vulnerability Curse | 3 | 5+2/lv | 2/lv | Status Hex Lv3 |
| Annihilation Aura | 1 | 10 | 8 | Vulnerability Curse Lv2, → Nia Chemical Cascade |

---

## 6. Elara — Head Maid (Logistics)

### Tree Overview

```
Root: Maid Protocol (Free)
│
├─ Branch 1: Logistics (Resource & Workshop)
│  ├─ A: Workshop Organization [3+1/lv SP]
│  │  └─ B: Resource Synthesis [4+2/lv SP, 1 maseki/lv] ── Workshop Lv3
│  │     └─ C: Cooldown Reduction [5+2/lv SP] ── Synthesis Lv3
│  │        └─ D: Supply Chain [8 SP, 3 maseki] ── Cooldown Lv2 → Bunnira Rapid Assembly Lv2
│  │
└─ Branch 2: Efficiency (Passive Boosts)
     ├─ A: Parallel Processing [3+1/lv SP]
     │  └─ B: Quality Assurance [4+2/lv SP] ── Parallel Lv3
     │     └─ C: Extended Shift [5+2/lv SP, 1 maseki/lv] ── Quality Lv2
     │        └─ D: Grand Coordination [8 SP, 4 maseki] ── Extended Lv2 → Serafina Perimeter Guard Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Workshop Organization | 5 | 3+1/lv | — | Root |
| Resource Synthesis | 5 | 4+2/lv | 1/lv | Workshop Organization Lv3 |
| Cooldown Reduction | 3 | 5+2/lv | — | Resource Synthesis Lv3 |
| Supply Chain | 1 | 8 | 3 | Cooldown Reduction Lv2, → Bunnira Rapid Assembly Lv2 |
| Parallel Processing | 5 | 3+1/lv | — | Root |
| Quality Assurance | 3 | 4+2/lv | — | Parallel Processing Lv3 |
| Extended Shift | 3 | 5+2/lv | 1/lv | Quality Assurance Lv2 |
| Grand Coordination | 1 | 8 | 4 | Extended Shift Lv2, → Serafina Perimeter Guard Lv3 |

---

## 7. Serafina — Battle Maid (Combat Guard)

### Tree Overview

```
Root: Guard Duty (Free)
│
├─ Branch 1: Perimeter CQC (Close Quarters Combat)
│  ├─ A: Blade Proficiency [3+1/lv SP]
│  │  └─ B: Guard Radius [4+2/lv SP] ── Blade Lv3
│  │     └─ C: Intercept Protocol [5+2/lv SP] ── Radius Lv3
│  │        └─ D: Full Guard [8 SP, 3 maseki] ── Intercept Lv2 → Gemama Armor Plating Lv3
│  │
└─ Branch 2: Tactical Response (Alarms & Countermeasures)
     ├─ A: Early Warning [3+1/lv SP, 1 maseki/lv]
     │  └─ B: Rapid Response [4+2/lv SP] ── Warning Lv3
     │     └─ C: Trap Mastery [5+2/lv SP, 2 maseki/lv] ── Response Lv3
     │        └─ D: Unbreakable Perimeter [10 SP, 6 maseki] ── Trap Lv2 → Lila Fortress Core
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Blade Proficiency | 5 | 3+1/lv | — | Root |
| Guard Radius | 5 | 4+2/lv | — | Blade Proficiency Lv3 |
| Intercept Protocol | 3 | 5+2/lv | — | Guard Radius Lv3 |
| Full Guard | 1 | 8 | 3 | Intercept Protocol Lv2, → Gemama Armor Plating Lv3 |
| Early Warning | 5 | 3+1/lv | 1/lv | Root |
| Rapid Response | 5 | 4+2/lv | — | Early Warning Lv3 |
| Trap Mastery | 3 | 5+2/lv | 2/lv | Rapid Response Lv3 |
| Unbreakable Perimeter | 1 | 10 | 6 | Trap Mastery Lv2, → Lila Fortress Core |

---

## 8. Maou — Demon Lord (Player Character)

The Maou's tree is gated by **ascension tier** rather than SP alone. Each tier branch unlocks when the Maou reaches that tier.

### Tree Overview

```
Root: Demon Heart (Free)
│
├─ [Tier 1] Demon Combat
│  ├─ A: Claw Strike [3+1/lv SP]
│  │  └─ B: Dark Pulse [4+2/lv SP, 1 maseki/lv] ── Claw Lv3
│  │     └─ C: Demon Resilience [3+1/lv SP] ── Dark Pulse Lv2
│  │        └─ D: Shadow Step [5+2/lv SP] ── Resilience Lv3
│  │
├─ [Tier 3] Daemon Magic  ← requires 上位悪魔グレーターデーモン
│  ├─ A: Hellfire [5+2/lv SP, 2 maseki/lv] ── Dark Pulse Lv5
│  │  └─ B: Frostbite [5+2/lv SP, 2 maseki/lv] ── Hellfire Lv3
│  │     └─ C: Arcane Surge [6+3/lv SP, 3 maseki/lv] ── Frostbite Lv3
│  │        └─ D: Demon Wings [10 SP, 5 maseki] ── Surge Lv2
│  │
├─ [Tier 5] Overlord Authority  ← requires 上位魔将アークデーモン
│  ├─ A: Domination Aura [6+3/lv SP, 3 maseki/lv]
│  │  └─ B: Command Voice [8+4/lv SP] ── Domination Lv3
│  │     └─ C: ExP Conduit [5+2/lv SP] ── Domination Lv3
│  │     └─ D: Tyrant's Might [12 SP, 8 maseki] ── Voice Lv2 → Bunnira Storm Generator
│  │
└─ [Tier 7] Calamity Form  ← requires 魔神マジン
     ├─ A: Calamity Aura [8+4/lv SP, 5 maseki/lv]
     │  └─ B: Void Step [10+5/lv SP, 4 maseki/lv] ── Aura Lv3
     │     └─ C: Soul Harvest [6+3/lv SP] ── Aura Lv3
     │        └─ D: Calamity Form [15 SP, 12 maseki] ── Void Lv2, Harvest Lv3
```

### Cost Matrix

#### Tier 1 — Demon Combat

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Claw Strike | 5 | 3+1/lv | — | Root |
| Dark Pulse | 5 | 4+2/lv | 1/lv | Claw Strike Lv3 |
| Demon Resilience | 5 | 3+1/lv | — | Dark Pulse Lv2 |
| Shadow Step | 3 | 5+2/lv | — | Demon Resilience Lv3 |

#### Tier 3 — Daemon Magic

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Hellfire | 5 | 5+2/lv | 2/lv | Dark Pulse Lv5, [Tier 3] |
| Frostbite | 5 | 5+2/lv | 2/lv | Hellfire Lv3 |
| Arcane Surge | 3 | 6+3/lv | 3/lv | Frostbite Lv3 |
| Demon Wings | 1 | 10 | 5 | Arcane Surge Lv2 |

#### Tier 5 — Overlord Authority

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Domination Aura | 5 | 6+3/lv | 3/lv | [Tier 5] |
| Command Voice | 3 | 8+4/lv | — | Domination Aura Lv3 |
| ExP Conduit | 5 | 5+2/lv | — | Domination Aura Lv3 |
| Tyrant's Might | 1 | 12 | 8 | Command Voice Lv2, → Bunnira Storm Generator |

#### Tier 7 — Calamity Form

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Calamity Aura | 5 | 8+4/lv | 5/lv | [Tier 7] |
| Void Step | 3 | 10+5/lv | 4/lv | Calamity Aura Lv3 |
| Soul Harvest | 5 | 6+3/lv | — | Calamity Aura Lv3 |
| Calamity Form | 1 | 15 | 12 | Void Step Lv2, Soul Harvest Lv3 |

---

## Cross-Entity Dependency Map

| Source Node | Requires |
|---|---|
| Nia — Mass Production | → Gemama Anvil Temper Lv1 |
| Nia — Fireball Cluster | → Gemama Fire Handling Lv3 |
| Nia — Chemical Cascade | → Bunnira Lightning Lv3 |
| Bunnira — Tension Calculus | → Gemama Tool Durability Lv3 |
| Bunnira — Storm Generator | [Tier 4] |
| Bunnira — Golem Frame | → Nia Basic Toxin Refinement Lv3 |
| Bunnira — Siege Automation | → Lila Barrier Lv3 |
| Gemama — Maseki Forging | → Nia Basic Toxin Refinement Lv3 |
| Gemama — Explosive Tip | → Nia Black Powder Base Lv3 |
| Gemama — Masterwork Socket | [Grand Blacksmith] |
| Lila — Fortress Core | → Gemama Alloy Smelting Lv2 |
| Lila — Grand Blueprint | [Grand Architect] |
| Lila — Village Network | → Elara Workshop Organization Lv3 |
| Fheem — Sanctuary | → Lila Barrier Field Lv3 |
| Fheem — Annihilation Aura | → Nia Chemical Cascade |
| Elara — Supply Chain | → Bunnira Rapid Assembly Lv2 |
| Elara — Grand Coordination | → Serafina Guard Radius Lv3 |
| Serafina — Full Guard | → Gemama Armor Plating Lv3 |
| Serafina — Unbreakable Perimeter | → Lila Fortress Core |
| Maou — Tyrant's Might | → Bunnira Storm Generator |

---

## SP Budget Estimates

| Character | All Nodes Maxed | Notes |
|---|---|---|
| Nia | ~150 SP | 3 branches, heavy maseki costs |
| Bunnira | ~140 SP | 3 branches, expensive late nodes |
| Gemama | ~130 SP | 3 branches, moderate costs |
| Lila | ~130 SP | 3 branches, moderate costs |
| Fheem | ~100 SP | Single axis (half tree), expensive capstones |
| Elara | ~90 SP | 2 branches, cheaper nodes |
| Serafina | ~90 SP | 2 branches, cheaper nodes |
| Maou | ~200 SP | 4 tier-gated branches, expensive capstones |

With 3 SP per level and most support staff capping around Level 40–50, the player cannot max every tree — they must choose which characters and which branches to prioritize.
