"""
Soulforge - Player System
"""

import pygame
import math
from pygame.math import Vector2
from utils import *
from weapons import Weapon, WeaponTrail


class PlayerAvatar:
    """Top-down beat-up knight: fixed body silhouette + aim-rotated sword & shield.

    Replaces the old 8-directional 'sausage' rig that stretched the torso toward
    the cursor. The body is a single rendered image (always the same orientation,
    viewed from above), with sword and shield rotated each frame to match aim.
    """

    # Player-facing color palette — beat-up, dim, blood-stained
    PLATE_DARK   = (38, 44, 56)
    PLATE_MID    = (68, 78, 96)
    PLATE_HI     = (118, 132, 158)
    PLATE_DENT   = (20, 22, 28)
    CLOAK_DARK   = (52, 22, 22)
    CLOAK_MID    = (92, 44, 38)
    CLOAK_TEAR   = (32, 14, 14)
    LEATHER      = (60, 40, 22)
    BLOOD        = (140, 24, 24)
    BLOOD_DARK   = (70, 12, 12)
    GOLD_DULL    = (130, 100, 50)
    BLADE        = (210, 210, 220)
    BLADE_HI     = (250, 250, 255)
    HILT         = (90, 60, 30)
    POMMEL       = (140, 100, 50)

    def __init__(self, size=48):
        self.size = size
        self.body_normal = self._build_body()
        self.body_hurt = self._tint_red(self.body_normal)
        self.sword = self._build_sword()
        self.shield = self._build_shield()

    # ---- Body ---------------------------------------------------------------

    def _build_body(self):
        """A single top-down view of the beat-up knight."""
        s = self.size
        sz = s + 18
        surf = pygame.Surface((sz, sz), pygame.SRCALPHA)
        cx, cy = sz // 2, sz // 2

        # Soft ground shadow
        shadow = pygame.Surface((sz, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 130),
                            (4, 0, sz - 8, 14))
        surf.blit(shadow, (0, cy + s // 4 - 2))

        # Tattered cloak — irregular polygon spread around the body
        cloak_pts = []
        # Deterministic-looking irregularity
        radii = [s // 2 + 4, s // 2 - 2, s // 2 + 6, s // 2,
                 s // 2 - 4, s // 2 + 5, s // 2 - 1, s // 2 + 3,
                 s // 2 - 3, s // 2 + 7, s // 2 + 1, s // 2 - 2,
                 s // 2 + 4, s // 2 - 5, s // 2 + 2, s // 2 - 1]
        for i in range(16):
            angle = math.pi * 2 * i / 16
            r = radii[i]
            cloak_pts.append((cx + math.cos(angle) * r,
                              cy + math.sin(angle) * r + 1))
        pygame.draw.polygon(surf, self.CLOAK_DARK, cloak_pts)
        # Mid-cloak inset to give some depth
        inner_pts = [(cx + (px - cx) * 0.78, cy + (py - cy) * 0.78)
                     for px, py in cloak_pts]
        pygame.draw.polygon(surf, self.CLOAK_MID, inner_pts)
        # Slash-tear at the back-left
        tear_pts = [
            (cx - s // 2 + 4, cy + s // 4 - 2),
            (cx - s // 2 - 2, cy + s // 4 + 6),
            (cx - s // 4, cy + s // 4 + 4),
            (cx - s // 4 + 2, cy + s // 4 - 4),
        ]
        pygame.draw.polygon(surf, self.CLOAK_TEAR, tear_pts)

        # Plate body (round/oval, smaller than cloak)
        body_r = s // 2 - 6
        # Outer rim
        pygame.draw.circle(surf, self.PLATE_DARK, (cx, cy), body_r + 1)
        # Main plate
        pygame.draw.circle(surf, self.PLATE_MID, (cx, cy), body_r)
        # Subtle highlight on upper-left (light source from upper-left)
        pygame.draw.circle(surf, self.PLATE_HI, (cx - 3, cy - 3), body_r - 3)
        pygame.draw.circle(surf, self.PLATE_MID, (cx - 1, cy - 1), body_r - 5)

        # Chest segment lines
        pygame.draw.line(surf, self.PLATE_DARK,
                         (cx, cy - body_r + 3), (cx, cy + body_r - 3), 1)
        pygame.draw.arc(surf, self.PLATE_DARK,
                        (cx - body_r + 2, cy - body_r + 2,
                         (body_r - 2) * 2, (body_r - 2) * 2),
                        math.radians(220), math.radians(320), 1)

        # Dents (battle damage)
        pygame.draw.circle(surf, self.PLATE_DENT, (cx + 4, cy - 2), 3)
        pygame.draw.circle(surf, self.PLATE_DENT, (cx - 5, cy + 4), 2)
        pygame.draw.circle(surf, self.PLATE_DENT, (cx + 2, cy + 5), 2)
        # Sharp scratch
        pygame.draw.line(surf, self.PLATE_DENT,
                         (cx - body_r + 4, cy - 1), (cx - 2, cy + 4), 1)

        # Belt with pouch
        pygame.draw.rect(surf, self.LEATHER,
                         (cx - body_r + 2, cy + 3, (body_r - 2) * 2, 3))
        pygame.draw.rect(surf, self.GOLD_DULL,
                         (cx - 2, cy + 3, 4, 3))  # buckle

        # Pauldrons — left intact, right cracked
        pygame.draw.circle(surf, self.PLATE_DARK, (cx - body_r + 1, cy - 1), 6)
        pygame.draw.circle(surf, self.PLATE_HI, (cx - body_r, cy - 2), 4)
        pygame.draw.circle(surf, self.PLATE_DARK, (cx + body_r - 1, cy - 1), 6)
        pygame.draw.circle(surf, self.PLATE_MID, (cx + body_r, cy - 2), 4)
        # Crack across right pauldron
        pygame.draw.line(surf, self.PLATE_DENT,
                         (cx + body_r - 3, cy - 4), (cx + body_r + 2, cy + 1), 2)
        pygame.draw.line(surf, self.PLATE_DENT,
                         (cx + body_r - 1, cy - 4), (cx + body_r + 3, cy - 1), 1)

        # Helmet (top-down view): rounded dark dome with cross-shaped slit
        helm_r = body_r - 8
        pygame.draw.circle(surf, (28, 32, 40), (cx, cy - 1), helm_r + 1)
        pygame.draw.circle(surf, (52, 58, 72), (cx - 1, cy - 2), helm_r)
        pygame.draw.circle(surf, (90, 100, 120), (cx - 2, cy - 3), helm_r - 3)
        # Visor cross
        pygame.draw.line(surf, (8, 8, 12),
                         (cx - 4, cy - 1), (cx + 4, cy - 1), 1)
        pygame.draw.line(surf, (8, 8, 12),
                         (cx, cy - 4), (cx, cy + 1), 1)
        # Helmet rim shine
        pygame.draw.arc(surf, (160, 170, 195),
                        (cx - helm_r, cy - helm_r - 1, helm_r * 2, helm_r * 2),
                        math.radians(200), math.radians(290), 1)

        # Blood smears on cloak/armor
        blood_smears = [
            (cx + 5, cy - body_r + 3, 4),
            (cx - 6, cy + body_r - 3, 3),
            (cx + body_r - 1, cy + 1, 3),
            (cx - body_r + 4, cy - body_r + 6, 2),
        ]
        for bx, by, br in blood_smears:
            pygame.draw.circle(surf, self.BLOOD_DARK, (bx, by), br)
            pygame.draw.circle(surf, self.BLOOD, (bx - 1, by - 1), max(1, br - 1))
        # A drip running down the chest
        pygame.draw.line(surf, self.BLOOD_DARK,
                         (cx + 5, cy - body_r + 6), (cx + 5, cy - 1), 1)

        return surf

    def _tint_red(self, base):
        """Returns a copy of `base` with a red hurt tint, preserving alpha."""
        out = base.copy()
        red = pygame.Surface(out.get_size(), pygame.SRCALPHA)
        red.fill((220, 70, 70, 130))
        out.blit(red, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # Add a faint additive flash so it pops
        flash = pygame.Surface(out.get_size(), pygame.SRCALPHA)
        flash.fill((100, 0, 0, 80))
        out.blit(flash, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return out

    # ---- Weapons ------------------------------------------------------------

    def _build_sword(self):
        """Sword sprite: hilt at sprite center, blade extending right.
        Rotated each frame to track aim. Notched and bloodstained."""
        w, h = 56, 16
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2  # hilt anchor

        # Pommel (left of hilt)
        pygame.draw.circle(surf, self.POMMEL, (cx - 9, cy), 4)
        pygame.draw.circle(surf, (200, 160, 80), (cx - 9, cy - 1), 2)

        # Grip
        pygame.draw.line(surf, self.HILT, (cx - 7, cy), (cx, cy), 5)
        # Grip wraps
        for ox in (-5, -3, -1):
            pygame.draw.line(surf, (40, 25, 12),
                             (cx + ox, cy - 2), (cx + ox, cy + 2), 1)

        # Crossguard
        pygame.draw.line(surf, (180, 170, 150),
                         (cx + 1, cy - 6), (cx + 1, cy + 6), 3)
        pygame.draw.line(surf, (220, 215, 200),
                         (cx + 1, cy - 5), (cx + 1, cy - 2), 1)

        # Blade — tapered polygon from cross to tip
        tip_x = w - 2
        blade_pts = [
            (cx + 3, cy - 4),
            (tip_x - 4, cy - 2),
            (tip_x, cy),
            (tip_x - 4, cy + 2),
            (cx + 3, cy + 4),
        ]
        pygame.draw.polygon(surf, self.BLADE, blade_pts)
        # Center fuller (groove)
        pygame.draw.line(surf, (160, 160, 175),
                         (cx + 5, cy), (tip_x - 5, cy), 1)
        # Sharp top edge highlight
        pygame.draw.line(surf, self.BLADE_HI,
                         (cx + 4, cy - 3), (tip_x - 5, cy - 1), 1)

        # Battle scars on the blade
        pygame.draw.line(surf, (110, 110, 130), (cx + 12, cy - 2), (cx + 14, cy - 1), 1)
        pygame.draw.line(surf, (110, 110, 130), (cx + 22, cy + 1), (cx + 24, cy + 2), 1)
        # Notch
        pygame.draw.line(surf, (40, 40, 50), (cx + 18, cy - 4), (cx + 19, cy - 3), 1)

        # Bloodstain near the hilt
        pygame.draw.line(surf, self.BLOOD_DARK, (cx + 6, cy - 1), (cx + 9, cy - 2), 1)
        pygame.draw.line(surf, self.BLOOD, (cx + 6, cy + 1), (cx + 11, cy + 2), 1)

        return surf

    def _build_shield(self):
        """Battle-worn round shield. Default orientation: face pointing right."""
        w, h = 22, 28
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Outer rim
        pygame.draw.ellipse(surf, (32, 24, 16), (0, 0, w, h))
        # Wood face
        pygame.draw.ellipse(surf, (90, 60, 30), (2, 2, w - 4, h - 4))
        # Plank lines
        pygame.draw.line(surf, (60, 38, 18), (cx - 4, 4), (cx - 4, h - 4), 1)
        pygame.draw.line(surf, (60, 38, 18), (cx + 4, 4), (cx + 4, h - 4), 1)
        # Iron boss in center
        pygame.draw.circle(surf, (60, 65, 75), (cx, cy), 5)
        pygame.draw.circle(surf, (110, 115, 130), (cx - 1, cy - 1), 3)
        # Battle damage — dent on top edge
        pygame.draw.polygon(surf, (40, 24, 12),
                            [(cx - 2, 1), (cx + 2, 4), (cx + 5, 1), (cx + 1, 0)])
        # Long gash
        pygame.draw.line(surf, (40, 24, 12), (3, h // 3), (cx - 1, h - 6), 2)
        # Rim highlight
        pygame.draw.arc(surf, (180, 140, 80),
                        (1, 1, w - 2, h - 2),
                        math.radians(190), math.radians(280), 1)
        # Blood streak
        pygame.draw.line(surf, self.BLOOD_DARK,
                         (cx + 3, cy + 3), (cx + 1, h - 5), 1)

        return surf

    # ---- Drawing ------------------------------------------------------------

    def draw(self, surface, screen_pos, aim_angle_deg,
             vel_mag=0.0, is_attacking=False, attack_t=0.0,
             is_dodging=False, dodge_t=0.0, hurt_flash=False,
             time_ms=0):
        """Render the full hero.

        screen_pos:    (x, y) center of player on screen
        aim_angle_deg: facing angle (0 = right, 90 = down, pygame screen-space)
        vel_mag:       movement speed (used for walk bob)
        is_attacking:  in mid-attack
        attack_t:      0..1 progress through attack (1 = end)
        is_dodging:    currently rolling
        dodge_t:       0..1 progress through dodge
        hurt_flash:    apply hurt tint
        time_ms:       monotonic millis (for breathing/idle anim)
        """
        body = self.body_hurt if hurt_flash else self.body_normal

        # Subtle vertical bob — breathing when idle, bouncier when walking
        if vel_mag > 100 and not is_dodging:
            bob = int(math.sin(time_ms / 90) * 2)
        else:
            bob = int(math.sin(time_ms / 600) * 1)

        # Dodge: spin the whole body during the roll
        spin_deg = 0
        if is_dodging:
            spin_deg = (1 - dodge_t) * 360
            body = pygame.transform.rotate(body, spin_deg)
            bob = int(math.sin(dodge_t * math.pi) * 4)  # arc through the air

        body_rect = body.get_rect(center=(screen_pos[0], screen_pos[1] + bob))
        surface.blit(body, body_rect)

        if is_dodging:
            # Hands are tucked during the roll — skip weapon draws
            return

        # Aim geometry
        rad = math.radians(aim_angle_deg)
        forward = (math.cos(rad), math.sin(rad))
        # "Right" of the aim direction (player's right hand side)
        right = (math.cos(rad + math.pi / 2), math.sin(rad + math.pi / 2))
        # "Left" of the aim direction (shield hand)
        left = (math.cos(rad - math.pi / 2), math.sin(rad - math.pi / 2))

        body_cx = screen_pos[0]
        body_cy = screen_pos[1] + bob

        # Shield: held in the left hand, slightly forward
        shield_para = 4
        shield_perp = 13
        shield_x = body_cx + forward[0] * shield_para + left[0] * shield_perp
        shield_y = body_cy + forward[1] * shield_para + left[1] * shield_perp
        shield_rot = pygame.transform.rotate(self.shield, -aim_angle_deg)
        shield_rect = shield_rot.get_rect(center=(shield_x, shield_y))
        surface.blit(shield_rot, shield_rect)

        # Sword: held in the right hand. During attack the blade swings 150°
        # across the aim direction (-75° to +75° relative to aim).
        sword_para = 8
        sword_perp = 11
        sword_x = body_cx + forward[0] * sword_para + right[0] * sword_perp
        sword_y = body_cy + forward[1] * sword_para + right[1] * sword_perp

        if is_attacking:
            # Use ease-in-out for a meatier swing
            t = max(0.0, min(1.0, attack_t))
            ease = (1 - math.cos(t * math.pi)) / 2
            sword_offset_deg = -75 + ease * 150
        else:
            sword_offset_deg = 35  # resting low-guard
        sword_angle = aim_angle_deg + sword_offset_deg
        sword_rot = pygame.transform.rotate(self.sword, -sword_angle)
        sword_rect = sword_rot.get_rect(center=(sword_x, sword_y))
        surface.blit(sword_rot, sword_rect)


class Player:
    def __init__(self, pos, meta_upgrades):
        self.pos = Vector2(pos)
        self.vel = Vector2(0, 0)
        self.size = 24
        
        # Stats with meta upgrades
        base_hp = 100
        base_damage = 15
        base_speed = 200
        
        self.max_hp = base_hp + (meta_upgrades.get_bonus("max_hp") if meta_upgrades else 0)
        self.hp = self.max_hp
        self.damage = base_damage + (meta_upgrades.get_bonus("damage") if meta_upgrades else 0)
        self.speed = base_speed + (meta_upgrades.get_bonus("speed") if meta_upgrades else 0)
        
        self.max_stamina = 100
        self.stamina = self.max_stamina
        self.stamina_regen = 30  # per second
        
        # Dashing
        self.dodge_speed = 600
        self.dodge_duration = 0.35
        self.dodge_cooldown = 1.0
        self.dodge_timer = 0
        self.is_dodging = False
        self.dodge_iframes = True
        self.dodge_direction = Vector2(0, 0)
        
        # Combat
        self.attack_cooldown = Cooldown(0.4)
        self.heavy_attack_cooldown = Cooldown(1.2)
        self.special_cooldown = Cooldown(5.0)

        # Weapon system
        self.weapon = Weapon("sword")  # Default weapon
        self.weapon_trail = WeaponTrail("sword")
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_total = 0.25  # Initial duration; updated when an attack starts
        self.attack_direction = Vector2(1, 0)

        # Avatar (top-down beat-up knight; aim-rotated weapons)
        self.avatar = PlayerAvatar(size=48)
        
        # Combo system
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_timeout = 2.0  # Seconds before combo resets
        
        # Level and XP
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        
        # Currency
        self.souls = 0  # Current souls (can be spent/death)
        self.run_souls = 0  # Souls earned this run
        
        # Combat tracking
        self.kills = 0
        self.invulnerable = False
        self.invuln_timer = 0
        
        # Visuals
        self.color = COLOR_BLUE
        self.facing = Vector2(1, 0)
        self.weapon_sprite = self.create_weapon_sprite()
        
        # Temporary upgrades
        self.upgrades = {
            "attack_speed": 0,
            "damage_mult": 1.0,
            "speed_mult": 1.0,
            "projectiles": 0,
            "regen": 0,
            "lifesteal": 0,
            "critical_chance": 0.05,
            "critical_damage": 1.5,
            "elemental": None
        }
        
        # Hitbox
        self.rect = pygame.Rect(self.pos.x - self.size//2, self.pos.y - self.size//2, 
                               self.size, self.size)
    
    def create_weapon_sprite(self):
        """Create a simple weapon sprite"""
        surface = pygame.Surface((30, 10), pygame.SRCALPHA)
        # Sword blade
        pygame.draw.rect(surface, COLOR_GRAY, (0, 2, 25, 6))
        # Handle
        pygame.draw.rect(surface, COLOR_BROWN if 'COLOR_BROWN' in dir() else (139, 119, 101), 
                        (25, 3, 5, 4))
        # Highlight
        pygame.draw.rect(surface, COLOR_WHITE, (2, 3, 20, 2))
        return surface
    
    def update(self, dt, keys, mouse_buttons, mouse_pos, camera_offset, walls):
        """Main player update"""
        # Regenerate stamina
        if not self.is_dodging:
            self.stamina = min(self.stamina + self.stamina_regen * dt, self.max_stamina)
        
        # Handle dodge
        if self.is_dodging:
            self.update_dodge(dt)
        else:
            # Get input direction
            input_dir = get_direction_from_input(keys)
            
            # Update facing based on mouse
            mouse_world = get_mouse_world_pos(mouse_pos, camera_offset)
            self.facing = normalize_vector(mouse_world - self.pos)
            
            # Apply movement
            if input_dir.length_squared() > 0:
                speed = self.speed * self.upgrades["speed_mult"]
                self.vel = input_dir * speed
            else:
                self.vel *= 0.8  # Friction
            
            # Update position with wall collision
            self.move_with_collision(dt, walls)
            
            # Handle attacks
            if mouse_buttons[0] and self.attack_cooldown.ready() and not self.is_attacking:
                self.attack()
            
            if mouse_buttons[2] and self.heavy_attack_cooldown.ready() and not self.is_attacking:
                self.heavy_attack()
        
        # Update cooldowns
        self.attack_cooldown.update(dt)
        self.heavy_attack_cooldown.update(dt)
        self.special_cooldown.update(dt)
        
        # Update attack animation
        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.is_attacking = False
        
        # Update dodge timer
        if self.dodge_timer > 0:
            self.dodge_timer -= dt
        
        # Update invulnerability
        if self.invuln_timer > 0:
            self.invuln_timer -= dt
            self.invulnerable = True
            if self.invuln_timer <= 0:
                self.invulnerable = False
        
        # HP regen upgrade
        if self.upgrades["regen"] > 0:
            self.hp = min(self.hp + self.upgrades["regen"] * dt, self.max_hp)
        
        # Update combo timer
        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_count = 0  # Reset combo
        
        # Update rect
        self.rect.center = self.pos
    
    def move_with_collision(self, dt, walls):
        """Move with wall collision"""
        # X movement
        new_x = self.pos.x + self.vel.x * dt
        test_rect = pygame.Rect(new_x - self.size//2, self.pos.y - self.size//2, 
                               self.size, self.size)
        
        can_move_x = True
        for wall in walls:
            if test_rect.colliderect(wall):
                can_move_x = False
                break
        
        if can_move_x:
            self.pos.x = new_x
        else:
            self.vel.x = 0
        
        # Y movement
        new_y = self.pos.y + self.vel.y * dt
        test_rect = pygame.Rect(self.pos.x - self.size//2, new_y - self.size//2,
                               self.size, self.size)
        
        can_move_y = True
        for wall in walls:
            if test_rect.colliderect(wall):
                can_move_y = False
                break
        
        if can_move_y:
            self.pos.y = new_y
        else:
            self.vel.y = 0
        
        # Clamp to world bounds
        self.pos.x = clamp(self.pos.x, self.size//2, WORLD_WIDTH - self.size//2)
        self.pos.y = clamp(self.pos.y, self.size//2, WORLD_HEIGHT - self.size//2)
    
    def dodge(self):
        """Execute dodge roll with effects"""
        if self.dodge_timer <= 0 and self.stamina >= 25:
            if self.vel.length_squared() > 0:
                self.dodge_direction = normalize_vector(self.vel)
            else:
                self.dodge_direction = self.facing
            
            self.is_dodging = True
            self.dodge_timer = self.dodge_cooldown
            self.dodge_duration_timer = self.dodge_duration
            self.stamina -= 25
            self.invuln_timer = self.dodge_duration * 0.8
            
            # Emit dust at start of dodge
            if hasattr(self, 'particles') and self.particles:
                self.particles.emit_dust(self.pos, intensity=1.2)
    
    def update_dodge(self, dt):
        """Update dodge movement"""
        self.dodge_duration_timer -= dt
        
        if self.dodge_duration_timer > 0:
            self.pos += self.dodge_direction * self.dodge_speed * dt
        else:
            self.is_dodging = False
            self.vel = self.dodge_direction * self.speed * 0.3  # Carry some momentum
    
    def attack(self):
        """Perform melee attack with weapon system"""
        self.is_attacking = True
        self.attack_timer = 0.25 / self.weapon.get_attack_speed()
        self.attack_total = self.attack_timer
        
        # Start weapon trail
        self.weapon_trail.start(self.pos, self.facing)
        self.weapon.start_swing(self.pos, self.facing)
        
        # Reduced cooldown with attack speed upgrade
        base_cooldown = 0.4
        cooldown_reduction = self.upgrades["attack_speed"] * 0.2
        weapon_speed = self.weapon.get_attack_speed()
        self.attack_cooldown.duration = max(0.15, (base_cooldown - cooldown_reduction) / weapon_speed)
        self.attack_cooldown.start()
        
        self.attack_direction = self.facing
        
        # Combo system
        if self.combo_timer > 0:
            self.combo_count += 1
        else:
            self.combo_count = 1
        self.combo_timer = self.combo_timeout
    
    def heavy_attack(self):
        """Perform heavy attack"""
        if self.stamina >= 30:
            self.is_attacking = True
            self.attack_timer = 0.5 / self.weapon.get_attack_speed()
            self.attack_total = self.attack_timer
            self.heavy_attack_cooldown.start()
            self.stamina -= 30
            
            # Heavy attack clears combo
            self.combo_count = 0
            self.combo_timer = 0
            
            # Bigger trail for heavy attack
            self.weapon_trail.start(self.pos, self.facing)
            self.weapon.start_swing(self.pos, self.facing)
            
            self.attack_direction = self.facing
    
    def get_attack_hitbox(self):
        """Get the current attack hitbox using weapon system"""
        if not self.is_attacking:
            return None
        
        # Use weapon to get hitbox points
        hitbox_points = self.weapon.get_hitbox_points(self.pos, self.attack_direction)
        
        # Return arc-shaped hitbox
        attack_range = self.weapon.get_range()
        arc_width = attack_range * 0.5
        
        # Center point in front of player
        center = self.pos + self.attack_direction * attack_range
        
        perpendicular = Vector2(-self.attack_direction.y, self.attack_direction.x)
        
        points = [
            self.pos + self.attack_direction * 10,
            center + perpendicular * arc_width * 0.5,
        ]
        
        # Add weapon hitbox points
        points.extend(hitbox_points)
        
        points.extend([
            center + self.attack_direction * 20,
            center - perpendicular * arc_width * 0.5,
        ])
        
        return points
    
    def deal_damage(self, target, is_heavy=False, particles=None, damage_numbers=None, shake=None, hit_stop=None):
        """Calculate and deal damage to target with effects"""
        base_damage = self.damage * self.upgrades["damage_mult"]
        
        if is_heavy:
            base_damage *= 2.0
        
        # Critical hit check
        is_critical = random.random() < self.upgrades["critical_chance"]
        if is_critical:
            base_damage *= self.upgrades["critical_damage"]
        
        damage = int(base_damage)
        
        # Lifesteal
        if self.upgrades["lifesteal"] > 0:
            heal = damage * self.upgrades["lifesteal"]
            self.hp = min(self.hp + heal, self.max_hp)
        
        # Apply damage with effects
        if hasattr(target, 'take_damage'):
            target.take_damage(damage, self.pos, particles, damage_numbers, shake, is_critical)
        
        # Hit pause for impactful hits
        if hit_stop and (is_critical or is_heavy):
            hit_stop.trigger(0.08 if is_critical else 0.05)
        
        # Screen shake
        if shake:
            shake_intensity = 0.15 if is_critical else 0.08 if is_heavy else 0.05
            shake.add_shake(shake_intensity, 0.2)
        
        return damage, is_critical
    
    def take_damage(self, amount, particles=None):
        """Take damage from enemy with effects"""
        if self.invulnerable or self.is_dodging:
            return 0
        
        self.hp -= amount
        self.invuln_timer = 0.5
        
        # Blood effect when hit
        if particles and amount > 0:
            # Direction from attacker (approximate)
            hit_dir = Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            particles.emit_blood_spray(self.pos, hit_dir, count=5)
        
        return amount
    
    def heal(self, amount):
        """Restore HP"""
        self.hp = min(self.hp + amount, self.max_hp)
    
    def gain_xp(self, amount):
        """Gain experience points"""
        self.xp += amount
    
    def level_up(self):
        """Level up the player"""
        self.level += 1
        self.xp -= self.xp_to_next
        self.xp_to_next = int(self.xp_to_next * 1.2) + 50
        
        # Restore some HP on level up
        self.heal(self.max_hp * 0.3)
    
    def apply_upgrade(self, upgrade):
        """Apply a temporary upgrade"""
        if upgrade["type"] == "attack_speed":
            self.upgrades["attack_speed"] += upgrade["value"]
        elif upgrade["type"] == "damage":
            self.upgrades["damage_mult"] += upgrade["value"]
        elif upgrade["type"] == "speed":
            self.upgrades["speed_mult"] += upgrade["value"]
        elif upgrade["type"] == "projectile":
            self.upgrades["projectiles"] += upgrade["value"]
        elif upgrade["type"] == "regen":
            self.upgrades["regen"] += upgrade["value"]
        elif upgrade["type"] == "lifesteal":
            self.upgrades["lifesteal"] += upgrade["value"]
        elif upgrade["type"] == "critical":
            self.upgrades["critical_chance"] += upgrade["value"]
        elif upgrade["type"] == "elemental":
            self.upgrades["elemental"] = upgrade["element"]
        elif upgrade["type"] == "max_hp":
            hp_increase = upgrade["value"]
            self.max_hp += hp_increase
            self.hp += hp_increase
    
    def draw(self, surface, camera_offset):
        """Draw the player using the new beat-up knight avatar."""
        screen_pos = (int(self.pos.x - camera_offset.x),
                      int(self.pos.y - camera_offset.y))

        # Aim angle from facing vector (pygame screen-space: 0=right, 90=down)
        aim_angle = 0.0
        if self.facing.length_squared() > 0:
            aim_angle = math.degrees(math.atan2(self.facing.y, self.facing.x))

        # Attack progress (0..1) — attack_timer counts DOWN from attack_total
        if self.is_attacking and self.attack_total > 0:
            attack_t = 1.0 - max(0.0, self.attack_timer / self.attack_total)
        else:
            attack_t = 0.0

        # Dodge progress (0..1) — dodge_duration_timer counts down from dodge_duration
        dodge_t = 0.0
        if self.is_dodging and self.dodge_duration > 0:
            cur = getattr(self, "dodge_duration_timer", 0)
            dodge_t = 1.0 - max(0.0, cur / self.dodge_duration)

        # Hurt flash: blink red briefly after taking damage
        hurt_flash = (self.invuln_timer > 0
                      and not self.is_dodging
                      and int(self.invuln_timer * 10) % 2 == 1)

        self.avatar.draw(
            surface, screen_pos, aim_angle,
            vel_mag=self.vel.length(),
            is_attacking=self.is_attacking,
            attack_t=attack_t,
            is_dodging=self.is_dodging,
            dodge_t=dodge_t,
            hurt_flash=hurt_flash,
            time_ms=pygame.time.get_ticks(),
        )

        # Draw weapon trail (the swing arc)
        self.weapon_trail.update(0.016)
        self.weapon_trail.draw(surface, camera_offset)
        
        # Draw combo counter
        if self.combo_count > 1 and self.combo_timer > 0:
            combo_text = f"{self.combo_count}x"
            combo_color = COLOR_GOLD if self.combo_count >= 3 else COLOR_WHITE
            font = pygame.font.Font(None, 28)
            text_surf = font.render(combo_text, True, combo_color)
            combo_pos = (screen_pos[0], screen_pos[1] - self.avatar.size - 10)
            surface.blit(text_surf, (combo_pos[0] - text_surf.get_width()//2, combo_pos[1]))
        
        # (Removed buggy direction indicator — facing is already conveyed by 8-dir sprite)

# Define COLOR_BROWN for weapon handle
COLOR_BROWN = (139, 119, 101)
