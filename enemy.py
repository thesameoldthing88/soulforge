"""
Soulforge - Enemy System
"""

import pygame
import random
import math
from pygame.math import Vector2
from utils import *


# ---- Enemy sprite cache -------------------------------------------------------

_ENEMY_SPRITE_CACHE = {}


def _shade(color, delta):
    return tuple(max(0, min(255, c + delta)) for c in color[:3])


def _draw_oval_shadow(surf, cx, cy, size):
    sh = pygame.Surface((size * 2, size), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 110), (0, 0, size * 2, size))
    surf.blit(sh, (cx - size, cy - size // 2))


def _make_peasant_sprite(size, color, elite=False):
    """Hollow peasant — hunched figure in tattered cloak."""
    w = h = size + 24
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2 + 4
    _draw_oval_shadow(surf, cx, h - 8, size // 2 + 2)
    # Cloak body (trapezoid-ish via polygon)
    cloak = _shade(color, -10)
    cloak_hi = _shade(color, 18)
    body_pts = [
        (cx - size // 2, cy + size // 2),
        (cx - size // 3, cy - size // 3),
        (cx + size // 3, cy - size // 3),
        (cx + size // 2, cy + size // 2),
    ]
    pygame.draw.polygon(surf, cloak, body_pts)
    pygame.draw.polygon(surf, _shade(color, 6), body_pts, 0)
    # Tattered hem
    for i in range(5):
        x = cx - size // 2 + i * (size // 4)
        pygame.draw.polygon(surf, cloak,
                            [(x, cy + size // 2 - 2),
                             (x + 4, cy + size // 2 + 6),
                             (x + 8, cy + size // 2 - 2)])
    # Arms
    pygame.draw.line(surf, cloak_hi, (cx - size // 3, cy - size // 5),
                     (cx - size // 2 - 2, cy + size // 4), max(3, size // 6))
    pygame.draw.line(surf, cloak_hi, (cx + size // 3, cy - size // 5),
                     (cx + size // 2 + 2, cy + size // 4), max(3, size // 6))
    # Hooded head
    head_r = max(5, size // 3)
    pygame.draw.circle(surf, _shade(color, -25), (cx, cy - size // 3), head_r + 1)
    # Glowing eyes
    eye_y = cy - size // 3
    pygame.draw.circle(surf, (240, 200, 80), (cx - head_r // 2, eye_y), 2)
    pygame.draw.circle(surf, (240, 200, 80), (cx + head_r // 2, eye_y), 2)
    if elite:
        pygame.draw.circle(surf, COLOR_GOLD, (cx, cy - size // 3), head_r + 4, 2)
    return surf


def _make_archer_sprite(size, color, elite=False):
    """Cursed archer — taller, with bow."""
    w = h = size + 28
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2 + 4
    _draw_oval_shadow(surf, cx, h - 8, size // 2 + 2)
    body = _shade(color, -10)
    # Body
    body_rect = pygame.Rect(cx - size // 3, cy - size // 4, int(size / 1.5), size // 2 + 4)
    pygame.draw.rect(surf, body, body_rect, border_radius=3)
    pygame.draw.rect(surf, _shade(color, 18), body_rect, 1, border_radius=3)
    # Hood / head
    head_r = max(5, size // 3)
    pygame.draw.circle(surf, _shade(color, -25), (cx, cy - size // 3), head_r + 1)
    pygame.draw.circle(surf, (220, 60, 50), (cx, cy - size // 3 + 1), 2)  # single red eye
    # Bow (curved arc)
    bow_color = (90, 60, 35)
    bow_rect = pygame.Rect(cx + size // 3, cy - size // 3, size // 2, size + 6)
    pygame.draw.arc(surf, bow_color, bow_rect, math.radians(-80), math.radians(80), 3)
    # Bow string
    pygame.draw.line(surf, (200, 200, 180),
                     (bow_rect.left + 2, bow_rect.top + 4),
                     (bow_rect.left + 2, bow_rect.bottom - 4), 1)
    # Arrow nocked
    pygame.draw.line(surf, (160, 130, 90),
                     (bow_rect.left + 2, bow_rect.centery),
                     (bow_rect.left - size // 3, bow_rect.centery), 2)
    if elite:
        pygame.draw.circle(surf, COLOR_GOLD, (cx, cy - size // 3), head_r + 4, 2)
    return surf


def _make_knight_sprite(size, color, elite=False):
    """Knight elite — armored block with helmet, shield, and sword."""
    w = h = size + 32
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2 + 4
    _draw_oval_shadow(surf, cx, h - 6, size // 2 + 4)
    # Plate body
    plate = _shade(color, -8)
    plate_hi = _shade(color, 25)
    body_rect = pygame.Rect(cx - size // 2, cy - size // 3, size, int(size / 1.2))
    pygame.draw.rect(surf, plate, body_rect, border_radius=4)
    pygame.draw.rect(surf, plate_hi, body_rect, 2, border_radius=4)
    # Belt
    pygame.draw.rect(surf, (50, 35, 22),
                     (body_rect.x, body_rect.centery + 2, body_rect.width, 4))
    # Pauldrons
    pygame.draw.circle(surf, plate_hi, (body_rect.left + 2, body_rect.top + 4), max(4, size // 7))
    pygame.draw.circle(surf, plate_hi, (body_rect.right - 2, body_rect.top + 4), max(4, size // 7))
    # Helmet
    helm_r = max(7, size // 3)
    helm_y = cy - size // 2
    pygame.draw.circle(surf, _shade(color, 8), (cx, helm_y), helm_r)
    pygame.draw.circle(surf, plate_hi, (cx - 2, helm_y - 2), helm_r - 3)
    # Visor slit
    pygame.draw.rect(surf, (10, 10, 10), (cx - helm_r // 2, helm_y - 1, helm_r, 3))
    # Plume on elites
    if elite:
        pygame.draw.polygon(surf, (200, 60, 60),
                            [(cx, helm_y - helm_r - 6), (cx + 4, helm_y - helm_r),
                             (cx, helm_y - helm_r), (cx - 4, helm_y - helm_r)])
    # Shield (left)
    pygame.draw.ellipse(surf, (90, 90, 110),
                        (body_rect.left - 8, body_rect.top + 4, 10, body_rect.height - 6))
    pygame.draw.ellipse(surf, (140, 140, 160),
                        (body_rect.left - 8, body_rect.top + 4, 10, body_rect.height - 6), 1)
    # Sword (right)
    pygame.draw.line(surf, (220, 220, 230),
                     (body_rect.right + 2, body_rect.top + 6),
                     (body_rect.right + 2, body_rect.bottom + 4), 3)
    pygame.draw.line(surf, (90, 60, 30),
                     (body_rect.right - 1, body_rect.bottom + 2),
                     (body_rect.right + 5, body_rect.bottom + 2), 3)
    return surf


def _make_abyss_sprite(size, color, elite=False):
    """Abyss spawn — gangly, pulsing eldritch thing."""
    w = h = size + 26
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, h // 2 + 4
    _draw_oval_shadow(surf, cx, h - 6, size // 2)
    # Body — irregular pulsing blob
    body = _shade(color, -10)
    body_hi = _shade(color, 30)
    pts = []
    for i in range(8):
        ang = i * (math.pi * 2 / 8)
        r = size // 2 + (3 if i % 2 == 0 else -2)
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(surf, body, pts)
    pygame.draw.polygon(surf, body_hi, pts, 1)
    # Single big eye
    eye_r = max(4, size // 4)
    pygame.draw.circle(surf, (240, 230, 220), (cx, cy - 2), eye_r)
    pygame.draw.circle(surf, (40, 10, 10), (cx, cy - 2), eye_r - 2)
    pygame.draw.circle(surf, (255, 255, 255), (cx + 1, cy - 3), 1)
    # Tendrils
    for ox in (-size // 2, -size // 4, size // 4, size // 2):
        pygame.draw.line(surf, body, (cx + ox, cy + size // 4),
                         (cx + ox + (ox // 2), cy + size // 2 + 2), 2)
    if elite:
        # Pulsing aura ring
        pygame.draw.circle(surf, COLOR_PURPLE, (cx, cy), size // 2 + 4, 2)
    return surf


_ENEMY_SPRITE_BUILDERS = {
    "hollow_peasant": _make_peasant_sprite,
    "cursed_archer": _make_archer_sprite,
    "knight_elite": _make_knight_sprite,
    "abyss_spawn": _make_abyss_sprite,
}


def get_enemy_sprite(enemy_type, size, color, elite):
    key = (enemy_type, size, color, bool(elite))
    if key not in _ENEMY_SPRITE_CACHE:
        builder = _ENEMY_SPRITE_BUILDERS.get(enemy_type, _make_peasant_sprite)
        _ENEMY_SPRITE_CACHE[key] = builder(size, color, elite=elite)
    return _ENEMY_SPRITE_CACHE[key]


def get_enemy_hit_sprite(enemy_type, size, color, elite):
    """White-flashed version of an enemy sprite (cached)."""
    key = ("hit", enemy_type, size, color, bool(elite))
    if key not in _ENEMY_SPRITE_CACHE:
        base = get_enemy_sprite(enemy_type, size, color, elite).copy()
        flash = pygame.Surface(base.get_size(), pygame.SRCALPHA)
        flash.fill((255, 255, 255, 180))
        base.blit(flash, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # Rebuild as additive over the original
        out = get_enemy_sprite(enemy_type, size, color, elite).copy()
        out.blit(flash, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        _ENEMY_SPRITE_CACHE[key] = out
    return _ENEMY_SPRITE_CACHE[key]


# ------------------------------------------------------------------------------


class Enemy:
    def __init__(self, pos, enemy_type, difficulty_level=1):
        self.pos = Vector2(pos)
        self.vel = Vector2(0, 0)
        self.type = enemy_type
        self.difficulty_level = difficulty_level
        
        # Base stats by type
        stats = ENEMY_TYPES.get(enemy_type, ENEMY_TYPES["hollow_peasant"])
        
        # Scale with difficulty
        scale_mult = 1 + (difficulty_level - 1) * 0.2
        
        self.max_hp = int(stats["hp"] * scale_mult)
        self.hp = self.max_hp
        self.damage = int(stats["damage"] * scale_mult)
        self.speed = stats["speed"] * scale_mult
        self.size = stats["size"]
        self.color = stats["color"]
        self.behavior = stats["behavior"]
        self.soul_value = int(stats["souls"] * scale_mult)
        self.xp_value = stats["xp"]
        
        # Elite modifiers
        self.is_elite = random.random() < min(0.1 + (difficulty_level - 1) * 0.05, 0.4)
        if self.is_elite:
            self.max_hp = int(self.max_hp * 1.5)
            self.hp = self.max_hp
            self.damage = int(self.damage * 1.3)
            self.speed *= 1.2
            self.soul_value *= 2
            self.xp_value *= 2
            self.color = stats["elite_color"]
        
        # Combat state
        self.attack_cooldown = Cooldown(stats["attack_cooldown"])
        self.attack_range = stats["attack_range"]
        self.attack_timer = 0
        self.is_attacking = False
        self.windup_timer = 0
        self.windup_duration = stats.get("windup", 0.5)
        
        # AI state
        self.state = "chase"  # chase, attack, retreat, windup
        self.target = None
        self.avoidance_radius = self.size * 1.5
        self.detection_range = 500
        
        # Animation
        self.anim_timer = 0
        self.anim_frame = 0
        self.hit_flash = 0
        
        # Status effects
        self.burning = 0
        self.slowed = 0
        
        self.rect = pygame.Rect(self.pos.x - self.size//2, self.pos.y - self.size//2,
                               self.size, self.size)
        self.alive = True
    
    def update(self, dt, player, other_enemies, walls):
        """Update enemy AI and movement"""
        self.target = player
        
        # Update status effects
        if self.burning > 0:
            self.burning -= dt
            self.take_damage(2 * dt)
        if self.slowed > 0:
            self.slowed -= dt
        
        # Update cooldowns
        self.attack_cooldown.update(dt)
        
        # Update animation
        self.anim_timer += dt
        if self.anim_timer > 0.15:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4
        
        if self.hit_flash > 0:
            self.hit_flash -= dt
        
        # Run AI behavior
        if self.behavior == "melee_chase":
            self.behavior_melee_chase(dt, player, other_enemies)
        elif self.behavior == "ranged_kite":
            self.behavior_ranged_kite(dt, player, other_enemies)
        elif self.behavior == "shield_charge":
            self.behavior_shield_charge(dt, player, other_enemies)
        elif self.behavior == "swarm":
            self.behavior_swarm(dt, player, other_enemies)
        
        # Movement
        self.apply_movement(dt)
        
        # Wall collision
        self.handle_wall_collision(walls)
        
        # Update rect
        self.rect.center = self.pos
    
    def behavior_melee_chase(self, dt, player, other_enemies):
        """Standard chase and attack behavior with improved separation"""
        dist = distance(self.pos, player.pos)
        
        if self.is_attacking:
            # During attack animation
            self.vel *= 0.1  # Slow down during attack
        elif self.windup_timer > 0:
            # Windup phase
            self.windup_timer -= dt
            self.vel *= 0.3
            if self.windup_timer <= 0:
                self.execute_attack()
        elif dist <= self.attack_range and self.attack_cooldown.ready():
            # Start windup
            self.windup_timer = self.windup_duration
        else:
            # Chase player
            direction = normalize_vector(player.pos - self.pos)
            
            # ENHANCED SEPARATION - better crowd control
            separation = Vector2(0, 0)
            alignment = Vector2(0, 0)
            cohesion = Vector2(0, 0)
            
            neighbors = 0
            for other in other_enemies:
                if other is not self and other.alive:
                    diff = self.pos - other.pos
                    dist_to_other = diff.length()
                    
                    if dist_to_other < self.avoidance_radius * 2:
                        # Separation - avoid crowding
                        if dist_to_other < self.avoidance_radius:
                            force = (self.avoidance_radius - dist_to_other) / self.avoidance_radius
                            separation += normalize_vector(diff) * force * 2.0
                        
                        # Alignment - move similar to neighbors
                        alignment += other.vel
                        
                        # Cohesion - move toward group center
                        cohesion += other.pos
                        neighbors += 1
            
            if neighbors > 0:
                alignment = normalize_vector(alignment / neighbors) * 0.5
                cohesion = normalize_vector((cohesion / neighbors) - self.pos) * 0.3
            
            # Combine forces
            separation *= 1.5  # Strong separation
            direction += separation + alignment + cohesion
            direction = normalize_vector(direction)
            
            speed_mult = 0.5 if self.slowed > 0 else 1.0
            self.vel = direction * self.speed * speed_mult
    
    def behavior_ranged_kite(self, dt, player, other_enemies):
        """Keep distance and shoot"""
        dist = distance(self.pos, player.pos)
        
        if self.is_attacking:
            self.vel *= 0.1
        elif self.windup_timer > 0:
            self.windup_timer -= dt
            self.vel *= 0.3
            if self.windup_timer <= 0:
                self.execute_ranged_attack()
        elif dist <= self.attack_range and self.attack_cooldown.ready():
            self.windup_timer = self.windup_duration
        else:
            direction = normalize_vector(player.pos - self.pos)
            
            if dist < self.attack_range - 50:
                # Too close, retreat
                direction = -direction
            elif dist > self.attack_range + 50:
                # Too far, approach
                pass
            else:
                # Good distance, strafe
                direction = Vector2(-direction.y, direction.x)
            
            # Avoid other enemies
            avoid = Vector2(0, 0)
            for other in other_enemies:
                if other is not self:
                    diff = self.pos - other.pos
                    if diff.length() < self.avoidance_radius:
                        avoid += normalize_vector(diff) * 0.5
            
            direction = normalize_vector(direction + avoid * 0.3)
            self.vel = direction * self.speed
    
    def behavior_shield_charge(self, dt, player, other_enemies):
        """Charge at player with brief windup"""
        dist = distance(self.pos, player.pos)
        
        if self.is_attacking:
            # Charging
            self.charge_timer -= dt
            if self.charge_timer <= 0:
                self.is_attacking = False
        elif self.windup_timer > 0:
            # Windup
            self.windup_timer -= dt
            self.vel *= 0.2
            if self.windup_timer <= 0:
                # Start charge
                self.is_attacking = True
                self.charge_timer = 0.8
                direction = normalize_vector(player.pos - self.pos)
                self.vel = direction * self.speed * 3
        elif dist <= 200 and self.attack_cooldown.ready():
            self.windup_timer = 0.4
        else:
            # Move toward player
            direction = normalize_vector(player.pos - self.pos)
            self.vel = direction * self.speed
    
    def behavior_swarm(self, dt, player, other_enemies):
        """Fast, fragile swarm behavior"""
        dist = distance(self.pos, player.pos)
        
        if dist <= self.attack_range and self.attack_cooldown.ready():
            # Fast attack, minimal windup
            self.windup_timer = 0.2
            if self.windup_timer <= 0:
                self.execute_attack()
        
        # Fast chase
        direction = normalize_vector(player.pos - self.pos)
        self.vel = direction * self.speed
    
    def apply_movement(self, dt):
        """Apply velocity to position"""
        self.pos += self.vel * dt
        
        # Clamp to world
        self.pos.x = clamp(self.pos.x, self.size//2, WORLD_WIDTH - self.size//2)
        self.pos.y = clamp(self.pos.y, self.size//2, WORLD_HEIGHT - self.size//2)
    
    def handle_wall_collision(self, walls):
        """Simple wall collision"""
        test_rect = self.rect.copy()
        test_rect.center = self.pos
        
        for wall in walls:
            if test_rect.colliderect(wall):
                # Push out
                dx = self.pos.x - wall.centerx
                dy = self.pos.y - wall.centery
                
                if abs(dx) > abs(dy):
                    if dx > 0:
                        self.pos.x = wall.right + self.size//2
                    else:
                        self.pos.x = wall.left - self.size//2
                    self.vel.x = 0
                else:
                    if dy > 0:
                        self.pos.y = wall.bottom + self.size//2
                    else:
                        self.pos.y = wall.top - self.size//2
                    self.vel.y = 0
    
    def execute_attack(self):
        """Execute melee attack at end of windup"""
        self.is_attacking = True
        self.attack_timer = 0.3
        self.attack_cooldown.start()
    
    def execute_ranged_attack(self):
        """Execute ranged attack"""
        self.is_attacking = True
        self.attack_timer = 0.2
        self.attack_cooldown.start()
        # Returns a projectile that the manager will handle
    
    def get_attack_hitbox(self):
        """Get attack hitbox if currently attacking"""
        if not self.is_attacking or self.attack_timer <= 0:
            return None
        
        # Simple circular hitbox in front
        if self.target:
            direction = normalize_vector(self.target.pos - self.pos)
            hit_center = self.pos + direction * (self.size + 15)
            return hit_center, 25  # center, radius
        return None
    
    def get_projectile(self):
        """Create projectile data for ranged enemies"""
        if not self.is_attacking or "ranged" not in self.behavior:
            return None
        
        direction = normalize_vector(self.target.pos - self.pos)
        return {
            "pos": self.pos.copy(),
            "vel": direction * 300,
            "damage": self.damage,
            "color": self.color,
            "size": 8,
            "lifetime": 2.0
        }
    
    def take_damage(self, amount, source_pos=None, particles=None, damage_numbers=None, shake=None, is_critical=False):
        """Take damage with visual effects"""
        old_hp = self.hp
        self.hp -= amount
        self.hit_flash = 0.15
        
        # Calculate knockback direction
        if source_pos is not None:
            knock_dir = normalize_vector(self.pos - source_pos)
        else:
            knock_dir = Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
        
        # Apply knockback
        knockback_force = 50 if is_critical else 30
        if self.is_elite:
            knockback_force *= 0.5  # Elites resist knockback
        self.vel += knock_dir * knockback_force
        
        # Spawn effects
        if particles:
            particles.emit_hit_sparks(self.pos, knock_dir, self.color, intensity=0.8, is_critical=is_critical)
            if is_critical:
                # Blood spray for crits
                particles.emit_blood_spray(self.pos, knock_dir, count=8)
        
        if damage_numbers is not None:
            damage_numbers.append(DamageNumber(amount, self.pos + Vector2(0, -self.size), is_critical=is_critical))
        
        if shake and is_critical:
            shake.add_shake(0.15, 0.3)
        
        if self.hp <= 0:
            self.alive = False
            # Death explosion effect
            if particles:
                particles.emit_death_burst(self.pos, self.color, size=self.size, count=12)
                # Blood splatter for satisfying death
                particles.emit_blood_spray(self.pos, -knock_dir, count=15)
                # Persistent blood pool on ground
                pool_size = self.size * 0.6 if not self.is_elite else self.size * 0.9
                particles.emit_blood_pool(self.pos, size=int(pool_size))
    
    def apply_elemental(self, element):
        """Apply elemental effect"""
        if element == "fire":
            self.burning = 3.0
        elif element == "frost":
            self.slowed = 3.0
        elif element == "lightning":
            self.hp -= self.max_hp * 0.1  # Chain damage - no effects for DoT
            self.hit_flash = 0.1
    
    def draw(self, surface, camera_offset):
        """Draw enemy - uses surface dimensions for culling"""
        screen_pos = (self.pos.x - camera_offset.x, self.pos.y - camera_offset.y)

        # Get surface dimensions for proper culling
        surface_width = surface.get_width()
        surface_height = surface.get_height()

        # Check if on screen
        if screen_pos[0] < -100 or screen_pos[0] > surface_width + 100:
            return
        if screen_pos[1] < -100 or screen_pos[1] > surface_height + 100:
            return

        # Body bob from anim cycle
        bob = math.sin(self.anim_timer * 6) * 1.5
        if self.hit_flash > 0:
            sprite = get_enemy_hit_sprite(self.type, self.size, self.color, self.is_elite)
        else:
            sprite = get_enemy_sprite(self.type, self.size, self.color, self.is_elite)

        sprite_x = int(screen_pos[0] - sprite.get_width() // 2)
        sprite_y = int(screen_pos[1] - sprite.get_height() // 2 + bob)
        surface.blit(sprite, (sprite_x, sprite_y))

        # Burning effect — flickering orange tint
        if self.burning > 0:
            flame = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            flicker = 60 + random.randint(-20, 20)
            flame.fill((255, 100, 0, flicker))
            surface.blit(flame, (sprite_x, sprite_y), special_flags=pygame.BLEND_RGBA_ADD)

        # Slowed effect — cyan tint
        if self.slowed > 0:
            chill = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            chill.fill((100, 200, 255, 50))
            surface.blit(chill, (sprite_x, sprite_y), special_flags=pygame.BLEND_RGBA_ADD)

        # Health bar for elites and damaged enemies
        if self.is_elite or self.hp < self.max_hp:
            hp_pct = self.hp / self.max_hp
            bar_width = self.size + 4
            bar_height = 4
            bar_x = screen_pos[0] - bar_width // 2
            bar_y = sprite_y - 4
            # Background panel with shadow
            pygame.draw.rect(surface, (0, 0, 0, 200),
                             (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2))
            pygame.draw.rect(surface, COLOR_DARK_GRAY,
                             (bar_x, bar_y, bar_width, bar_height))
            hp_color = COLOR_RED if hp_pct < 0.3 else (
                COLOR_YELLOW if hp_pct < 0.6 else COLOR_GREEN)
            pygame.draw.rect(surface, hp_color,
                             (bar_x, bar_y, int(bar_width * hp_pct), bar_height))
            if self.is_elite:
                pygame.draw.rect(surface, COLOR_GOLD,
                                 (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2), 1)
        
        # Attack windup indicator
        if self.windup_timer > 0:
            progress = 1 - (self.windup_timer / self.windup_duration)
            radius = int(10 + progress * 10)
            telegraph_y = int(sprite_y - 6)
            pygame.draw.circle(surface, COLOR_ORANGE, (int(screen_pos[0]), telegraph_y), radius, 2)

            # Telegraph beam for ranged enemies
            if self.behavior == "ranged_kite" and self.target:
                # Draw line showing where projectile will go
                beam_end = self.target.pos - camera_offset
                start_pos = (int(screen_pos[0]), int(screen_pos[1]))
                end_pos = (int(beam_end.x), int(beam_end.y))
                
                # Pulsing opacity based on progress
                alpha = int(100 + progress * 155)
                beam_color = (255, 50, 50, alpha)  # Red warning
                
                # Draw dashed line
                dx = end_pos[0] - start_pos[0]
                dy = end_pos[1] - start_pos[1]
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 0:
                    steps = int(dist / 10)
                    for i in range(0, steps, 2):  # Every other step for dashed
                        t1 = i / steps
                        t2 = min((i + 1) / steps, 1.0)
                        x1 = int(start_pos[0] + dx * t1)
                        y1 = int(start_pos[1] + dy * t1)
                        x2 = int(start_pos[0] + dx * t2)
                        y2 = int(start_pos[1] + dy * t2)
                        pygame.draw.line(surface, (255, 100, 100), (x1, y1), (x2, y2), 2)
                
                # Draw target reticle on player
                pygame.draw.circle(surface, (255, 0, 0, 50), end_pos, 15, 2)


# Enemy type definitions
ENEMY_TYPES = {
    "hollow_peasant": {
        "hp": 30,
        "damage": 10,
        "speed": 80,
        "size": 20,
        "color": (120, 100, 80),
        "elite_color": (140, 100, 60),
        "behavior": "melee_chase",
        "attack_range": 35,
        "attack_cooldown": 1.5,
        "windup": 0.5,
        "souls": 5,
        "xp": 10
    },
    "cursed_archer": {
        "hp": 25,
        "damage": 8,
        "speed": 70,
        "size": 18,
        "color": (80, 120, 80),
        "elite_color": (100, 140, 80),
        "behavior": "ranged_kite",
        "attack_range": 250,
        "attack_cooldown": 2.0,
        "windup": 0.8,
        "souls": 8,
        "xp": 15
    },
    "knight_elite": {
        "hp": 80,
        "damage": 20,
        "speed": 60,
        "size": 28,
        "color": (100, 100, 120),
        "elite_color": (130, 130, 150),
        "behavior": "shield_charge",
        "attack_range": 180,
        "attack_cooldown": 3.0,
        "windup": 0.4,
        "souls": 20,
        "xp": 35
    },
    "abyss_spawn": {
        "hp": 15,
        "damage": 12,
        "speed": 140,
        "size": 16,
        "color": (140, 80, 160),
        "elite_color": (180, 100, 200),
        "behavior": "swarm",
        "attack_range": 25,
        "attack_cooldown": 0.8,
        "windup": 0.2,
        "souls": 3,
        "xp": 8
    }
}


class EnemyManager:
    """Manages all enemies and spawning"""
    def __init__(self, difficulty_level=1):
        self.enemies = []
        self.projectiles = []
        self.difficulty_level = difficulty_level
        
        # Spawning
        self.spawn_timer = 0
        self.spawn_interval = 2.0
        self.max_enemies = 30
        
        # Wave management
        self.wave_timer = 0
        self.wave_duration = 30.0
        self.current_wave = 1
        
        # Floating texts
        self.floating_texts = []
        
    def increase_difficulty(self, level):
        """Increase difficulty level"""
        self.difficulty_level = level
        self.spawn_interval = max(0.5, 2.0 - (level - 1) * 0.15)
        self.max_enemies = min(100, 30 + level * 15)
    
    def update(self, dt, player, camera_offset, particles=None, shake=None, damage_numbers=None, hit_stop=None, walls=None, pickups=None):
        """Update all enemies with visual effects"""
        # Spawn enemies
        self.handle_spawning(dt, player, None, 0)

        if walls is None:
            walls = []

        # Update enemies
        enemies_to_remove = []
        for enemy in self.enemies:
            enemy.update(dt, player, self.enemies, walls)

            # Check enemy death
            if not enemy.alive:
                # Spawn loot drops at the death site
                if pickups is not None:
                    pickups.spawn_soul(enemy.pos, enemy.soul_value)
                    # Elites have a chance to drop health/stamina
                    if enemy.is_elite:
                        if random.random() < 0.35:
                            pickups.spawn_health(enemy.pos, amount=25)
                        if random.random() < 0.25:
                            pickups.spawn_stamina(enemy.pos, amount=40)
                player.gain_xp(enemy.xp_value)
                player.kills += 1
                enemies_to_remove.append(enemy)
                continue
            
            # Check attack on player
            if enemy.is_attacking:
                hitbox = enemy.get_attack_hitbox()
                if hitbox:
                    center, radius = hitbox
                    if distance(center, player.pos) < radius + player.size//2:
                        damage = enemy.damage
                        
                        # Hit player with effects
                        taken = player.take_damage(damage, particles=particles)
                        
                        if particles and taken > 0:
                            # Blood effect when player is hit
                            hit_dir = normalize_vector(player.pos - enemy.pos)
                            particles.emit_blood_spray(player.pos, hit_dir, count=5)
                        
                        if hit_stop and taken > 0:
                            hit_stop.trigger(0.05)  # Brief freeze on player hit
                        
                        if damage_numbers and taken > 0:
                            damage_numbers.append(DamageNumber(taken, player.pos, is_heal=False))
                        
                        enemy.is_attacking = False
                
                # Ranged projectiles
                if "ranged" in enemy.behavior:
                    proj = enemy.get_projectile()
                    if proj:
                        self.projectiles.append(proj)
        
        # Remove dead enemies
        for enemy in enemies_to_remove:
            if enemy in self.enemies:
                self.enemies.remove(enemy)
        
        # Update projectiles
        self.update_projectiles(dt, player)
        
        # Update floating texts
        for text in self.floating_texts[:]:
            text.update(dt)
            if not text.alive:
                self.floating_texts.remove(text)
    
    def update_projectiles(self, dt, player):
        """Update enemy projectiles"""
        for proj in self.projectiles[:]:
            proj["pos"] += proj["vel"] * dt
            proj["lifetime"] -= dt
            
            # Check collision with player
            if distance(proj["pos"], player.pos) < player.size//2 + proj["size"]:
                player.take_damage(proj["damage"])
                if proj in self.projectiles:
                    self.projectiles.remove(proj)
                continue
            
            # Remove if expired
            if proj["lifetime"] <= 0:
                if proj in self.projectiles:
                    self.projectiles.remove(proj)
    
    def handle_spawning(self, dt, player, world, run_time):
        """Handle enemy spawning based on difficulty"""
        self.spawn_timer += dt
        
        # Determine spawn pool based on run time/current zone
        pool = ["hollow_peasant"] * 5
        
        if self.difficulty_level >= 2:
            pool.append("cursed_archer")
        if self.difficulty_level >= 3:
            pool.append("knight_elite")
        if self.difficulty_level >= 4:
            pool.append("abyss_spawn")
        
        spawn_count = min(3 + self.difficulty_level, 10)
        
        if self.spawn_timer >= self.spawn_interval and len(self.enemies) < self.max_enemies:
            self.spawn_timer = 0
            self.spawn_wave(player, pool, spawn_count)
    
    def spawn_wave(self, player, pool, count):
        """Spawn a wave of enemies with collision checking"""
        max_attempts = 5  # Try to find a valid spawn position
        
        for _ in range(count):
            spawn_pos = None
            
            # Try to find a valid spawn position
            for attempt in range(max_attempts):
                angle = random.uniform(0, math.pi * 2)
                distance_min = 500  # Minimum distance from player
                distance_max = min(600 + self.difficulty_level * 50, 900)  # Further as difficulty increases
                distance_range = random.uniform(distance_min, distance_max)
                
                test_pos = Vector2(
                    player.pos.x + math.cos(angle) * distance_range,
                    player.pos.y + math.sin(angle) * distance_range
                )
                
                # Clamp to world
                test_pos.x = clamp(test_pos.x, 100, WORLD_WIDTH - 100)
                test_pos.y = clamp(test_pos.y, 100, WORLD_HEIGHT - 100)
                
                # Check if position is valid (not too close to player, not inside wall)
                if distance(test_pos, player.pos) >= distance_min:
                    spawn_pos = test_pos
                    break
            
            if spawn_pos is None:
                spawn_pos = Vector2(
                    clamp(player.pos.x + random.choice([-600, 600]), 100, WORLD_WIDTH - 100),
                    clamp(player.pos.y + random.choice([-600, 600]), 100, WORLD_HEIGHT - 100)
                )
            
            enemy_type = random.choice(pool)
            enemy = Enemy(spawn_pos, enemy_type, self.difficulty_level)
            self.enemies.append(enemy)
    
    def clear_enemies(self):
        """Clear all enemies (for zone transitions)"""
        self.enemies.clear()
        self.projectiles.clear()
    
    def draw(self, surface, camera_offset):
        """Draw all enemies"""
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(surface, camera_offset)
        
        # Draw projectiles
        for proj in self.projectiles:
            screen_pos = (proj["pos"].x - camera_offset.x, proj["pos"].y - camera_offset.y)
            pygame.draw.circle(surface, proj["color"], (int(screen_pos[0]), int(screen_pos[1])),
                             proj["size"])
            # Trail
            pygame.draw.circle(surface, (*proj["color"][:3], 128), 
                             (int(screen_pos[0] - proj["vel"].x * 0.01),
                              int(screen_pos[1] - proj["vel"].y * 0.01)),
                             proj["size"] * 0.7)
        
        # Draw floating texts
        for text in self.floating_texts:
            text.draw(surface, camera_offset)


# Define COLOR_BROWN for archer detail
COLOR_BROWN = (139, 119, 101)
