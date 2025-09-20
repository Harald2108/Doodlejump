# 🚀 Doodle Apocalypse: Jetpack Mayhem - GOO Mode

A complete 2D vertical platformer with jetpack mechanics, procedural generation, and mutation system.

## 📋 Requirements

- Python 3.6+
- Pygame library

```bash
pip install pygame
```

## 🎮 How to Play

```bash
python3 doodle.py
```

## 🎯 Controls

| Action | Keys |
|--------|------|
| Move Left/Right | A/D or Arrow Keys |
| Jetpack | W or Space |
| Shoot | Left Mouse or Enter |
| Reload | R |
| Pause | ESC |

## 🎪 Game Features

- **Jetpack Mechanics**: Goo-powered flight system with fuel management
- **Procedural Platforms**: Organically generated climbing surfaces
- **Combat System**: Weapons with ammo, reload, and monster AI
- **Mutation System**: Goo exposure causes beneficial mutations
- **10 Unique Levels**: Different worlds with scaling difficulty
- **Achievement System**: Unlock rewards for various milestones
- **Persistent Highscores**: Your best scores are saved locally

## 🎯 Gameplay Tips

- Collect green goo blobs to refuel your jetpack
- Monitor your mutation level - high goo exposure grants abilities
- Aim carefully - ammo is limited and reloading takes time
- Climb higher for better scores and access to new levels
- Each level introduces tougher monsters and new challenges

## 🏆 Achievements

- **Monster Slayer**: Kill 50+ monsters
- **Sky Climber**: Reach 1000+ points
- **Mutant Master**: Achieve mutation level 3+
- **Explorer**: Reach level 5

## 📊 Game Stats

The game tracks:
- Score (height-based + kill bonuses)
- Total kills
- Maximum height reached
- Current mutation level
- Health and fuel status

## 🔧 Technical Details

- Resolution: 1200x800
- FPS: 60
- Physics: Custom gravity and collision system
- Particles: Dynamic gore and jetpack effects
- Audio: Pygame mixer support

## 🎲 Game Mechanics

**Health System**: 100 HP, regenerates on platforms
**Goo Fuel**: Required for jetpack, collected from blobs
**Weapons**: 30-round capacity, manual reload required
**Mutations**: 5 levels of beneficial changes from goo exposure

---