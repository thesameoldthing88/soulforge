"""
Soulforge - Weapon System
Different weapon types with unique stats and behaviors
"""

import pygame
import math
from pygame.math import Vector2
from utils import *

WEAPON_TYPES = {
    "sword": {
        "name": "Iron Sword",
        "description": "Balanced weapon with good reach",
        "damage_mult": 1.0,
        "range": 45,
        "attack_speed": 1.0,
        "arc_degrees": 120,
        "knockback": 30,
        "color": (180, 180, 190),
        "icon": "⚔",
        "special": None
    },
    "dagger": {
        "name": "Shadow Daggers",
        "description": "Fast dual strikes with dash",
        "damage_mult": 0.6,
        "range": 30,
        "attack_speed": 2.0,
        "arc_degrees": 90,
        "knockback": 15,
        "color": (80, 80, 100),
        "icon": "🗡",
        "special": "lunge",
        "lunge_distance": 80
    },
    "spear": {
        "name": "Pike",
        "description": "Long reach, pierces enemies",
        "damage_mult": 0.8,
        "range": 75,
        "attack_speed": 0.8,
        "arc_degrees": 40,
        "knockback": 20,
        "color": (160, 140, 100),
        "icon": "🔱",
        "special": "pierce"
    },
    "greatsword": {
        "name": "Bastard Sword",
        "description": "Slow but devastating wide arc",
        "damage_mult": 1.6,
        "range": 55,
        "attack_speed": 0.5,
        "arc_degrees": 180,
        "knockback": 60,
        "color": (140, 140, 150),
        "icon": "⚔",
        "special": "stun",
        "stun_duration": 0.5
    },
    "axe": {
        "name": "Battle Axe",
        "description": "High damage, cleaving strikes",
        "damage_mult": 1.3,
        "range": 40,
        "attack_speed": 0.75,
        "arc_degrees": 100,
        "knockback": 40,
        "color": (160, 80, 60),
        "icon": "🪓",
        "special": "bleed",
        "bleed_damage": 5,
        "bleed_duration": 3.0
    },
    "mace": {
        "name": "War Mace",
        "description": "Heavy crushing blows",
        "damage_mult": 1.4,
        "range": 38,
        "attack_speed": 0.65,
        "arc_degrees": 90,
        "knockback": 80,
        "color": (100, 100, 110),
        "icon": "🔨",
        "special": "armor_break",
        "armor_reduction": 0.3
    }
}


