# ⚔️ Soulforge - Medieval Action Roguelite

A fast-paced top-down action roguelite built with Python and Pygame, featuring souls-like combat, progression systems, and procedural zones.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/pygame-2.1+-green.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

## 🎮 Features

### Combat
- **8-directional movement** with mouse aiming
- **Dodge roll** with invincibility frames
- **Weapon system** with 6 unique weapon types
- **Combo system** - chain attacks for bonuses
- **Critical hits** with screen shake and hit stop
- **Particle effects** for impacts, blood, and death

### Progression
- **Mid-run upgrades** - level up and choose from random upgrades
- **Meta progression** - permanent upgrades between runs
- **Unlock system** - new zones, weapons, and abilities
- **Banked souls** - keep 50% of earned souls on death

### World
- **3 Unique Zones:**
  - Cursed Forest (poison, ambushes)
  - Fallen Keep (knights, crossbowmen)
  - Abyss Gate (eldritch horrors)
- **3 Bosses** with multi-phase fights
- **Procedural generation** each run

### Visuals
- **Pre-rendered 8-directional sprites** for player
- **Animated knight** with sword swings
- **Dynamic lighting** system
- **Screen shake** and hit stop for impact
- **Floating damage numbers**

## 🚀 Installation

### Requirements
- Python 3.8+
- Pygame 2.1+

### Setup
```bash
# Clone the repository
git clone https://github.com/sameoldthing88/soulforge.git
cd soulforge

# Install dependencies
pip install pygame

# Run the game
python main.py
```

## 🎯 Controls

| Key | Action |
|-----|--------|
| `W/A/S/D` | Move |
| `Mouse` | Aim |
| `Left Click` | Attack |
| `Right Click` | Heavy Attack |
| `Space` | Dodge Roll |
| `F11` | Toggle Fullscreen |
| `ESC` | Pause / Menu |

## 📁 Project Structure

```
soulforge/
├── main.py              # Game loop and entry point
├── player.py            # Player class with avatar system
├── enemy.py             # Enemy AI and spawning
├── boss.py              # Boss battles
├── world.py             # Zone generation
├── weapons.py           # Weapon variety system
├── upgrades.py          # Mid-run and meta upgrades
├── ui.py                # User interface
├── utils.py             # Utilities and effects
├── settings.py          # Settings management
├── display_manager.py   # Resolution scaling
├── .gitignore           # Git ignore file
└── README.md            # This file
```

## 🛠️ Technical Details

### Resolution Support
- Native: 1920x1080 (virtual)
- Scales to any resolution including ultrawide (3440x1440)
- Automatic fullscreen/windowed toggle

### Performance
- Spatial hashing for collision
- Surface culling for off-screen entities
- 60 FPS target

### Save System
- JSON-based save files
- Tracks meta-progression
- Settings persistence

## 🎨 Credits

Created by Claude (Anthropic)

## 📄 License

MIT License - Feel free to use, modify, and distribute!

## 🐛 Known Issues

- None currently reported

## 📝 Todo

- [ ] Add sound effects and music
- [ ] More weapon types
- [ ] Additional bosses
- [ ] Daily challenges
- [ ] Steam integration

---

**Enjoy the game!** If you find bugs or have suggestions, please open an issue.
