"""
Soulforge - World and Zone System
"""

import pygame
import random
import math
from pygame.math import Vector2
from utils import *


# ---- Pre-rendered, cached art -------------------------------------------------

_FLOOR_TILE_CACHE = {}
_OBSTACLE_SPRITE_CACHE = {}

FLOOR_TILE_SIZE = 256


def _build_forest_floor():
    """Mossy forest floor — earth + grass clumps + scattered leaves."""
    s = pygame.Surface((FLOOR_TILE_SIZE, FLOOR_TILE_SIZE)).convert()
    base = (32, 48, 28)
    s.fill(base)
    rng = random.Random(1337)
    # Soil patches
    for _ in range(60):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        r = rng.randint(8, 26)
        shade = rng.randint(-8, 6)
        col = (max(0, base[0] + shade + 4), max(0, base[1] + shade - 6), max(0, base[2] + shade))
        pygame.draw.circle(s, col, (x, y), r)
    # Grass blades
    for _ in range(220):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        h = rng.randint(2, 4)
        c = (rng.randint(50, 90), rng.randint(95, 140), rng.randint(45, 70))
        pygame.draw.line(s, c, (x, y), (x, y - h), 1)
    # Fallen leaves
    for _ in range(50):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        c = rng.choice([(120, 80, 30), (140, 100, 40), (90, 60, 25), (60, 90, 40)])
        pygame.draw.ellipse(s, c, (x, y, 4, 2))
    return s


def _build_keep_floor():
    """Worn stone slab floor."""
    s = pygame.Surface((FLOOR_TILE_SIZE, FLOOR_TILE_SIZE)).convert()
    base = (58, 54, 48)
    s.fill(base)
    rng = random.Random(7331)
    slab = 64
    # Slab grid with mortar lines + per-slab shading
    for sy in range(0, FLOOR_TILE_SIZE, slab):
        for sx in range(0, FLOOR_TILE_SIZE, slab):
            shade = rng.randint(-10, 10)
            col = (
                max(0, min(255, base[0] + shade)),
                max(0, min(255, base[1] + shade)),
                max(0, min(255, base[2] + shade - 2)),
            )
            pygame.draw.rect(s, col, (sx + 1, sy + 1, slab - 2, slab - 2))
            # Highlight along top edge
            hl = (min(255, col[0] + 14), min(255, col[1] + 14), min(255, col[2] + 14))
            pygame.draw.line(s, hl, (sx + 2, sy + 2), (sx + slab - 3, sy + 2), 1)
            # Subtle crack
            if rng.random() < 0.35:
                cx = sx + rng.randint(8, slab - 8)
                cy = sy + rng.randint(8, slab - 8)
                pygame.draw.line(s, (35, 32, 28),
                                 (cx, cy), (cx + rng.randint(-12, 12), cy + rng.randint(-12, 12)), 1)
    # Speckled grit
    for _ in range(120):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        g = rng.randint(40, 80)
        s.set_at((x, y), (g, g, g - 4))
    return s


def _build_abyss_floor():
    """Cracked obsidian with violet veins."""
    s = pygame.Surface((FLOOR_TILE_SIZE, FLOOR_TILE_SIZE)).convert()
    base = (22, 16, 30)
    s.fill(base)
    rng = random.Random(4242)
    # Subtle dark blotches
    for _ in range(40):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        r = rng.randint(20, 60)
        shade = rng.randint(-6, 4)
        col = (max(0, base[0] + shade), max(0, base[1] + shade), max(0, base[2] + shade + 2))
        pygame.draw.circle(s, col, (x, y), r)
    # Violet glow veins
    for _ in range(8):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        for _ in range(rng.randint(6, 12)):
            nx = x + rng.randint(-18, 18)
            ny = y + rng.randint(-18, 18)
            pygame.draw.line(s, (90, 40, 130), (x, y), (nx, ny), 1)
            x, y = nx, ny
    # Sparkles
    for _ in range(60):
        x = rng.randrange(FLOOR_TILE_SIZE)
        y = rng.randrange(FLOOR_TILE_SIZE)
        c = rng.choice([(120, 80, 180), (60, 50, 90), (180, 120, 220)])
        s.set_at((x, y), c)
    return s


_FLOOR_BUILDERS = {
    ZONE_FOREST: _build_forest_floor,
    ZONE_KEEP: _build_keep_floor,
    ZONE_ABYSS: _build_abyss_floor,
}