class Weapon:
    """Weapon instance with current state"""
    def __init__(self, weapon_type="sword"):
        self.type = weapon_type
        self.data = WEAPON_TYPES.get(weapon_type, WEAPON_TYPES["sword"])
        
        # Swing trail effect
        self.swing_trail = []
        self.max_trail_length = 8
        self.is_swinging = False
        self.swing_progress = 0.0
    
    def get_damage_mult(self):
        return self.data["damage_mult"]
    
    def get_range(self):
        return self.data["range"]
    
    def get_attack_speed(self):
        return self.data["attack_speed"]
    
    def get_arc(self):
        return self.data["arc_degrees"]
    
    def get_knockback(self):
        return self.data["knockback"]
    
    def start_swing(self, pos, direction):
        """Start weapon swing for trail effect"""
        self.is_swinging = True
        self.swing_progress = 0.0
        self.swing_trail = []
        
        # Pre-calculate trail positions
        arc = math.radians(self.data["arc_degrees"])
        steps = self.max_trail_length
        
        for i in range(steps):
            t = i / (steps - 1)  # 0.0 to 1.0
            angle_offset = arc * (t - 0.5)  # Center the arc
            swing_dir = direction.rotate(math.degrees(angle_offset))
            
            trail_pos = pos + swing_dir * self.data["range"]
            self.swing_trail.append({
                "pos": trail_pos,
                "alpha": 255,
                "width": 3 + i * 0.5
            })
    
    def update_swing(self, dt, pos, direction):
        """Update swing animation"""
        if not self.is_swinging:
            return
        
        self.swing_progress += dt * self.data["attack_speed"] * 3
        
        # Fade trail
        for point in self.swing_trail:
            point["alpha"] = int(255 * (1 - self.swing_progress))
        
        if self.swing_progress >= 1.0:
            self.is_swinging = False
            self.swing_trail = []
    
    def draw_trail(self, surface, camera_offset, pos, direction, color):
        """Draw weapon swing trail"""
        if not self.swing_trail:
            return
        
        for i, point in enumerate(self.swing_trail):
            if point["alpha"] <= 0:
                continue
            
            screen_x = int(point["pos"].x - camera_offset.x)
            screen_y = int(point["pos"].y - camera_offset.y)
            
            # Draw glow
            glow_color = (*color[:3], min(100, point["alpha"] // 2))
            pygame.draw.circle(surface, glow_color, (screen_x, screen_y), 
                             int(point["width"] * 2))
            
            # Draw core
            core_color = tuple(min(255, c + 50) for c in color[:3])
            pygame.draw.circle(surface, core_color, (screen_x, screen_y), 
                             int(point["width"]))
    
    def get_hitbox_points(self, pos, direction):
        """Get hitbox points for collision detection"""
        points = []
        arc = math.radians(self.data["arc_degrees"])
        steps = 5
        
        # Arc of attack
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0.5
            angle_offset = arc * (t - 0.5)
            hit_dir = direction.rotate(math.degrees(angle_offset))
            hit_pos = pos + hit_dir * self.data["range"]
            points.append(hit_pos)
        
        # Forward point for pierce weapons
        if self.data.get("special") == "pierce":
            forward = pos + direction * (self.data["range"] + 20)
            points.append(forward)
        
        return points
    
    def get_special_effect(self):
        """Get special effect info if any"""
        return self.data.get("special"), self.data.get(f"{self.data.get('special')}_duration") or self.data.get(f"{self.data.get('special')}_distance")


class WeaponTrail:
    """Visual trail effect for weapon swings"""
    def __init__(self, weapon_type):
        self.weapon = Weapon(weapon_type)
        self.active = False
        self.points = []
        self.lifetime = 0.3
        self.timer = 0
        self.color = self.weapon.data["color"]
    
    def start(self, pos, direction):
        """Start trail from weapon swing"""
        self.active = True
        self.timer = self.lifetime
        self.points = []
        
        # Generate arc points
        arc = math.radians(self.weapon.get_arc())
        steps = 12
        
        for i in range(steps):
            t = i / (steps - 1)
            angle_offset = arc * (t - 0.5)
            swing_dir = direction.rotate(math.degrees(angle_offset))
            
            point_pos = pos + swing_dir * self.weapon.get_range()
            self.points.append({
                "pos": point_pos,
                "width": 4 + math.sin(t * math.pi) * 4  # Thicker in middle
            })
    
    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.active = False
    
    def draw(self, surface, camera_offset):
        if not self.active or len(self.points) < 2:
            return
        
        alpha = int(255 * (self.timer / self.lifetime))
        
        for i in range(len(self.points) - 1):
            p1 = self.points[i]
            p2 = self.points[i + 1]
            
            x1 = int(p1["pos"].x - camera_offset.x)
            y1 = int(p1["pos"].y - camera_offset.y)
            x2 = int(p2["pos"].x - camera_offset.x)
            y2 = int(p2["pos"].y - camera_offset.y)
            
            width = int(p1["width"] * (self.timer / self.lifetime))
            
            # Draw segment
            trail_color = (*self.color[:3], alpha // 2)
            pygame.draw.line(surface, trail_color, (x1, y1), (x2, y2), width)
            
            # Core line
            core_color = (255, 255, 255, alpha)
            pygame.draw.line(surface, core_color, (x1, y1), (x2, y2), max(1, width // 3))


def get_weapon_choices(unlocked_weapons=None):
    """Get available weapon choices for player selection"""
    if unlocked_weapons is None:
        unlocked_weapons = ["sword"]
    
    choices = []
    for weapon_id in unlocked_weapons:
        if weapon_id in WEAPON_TYPES:
            choices.append({
                "id": weapon_id,
                "data": WEAPON_TYPES[weapon_id]
            })
    
    return choices
