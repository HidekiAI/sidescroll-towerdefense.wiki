# Technical Design Documents

This directory contains the Technical Design Documents (TDDs) for SSTD.

## Tools

generate.sh - Creates SQL templates for new skill trees
validate.sh - Validates SQL syntax and checks for errors

## Core Documents

1. TDD_Skill-Dependency-Graph.md - Main schema and algorithm
2. TDD_Skill-Designer-Guide.md - Workflow for adding new skills  
3. TDD_Skill-Designer-Templating.md - Evolution roadmap
4. TDD_GM-Config.md - Parameter registry with default_value
5. TDD_Localization-System.md - Multi-language text
6. TDD_ExP-System.md - Experience distribution
7. TDD_Tower-Stats.md - Tower mechanics
8. TDD_Teleporter-Network.md - Teleporter routing
9. TDD_Transport-Infrastructure.md - Tech tiers
10. TDD_Combat-Elements.md - Element system
11. TDD_Trap-System.md - Trap types
12. TDD_AI-Director.md - Wave composition
13. TDD_Multiplayer-Modes.md - Agent architecture
14. TDD_Training-Center.md - Apprentice leveling
15. TDD_Waypoint-System.md - Slot constraints

## Design Principles

- Data-driven: All in SQLite
- Natural keys: Reference by key not id
- Subquery pattern: (SELECT id FROM ... WHERE key = 'name')
- Validation first
- Factory defaults: default_value column for reset

## Related

See GameDesign/ directory for character skill trees.