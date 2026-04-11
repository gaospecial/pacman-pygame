# Pac-Man Enhanced - Design Specification

**Date**: 2026-04-11
**Version**: 2.0.0
**Authors**: 高子琦, 高子瑞, Chun-Hui Gao

## Overview

Upgrade the existing single-player Pac-Man game into a **local co-op multiplayer, themed-level** Pac-Man, built entirely with pure pygame (no external art assets). Inspired by the cooperative spirit and visual charm of "It Takes Two" (双人成行).

---

## 1. Architecture

### File Structure

```
pacman-pygame/
├── main.py              # Entry point, scene manager (menu → level → results)
├── settings.py          # Global config (window, colors, level parameters)
├── game_objects.py      # Entity classes (Pacman, Ghost, Dot, PowerDot, Wall)
├── maze.py              # Maze generation and level map loading
├── levels.py            # Level definitions (theme, mechanics, parameters)
├── ui.py                # UI components (buttons, text, transition animations)
├── particles.py         # Simple particle effects system
├── sounds/              # Sound effects directory
└── docs/                # Design documents
```

### State Machine

Game states: `MENU` → `LEVEL_INTRO` → `PLAYING` → `LEVEL_COMPLETE` / `GAME_OVER` → `MENU`

- `MENU`: Title screen with level select buttons
- `LEVEL_INTRO`: "Level X - Theme Name" splash, auto-advances after 2 seconds
- `PLAYING`: Main gameplay loop
- `LEVEL_COMPLETE`: Victory screen, score summary, proceed to next level
- `GAME_OVER`: Death screen, retry or return to menu

### Key Design Principles

- Each file has a single clear responsibility
- Level parameters defined as data (dicts/config), not hardcoded logic
- Entity classes are reused across levels, behavior driven by level config
- Particle system is lightweight, additive layer over existing rendering

---

## 2. Multiplayer System

### Controls

| Player | Movement | Color |
|--------|----------|-------|
| Player 1 | Arrow keys (↑↓←→) | Yellow |
| Player 2 | WASD | Cyan |

### Visual Differentiation

- Player 1: Yellow body + single eye
- Player 2: Cyan body + double eye
- Both players have trailing particle effects (yellow/cyan) for visibility

### Cooperative Mechanics

- **Shared score**: Both players contribute to one team score, individual scores also displayed
- **Shared life**: If either player touches a ghost → both are in danger. Game Over only when BOTH players are eaten
- **Power dot effect**: When one player eats a power dot, BOTH players get temporary invincibility
- **Revive mechanic**: If one player is eaten by a ghost, they become a "ghost" (immobile, at spawn point). The surviving player can walk to the spawn point to revive them. If both are eaten → Game Over
- **Co-op triggers**: Certain tiles require BOTH players standing on them simultaneously to activate (e.g., open hidden passage, eliminate all ghosts)

### Spawn Points

- Player 1: Top-left corner of maze
- Player 2: Top-right corner of maze

---

## 3. Level System (5 Themed Levels)

Each level has a fixed maze layout (not procedurally generated) for controlled level design.

| # | Theme | Wall Color | Special Mechanic | Ghosts | Difficulty |
|---|-------|------------|------------------|--------|------------|
| 1 | Classic | Deep blue | None (learn controls) | 2 | ★ |
| 2 | Forest | Deep green | Bush slowdown zones | 3 | ★★ |
| 3 | Candy | Pink-purple | Teleporters (paired portals) | 3 | ★★★ |
| 4 | Frost | Ice blue | Ice patches (sliding/inertia) | 4 | ★★★★ |
| 5 | Space | Deep purple + stars | Gravity reversal zones | 5 | ★★★★★ |

### Level-Specific Mechanics Detail

**Level 2 - Forest**: Certain tiles are "bushes" (drawn as green patches). Walking through them reduces speed by 50%. Ghosts are unaffected by bushes.

**Level 3 - Candy**: Paired teleporter tiles (drawn as glowing circles). Stepping on one instantly transports the player to its paired teleporter. Teleporters are color-coded by pair.

