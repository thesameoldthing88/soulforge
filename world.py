"""
Soulforge - World and Zone System
"""

import pygame
import random
import math
from pygame.math import Vector2
from utils import *

class Zone:
    """Represents a single zone/level"""
    def __init__(self, zone_type, zone_index):
        self.type = zone_type
        self.index = zone_index
        self.name = self.get_zone_name()
        self.color = ZONE_COLORS.get(zone_type, COLOR_BLACK)
        
        # Zone generation
        self.walls = []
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
        # Create wall sections
        for i in range(5):
            # Vertical walls
            x = random.randint(200, WORLD_WIDTH - 400)
            y = random.randint(100, WORLD_HEIGHT - 400)
            height = random.randint(150, 400)
            self.walls.append(pygame.Rect(x, y, 20, height))
            self.obstacles.append({"pos": Vector2(x + 10, y + height//2),
                                  "size": 20, "type": "wall_v"})
            
            # Horizontal walls
            x2 = random.randint(100, WORLD_WIDTH - 300)
            y2 = random.randint(200, WORLD_HEIGHT - 200)
            width = random.randint(150, 400)
            self.walls.append(pygame.Rect(x2, y2, width, 20))
            self.obstacles.append({"pos": Vector2(x2 + width//2, y2 + 10),
                                  "size": 20, "type": "wall_h"})
        
        # Pillars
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
        
        # Floating platforms (walls to navigate around)
        for _ in range(20):
            x = random.randint(100, WORLD_WIDTH - 200)
            y = random.randint(100, WORLD_HEIGHT - 200)
            width = random.randint(60, 140)
            height = 20
            self.walls.append(pygame.Rect(x, y, width, height))
        
        self.boss_type = "abyssal_monarch"
    
    def generate_floor(self):
        """Generate floor tiles"""
        tile_size = 50
        tiles_x = WORLD_WIDTH // tile_size
        tiles_y = WORLD_HEIGHT // tile_size
        
        for y in range(tiles_y):
            row = []
            for x in range(tiles_x):
                # Vary color slightly
                base_color = self.color
                variation = random.randint(-15, 15)
                tile_color = tuple(max(0, min(255, c + variation)) for c in base_color)
                row.append({"color": tile_color, "pos": (x * tile_size, y * tile_size)})
            self.floor_tiles.append(row)
    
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
        
        # Draw floor
        tile_size = 50
        for row in self.floor_tiles:
            for tile in row:
                screen_x = tile["pos"][0] - camera_offset.x
                screen_y = tile["pos"][1] - camera_offset.y
                
                # Only draw visible tiles - use surface dimensions
                if -tile_size < screen_x < surface_width and -tile_size < screen_y < surface_height:
                    pygame.draw.rect(surface, tile["color"],
                                  (screen_x, screen_y, tile_size + 1, tile_size + 1))
        
        # Draw details (void pits, etc.)
        for detail in self.details:
            screen_x = detail["pos"].x - camera_offset.x
            screen_y = detail["pos"].y - camera_offset.y
            
            if detail["type"] == "void":
                # Dark void pit
                pygame.draw.ellipse(surface, (20, 10, 30, 200),
                                  (screen_x - detail["size"]//2, screen_y - detail["size"]//3,
                                   detail["size"], detail["size"]//1.5))
        
        # Draw obstacles
        for obs in self.obstacles:
            screen_x = obs["pos"].x - camera_offset.x
            screen_y = obs["pos"].y - camera_offset.y
            
            if obs["type"] == "tree":
                # Tree trunk
                pygame.draw.rect(surface, (60, 40, 30),
                               (screen_x - obs["size"]//6, screen_y, obs["size"]//3, obs["size"]//2))
                # Tree canopy
                pygame.draw.circle(surface, (40, 80, 40),
                                 (int(screen_x), int(screen_y)), obs["size"]//2)
                pygame.draw.circle(surface, (60, 120, 60),
                                 (int(screen_x), int(screen_y - 5)), obs["size"]//3)
            
            elif obs["type"].startswith("wall"):
                pygame.draw.rect(surface, (100, 95, 90),
                               (screen_x - obs["size"]//2, screen_y - obs["size"]//2,
                                obs["size"], obs["size"]))
            
            elif obs["type"] == "pillar":
                pygame.draw.rect(surface, (80, 75, 70),
                               (screen_x - obs["size"]//2, screen_y - obs["size"]//2,
                                obs["size"], obs["size"]))
                # Highlight
                pygame.draw.rect(surface, (120, 115, 110),
                               (screen_x - obs["size"]/3, screen_y - obs["size"]/2,
                                obs["size"]/4, obs["size"]))
        
        # Draw walls (collision boxes)
        for wall in self.walls:
            screen_rect = pygame.Rect(
                wall.x - camera_offset.x,
                wall.y - camera_offset.y,
                wall.width,
                wall.height
            )
            pygame.draw.rect(surface, COLOR_DARK_GRAY, screen_rect)
            pygame.draw.rect(surface, COLOR_GRAY, screen_rect, 2)
        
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
                draw_text(surface, f"BOSS INCOMING!", (SCREEN_WIDTH//2, 100),
                         32, COLOR_RED, center=True)
            elif remaining <= 10:
                draw_text(surface, f"{remaining} kills until boss", (SCREEN_WIDTH//2, 100),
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