def get_floor_tile(zone_type):
    if zone_type not in _FLOOR_TILE_CACHE:
        builder = _FLOOR_BUILDERS.get(zone_type, _build_forest_floor)
        _FLOOR_TILE_CACHE[zone_type] = builder()
    return _FLOOR_TILE_CACHE[zone_type]


def _make_tree_sprite(size):
    """Tree sprite with trunk, layered canopy, highlights, and soft shadow."""
    w = size * 2
    h = size * 2 + 12
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    cy = size + 8
    # Soft ground shadow
    shadow = pygame.Surface((size * 2, size), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 90), (0, 0, size * 2, size))
    surf.blit(shadow, (cx - size, h - size - 4))
    # Trunk
    trunk_w = max(6, size // 4)
    trunk_h = size // 2 + 6
    pygame.draw.rect(surf, (52, 35, 24), (cx - trunk_w // 2, cy + size // 4, trunk_w, trunk_h))
    pygame.draw.rect(surf, (76, 52, 34), (cx - trunk_w // 2, cy + size // 4, 2, trunk_h))
    # Canopy — layered for depth
    pygame.draw.circle(surf, (24, 50, 28), (cx + 2, cy + 2), size)
    pygame.draw.circle(surf, (38, 78, 42), (cx, cy), size - 2)
    pygame.draw.circle(surf, (60, 110, 60), (cx - 4, cy - 4), int(size * 0.7))
    pygame.draw.circle(surf, (90, 145, 80), (cx - 6, cy - 7), int(size * 0.4))
    # A few darker leaf clusters
    for ox, oy, r in [(size // 3, -size // 4, size // 4), (-size // 2, size // 3, size // 5)]:
        pygame.draw.circle(surf, (28, 60, 32), (cx + ox, cy + oy), r)
    return surf


def _make_pillar_sprite(size):
    """Stone pillar with cap, base, and side highlight."""
    w = size + 8
    h = size + 16
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (0, 0, 0, 110), (4, h - 10, w - 8, 10))
    body = pygame.Rect(4, 8, w - 8, h - 16)
    pygame.draw.rect(surf, (78, 72, 64), body)
    pygame.draw.rect(surf, (108, 102, 92), (body.x, body.y, 4, body.height))
    pygame.draw.rect(surf, (52, 48, 42), (body.right - 3, body.y, 3, body.height))
    # Cap and base
    pygame.draw.rect(surf, (118, 110, 100), (0, 0, w, 12))
    pygame.draw.rect(surf, (62, 56, 48), (0, 10, w, 2))
    pygame.draw.rect(surf, (118, 110, 100), (0, h - 14, w, 12))
    pygame.draw.rect(surf, (62, 56, 48), (0, h - 14, w, 2))
    return surf


def _make_wall_sprite(width, height):
    """Stone-block wall segment with mortar lines."""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    base = (74, 68, 60)
    pygame.draw.rect(surf, base, (0, 0, width, height))
    # Block grid
    block_w = 24
    block_h = 16
    rng = random.Random(width * 17 + height)
    for row, y in enumerate(range(0, height, block_h)):
        offset = (block_w // 2) if row % 2 else 0
        for x in range(-offset, width, block_w):
            shade = rng.randint(-10, 8)
            col = (
                max(0, min(255, base[0] + shade)),
                max(0, min(255, base[1] + shade)),
                max(0, min(255, base[2] + shade - 2)),
            )
            pygame.draw.rect(surf, col, (x + 1, y + 1, block_w - 2, block_h - 2))
            pygame.draw.line(surf, (118, 110, 100), (x + 1, y + 1), (x + block_w - 2, y + 1))
    # Outer border
    pygame.draw.rect(surf, (28, 24, 20), (0, 0, width, height), 2)
    return surf


def get_tree_sprite(size):
    key = ("tree", size)
    if key not in _OBSTACLE_SPRITE_CACHE:
        _OBSTACLE_SPRITE_CACHE[key] = _make_tree_sprite(size)
    return _OBSTACLE_SPRITE_CACHE[key]


def get_pillar_sprite(size):
    key = ("pillar", size)
    if key not in _OBSTACLE_SPRITE_CACHE:
        _OBSTACLE_SPRITE_CACHE[key] = _make_pillar_sprite(size)
    return _OBSTACLE_SPRITE_CACHE[key]


def get_wall_sprite(width, height):
    key = ("wall", width, height)
    if key not in _OBSTACLE_SPRITE_CACHE:
        _OBSTACLE_SPRITE_CACHE[key] = _make_wall_sprite(width, height)
    return _OBSTACLE_SPRITE_CACHE[key]


# ------------------------------------------------------------------------------


class Zone:
    """Represents a single zone/level"""
    def __init__(self, zone_type, zone_index):
        self.type = zone_type
        self.index = zone_index
        self.name = self.get_zone_name()
        self.color = ZONE_COLORS.get(zone_type, COLOR_BLACK)
        
        # Zone generation
        # walls          : collision rects (always)
        # visual_walls   : subset of rects that should also be drawn as masonry/platforms
        # obstacles      : decorative sprites (trees, pillars) drawn on top
        self.walls = []
        self.visual_walls = []
        self.obstacles = []
        self.spawn_points = []
        self.boss_spawn_pos = Vector2(WORLD_WIDTH // 2, WORLD_HEIGHT // 2 - 300)
        self.player_spawn = Vector2(WORLD_WIDTH // 2, WORLD_HEIGHT // 2 + 400)
        
        # Zone progress
        self.enemies_killed = 0
        self.enemies_to_boss = 30 + zone_index * 20
        self.boss_spawned = False
        self.boss_defeated = False
        self.completed = False
        
        # Visual elements
        self.floor_tiles = []
        self.details = []
        
        self.generate_zone()
    
    def get_zone_name(self):
        """Get zone display name"""
        names = {
            ZONE_FOREST: "Cursed Forest",
            ZONE_KEEP: "Fallen Keep",
            ZONE_ABYSS: "Abyss Gate"
        }
        return names.get(self.type, "Unknown Zone")
    
    def generate_zone(self):
        """Generate zone layout"""
        # Generate walls based on zone type
        if self.type == ZONE_FOREST:
            self.generate_forest()
        elif self.type == ZONE_KEEP:
            self.generate_keep()
        elif self.type == ZONE_ABYSS:
            self.generate_abyss()
        
        # Generate floor tiles
        self.generate_floor()
    
    def generate_forest(self):
        """Generate forest zone with trees and clearings"""
        # Random trees (circular obstacles)
        for _ in range(80):
            x = random.randint(100, WORLD_WIDTH - 100)
            y = random.randint(100, WORLD_HEIGHT - 100)
            
            # Keep center area clear
            center = Vector2(WORLD_WIDTH//2, WORLD_HEIGHT//2)
            pos = Vector2(x, y)
            if distance(pos, center) < 200:
                continue
            
            size = random.randint(20, 40)
            self.obstacles.append({"pos": pos, "size": size, "type": "tree"})
            # Hitbox
            self.walls.append(pygame.Rect(x - size//3, y - size//3, size//1.5, size//1.5))
        
        self.boss_type = "forest_warden"
    
    def generate_keep(self):
        """Generate keep zone with walls and rooms"""
        # Room walls — collision AND visible masonry
        for i in range(5):
            x = random.randint(200, WORLD_WIDTH - 400)
            y = random.randint(100, WORLD_HEIGHT - 400)
            height = random.randint(150, 400)
            v_wall = pygame.Rect(x, y, 20, height)
            self.walls.append(v_wall)
            self.visual_walls.append(v_wall)

            x2 = random.randint(100, WORLD_WIDTH - 300)
            y2 = random.randint(200, WORLD_HEIGHT - 200)
            width = random.randint(150, 400)
            h_wall = pygame.Rect(x2, y2, width, 20)
            self.walls.append(h_wall)
            self.visual_walls.append(h_wall)

        # Pillars — collision-only rect; pillar sprite handles visual
        for _ in range(15):
            x = random.randint(200, WORLD_WIDTH - 200)
            y = random.randint(200, WORLD_HEIGHT - 200)
            size = 30
            self.walls.append(pygame.Rect(x, y, size, size))
            self.obstacles.append({"pos": Vector2(x + size//2, y + size//2),
                                  "size": size, "type": "pillar"})

        self.boss_type = "ashen_sentinel"
    
    def generate_abyss(self):
        """Generate abyss zone with void hazards"""
        # Void pits (damage zones)
        for _ in range(25):
            x = random.randint(200, WORLD_WIDTH - 200)
            y = random.randint(200, WORLD_HEIGHT - 200)
            size = random.randint(60, 120)
            
            center = Vector2(WORLD_WIDTH//2, WORLD_HEIGHT//2)
            if distance(Vector2(x, y), center) < 150:
                continue
            
            self.details.append({"type": "void", "pos": Vector2(x, y), "size": size})
        
        # Floating platforms — collision AND visible
        for _ in range(20):
            x = random.randint(100, WORLD_WIDTH - 200)
            y = random.randint(100, WORLD_HEIGHT - 200)
            width = random.randint(60, 140)
            height = 20
            plat = pygame.Rect(x, y, width, height)
            self.walls.append(plat)
            self.visual_walls.append(plat)

        self.boss_type = "abyssal_monarch"
    
    def generate_floor(self):
        """Floor is a pre-rendered tile pattern; drawn by tiling at render time."""
        # Cached pattern surface (loaded lazily in draw)
        self.floor_tile_surface = get_floor_tile(self.type)
    
    def update(self, dt, player):
        """Update zone state"""
        # Check if enough enemies killed to spawn boss
        if not self.boss_spawned and self.enemies_killed >= self.enemies_to_boss:
            self.boss_spawned = True
            return "boss_ready"
        
        # Check boss defeated
        if self.boss_spawned and not self.boss_defeated:
            pass  # Boss manager will signal completion
        
        return None
    
    def on_enemy_killed(self):
        """Track enemy kills"""
        self.enemies_killed += 1
    
    def on_boss_defeated(self):
        """Mark boss as defeated"""
        self.boss_defeated = True
        self.completed = True
    
    def draw(self, surface, camera_offset):
        """Draw zone - uses surface dimensions for proper culling"""
        surface_width = surface.get_width()
        surface_height = surface.get_height()

        # Tiled floor (pre-rendered pattern, blits are far faster than per-tile rect fills)
        tile = self.floor_tile_surface
        ts = tile.get_width()
        # First tile origin in screen space
        start_x = -(int(camera_offset.x) % ts)
        start_y = -(int(camera_offset.y) % ts)
        for ty in range(start_y, surface_height, ts):
            for tx in range(start_x, surface_width, ts):
                surface.blit(tile, (tx, ty))

        # Void pits (animated swirl) - draw above floor, under obstacles
        time_ms = pygame.time.get_ticks()
        for detail in self.details:
            screen_x = detail["pos"].x - camera_offset.x
            screen_y = detail["pos"].y - camera_offset.y
            if detail["type"] == "void":
                size = detail["size"]
                if -size < screen_x < surface_width + size and -size < screen_y < surface_height + size:
                    pulse = (math.sin(time_ms / 600 + detail["pos"].x * 0.01) + 1) * 0.5
                    # Outer glow
                    glow = pygame.Surface((size * 2, size), pygame.SRCALPHA)
                    pygame.draw.ellipse(glow, (90, 30, 130, int(60 + pulse * 50)),
                                        (0, 0, size * 2, size))
                    surface.blit(glow, (screen_x - size, screen_y - size // 2))
                    # Pit
                    pygame.draw.ellipse(surface, (8, 4, 14),
                                        (screen_x - size // 2, screen_y - size // 3,
                                         size, int(size / 1.5)))
                    pygame.draw.ellipse(surface, (24, 12, 40),
                                        (screen_x - size // 2 + 4, screen_y - size // 3 + 3,
                                         size - 8, int(size / 1.5) - 6))

        # Visual walls — drawn before obstacles so pillars/trees overlap them correctly.
        # Style depends on zone (keep = masonry, abyss = floating platforms).
        for wall in self.visual_walls:
            screen_rect = pygame.Rect(
                wall.x - camera_offset.x,
                wall.y - camera_offset.y,
                wall.width,
                wall.height
            )
            if (screen_rect.right < 0 or screen_rect.left > surface_width or
                screen_rect.bottom < 0 or screen_rect.top > surface_height):
                continue
            if self.type == ZONE_KEEP:
                shadow = pygame.Surface((screen_rect.width, 6), pygame.SRCALPHA)
                shadow.fill((0, 0, 0, 110))
                surface.blit(shadow, (screen_rect.x + 4, screen_rect.bottom))
                sprite = get_wall_sprite(wall.width, wall.height)
                surface.blit(sprite, screen_rect.topleft)
            elif self.type == ZONE_ABYSS:
                glow = pygame.Surface((screen_rect.width + 12, screen_rect.height + 8), pygame.SRCALPHA)
                pygame.draw.rect(glow, (90, 50, 140, 70), glow.get_rect(), border_radius=6)
                surface.blit(glow, (screen_rect.x - 6, screen_rect.y - 4))
                pygame.draw.rect(surface, (50, 38, 70), screen_rect)
                pygame.draw.rect(surface, (90, 70, 120), screen_rect, 2)
                pygame.draw.line(surface, (140, 110, 180),
                                 (screen_rect.x + 2, screen_rect.y + 2),
                                 (screen_rect.right - 3, screen_rect.y + 2), 1)

        # Pre-sort obstacles by Y so closer ones overlap correctly
        obstacles_sorted = sorted(self.obstacles, key=lambda o: o["pos"].y)
        for obs in obstacles_sorted:
            screen_x = obs["pos"].x - camera_offset.x
            screen_y = obs["pos"].y - camera_offset.y
            size = obs["size"]
            if (screen_x < -size * 3 or screen_x > surface_width + size * 3 or
                screen_y < -size * 3 or screen_y > surface_height + size * 3):
                continue

            if obs["type"] == "tree":
                sprite = get_tree_sprite(size)
                surface.blit(sprite, (screen_x - sprite.get_width() // 2,
                                      screen_y - sprite.get_height() // 2))
            elif obs["type"] == "pillar":
                sprite = get_pillar_sprite(size)
                surface.blit(sprite, (screen_x - sprite.get_width() // 2,
                                      screen_y - sprite.get_height() // 2))
        
        # Draw boss arena area if boss not yet spawned
        if not self.boss_spawned:
            arena_center = Vector2(WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
            screen_center = (arena_center.x - camera_offset.x, arena_center.y - camera_offset.y)
            
            # Subtle indicator of boss location
            progress = self.enemies_killed / self.enemies_to_boss
            radius = 100
            pygame.draw.circle(surface, (255, 215, 0, 50 * progress),
                             (int(screen_center[0]), int(screen_center[1])), radius, 2)
            
            # Progress text
            remaining = max(0, self.enemies_to_boss - self.enemies_killed)
            if remaining <= 5:
                draw_text(surface, f"BOSS INCOMING!", (surface_width//2, 100),
                         32, COLOR_RED, center=True)
            elif remaining <= 10:
                draw_text(surface, f"{remaining} kills until boss", (surface_width//2, 100),
                         24, COLOR_YELLOW, center=True)


class World:
    """Manages the game world and zone transitions"""
    def __init__(self, zone_chain):
        self.zones = []
        self.current_zone_idx = 0
        self.all_zones_cleared = False
        
        # Generate zones
        for i, zone_type in enumerate(zone_chain):
            zone = Zone(zone_type, i)
            self.zones.append(zone)
    
    def get_current_zone(self):
        """Get currently active zone"""
        if 0 <= self.current_zone_idx < len(self.zones):
            return self.zones[self.current_zone_idx]
        return None
    
    def update(self, dt, player):
        """Update world state"""
        zone = self.get_current_zone()
        if not zone:
            return None
        
        result = zone.update(dt, player)
        
        # Check for zone transition
        if zone.completed:
            self.current_zone_idx += 1
            if self.current_zone_idx >= len(self.zones):
                self.all_zones_cleared = True
            else:
                return "next_zone"
        
        if result == "boss_ready":
            return "boss_spawn"
        
        return None
    
    def get_player_spawn(self):
        """Get spawn point for current zone"""
        zone = self.get_current_zone()
        if zone:
            return zone.player_spawn
        return Vector2(WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
    
    def mark_enemy_killed(self):
        """Mark enemy killed in current zone"""
        zone = self.get_current_zone()
        if zone:
            zone.on_enemy_killed()
    
    def mark_boss_defeated(self):
        """Mark boss defeated in current zone"""
        zone = self.get_current_zone()
        if zone:
            zone.on_boss_defeated()
    
    def draw(self, surface, camera_offset, zone_index):
        """Draw current zone"""
        if 0 <= zone_index < len(self.zones):
            self.zones[zone_index].draw(surface, camera_offset)