**Level 4 - Frost**: "Ice patch" tiles cause the player to slide in the current direction until hitting a wall. Normal movement resumes on non-ice tiles. Ghosts walk normally on ice.

**Level 5 - Space**: "Gravity zones" (drawn with arrows on floor) reverse the player's controls while inside (up becomes down, left becomes right). Lasts only while in the zone.

### Victory Condition

- Both players cooperate to eat all dots on the map
- Completion triggers LEVEL_COMPLETE → proceed to next level
- After Level 5, show final victory screen with total score across all levels

### Hidden Collectibles

- Each level has 1 hidden "Golden Dot" (+50 points)
- Golden dots are placed in hard-to-reach or non-obvious locations
- Collected golden dots carry bonus to final score

---

## 4. Visual Style - "Colorful Themed" Aesthetic

### Color Palettes Per Level

| Level | Background | Walls | Dots | Power Dots | Accent |
|-------|-----------|-------|------|------------|--------|
| Classic | Black | (0, 0, 190) | White | Pulsing red | Gold UI |
| Forest | (0, 30, 0) | (0, 100, 0) | (144, 238, 144) | Glowing green | Leaf green |
| Candy | (40, 0, 40) | (180, 0, 180) | Rainbow (random) | Sparkling pink | Hot pink |
| Frost | (0, 0, 40) | (100, 180, 255) | White/blue alternation | Icy glow | Cyan |
| Space | (5, 0, 20) | (80, 0, 120) | Twinkling white | Nebula purple | Violet |

### Particle Effects

- **Dot collection**: 4-6 small particles burst outward from dot position, matching dot color, fade over 20 frames
- **Power dot collection**: Larger burst (10-12 particles) with glow, fade over 30 frames
- **Player trail**: 1 particle per frame behind each player (yellow/cyan), fade over 15 frames
- **Ghost defeated**: 8 particles scatter in circular pattern, ghost color, fade over 25 frames
- **Revive**: Ring of particles expanding outward from spawn point

Implementation: Simple particle class with (x, y, vx, vy, color, lifetime, decay). Rendered after entities, before UI overlay.

### UI Design

**In-game HUD** (top bar):
```
[Level Name]    [P1: 120]  [P2: 80]    [Team: 200]
```

**Bottom bar**:
- Life icons (heart shapes, max 3 shared lives)
- Power mode timer bar (shrinking horizontal bar)

**Menu screen**:
- Large title "PAC-MAN CO-OP" with retro-styled font
- 5 circular level-select buttons (numbered 1-5)
- Locked levels shown grayed out (progressive unlock)
- Footer: version number + credit

**Level intro screen**:
- Large level number + theme name
- Brief mechanic hint (e.g., "Watch out for teleporters!")
- 2-second countdown or auto-advance

---

## 5. Implementation Notes

### Rendering Order

1. Background (solid color per level)
2. Walls (themed color)
3. Special tiles (bushes, ice, teleporters, gravity zones)
4. Dots
5. Power dots
6. Particles (behind players)
7. Player 1
8. Player 2
9. Ghosts
10. Particles (front layer)
11. HUD (top + bottom bars)
12. Overlay (menus, transitions)

### Input Handling

- Both players' input processed every frame via `pygame.key.get_pressed()`
- No key conflict: arrow keys and WASD are completely independent
- Menu navigation: arrow keys or mouse click

### Performance Considerations

- Particle count capped at 200 active particles
- Level maps are 2D arrays (same 17×23 grid as current)
- Ghost AI: same chase/wander logic, configurable speed and count per level

---

## 6. Scope Summary

### In Scope
- Local 2-player co-op (same keyboard)
- 5 themed levels with unique mechanics
- Particle effects system
- Themed visual palettes
- Revive mechanic
- Co-op trigger tiles
- Progressive level unlock
- Golden dot hidden collectibles

### Out of Scope (Future)
- Online multiplayer
- Level editor
- Custom character selection
- Boss battles
- Sound/music composition (use existing sound files)
