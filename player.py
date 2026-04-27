"""
Soulforge - Player System
"""

import pygame
import math
from pygame.math import Vector2
from utils import *
from weapons import Weapon, WeaponTrail


class PlayerAvatar:
    """Pre-rendered 8-directional knight sprite - no rotation needed!"""
    def __init__(self, size=48):
        self.size = size
        # Pre-render all 8 directions for each state
        self.sprites = {
            "idle":   [self._create_sprite(direction, frame=0, is_attack=False) for direction in range(8)],
            "walk":   [[self._create_sprite(direction, frame=i, is_attack=False) for i in range(6)] for direction in range(8)],
            "attack": [[self._create_sprite(direction, frame=i, is_attack=True) for i in range(6)] for direction in range(8)]
        }
        self.current_frame = 0
        self.animation_timer = 0
        self.frame_duration = 0.1  # 100ms per frame
        
    def _create_sprite(self, direction, frame=0, is_attack=False):
        """Create a sprite for a specific direction and frame"""
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        cx, cy = self.size // 2, self.size // 2
        
        # Calculate facing angle (0 = right, 2 = down, 4 = left, 6 = up)
        angle = direction * 45
        rad = math.radians(angle)
        
        # === SHADOW ===
        pygame.draw.ellipse(surf, (0, 0, 0, 70), (cx-16, cy+14, 32, 12))
        
        # === LEGS (animated) ===
        leg_offset = [0, 3, 0, -3, 0, 3][frame % 6] if frame > 0 else 0
        
        # Draw legs pointing in facing direction
        leg_len = 16
        leg1_x = cx + math.cos(rad - 0.4) * 8
        leg1_y = cy + math.sin(rad - 0.4) * 8
        leg2_x = cx + math.cos(rad + 0.4) * 8
        leg2_y = cy + math.sin(rad + 0.4) * 8
        
        # Offset legs based on animation
        leg1_x += math.cos(rad + 1.57) * leg_offset
        leg1_y += math.sin(rad + 1.57) * leg_offset
        leg2_x -= math.cos(rad + 1.57) * leg_offset
        leg2_y -= math.sin(rad + 1.57) * leg_offset
        
        pygame.draw.line(surf, (45, 35, 25), (leg1_x, leg1_y), 
                        (leg1_x + math.cos(rad) * leg_len, leg1_y + math.sin(rad) * leg_len), 7)
        pygame.draw.line(surf, (45, 35, 25), (leg2_x, leg2_y), 
                        (leg2_x + math.cos(rad) * leg_len, leg2_y + math.sin(rad) * leg_len), 7)
        
        # === TORSO (Armored) ===
        torso_len = 18
        torso_start = (cx - math.cos(rad) * 5, cy - math.sin(rad) * 5)
        torso_end = (cx + math.cos(rad) * torso_len, cy + math.sin(rad) * torso_len)
        
        # Main armor body
        pygame.draw.line(surf, (75, 85, 110), torso_start, torso_end, 20)
        
        # Chest plate highlight
        chest_x = cx + math.cos(rad) * 8
        chest_y = cy + math.sin(rad) * 8
        pygame.draw.circle(surf, (100, 110, 130), (int(chest_x), int(chest_y)), 8)
        pygame.draw.circle(surf, (160, 170, 185), (int(chest_x), int(chest_y)), 5)
        
        # Shoulders
        pygame.draw.circle(surf, (85, 90, 110), 
                          (int(cx + math.cos(rad - 0.8) * 8), int(cy + math.sin(rad - 0.8) * 8)), 6)
        pygame.draw.circle(surf, (85, 90, 110), 
                          (int(cx + math.cos(rad + 0.8) * 8), int(cy + math.sin(rad + 0.8) * 8)), 6)
        
        # === ARMS ===
        arm_swing = [0, 4, 2, 0, -2, -4][frame % 6] if frame > 0 else 0
        arm_angle = rad + math.radians(arm_swing * 0.5)
        
        # Left arm (back arm)
        left_shoulder = (cx + math.cos(rad - 0.8) * 6, cy + math.sin(rad - 0.8) * 6)
        left_hand = (cx + math.cos(arm_angle - 0.3) * 12, cy + math.sin(arm_angle - 0.3) * 12)
        pygame.draw.line(surf, (70, 75, 95), left_shoulder, left_hand, 5)
        
        # Right arm (sword arm)
        right_shoulder = (cx + math.cos(rad + 0.8) * 6, cy + math.sin(rad + 0.8) * 6)
        right_hand = (cx + math.cos(arm_angle + 0.3) * 12, cy + math.sin(arm_angle + 0.3) * 12)
        pygame.draw.line(surf, (70, 75, 95), right_shoulder, right_hand, 5)
        
        # === HELMET (always at the "front" of the direction) ===
        head_x = cx + math.cos(rad) * 16
        head_y = cy + math.sin(rad) * 16
        pygame.draw.circle(surf, (85, 90, 105), (int(head_x), int(head_y)), 9)
        pygame.draw.circle(surf, (60, 65, 80), (int(head_x), int(head_y)), 6)
        
        # Visor - perpendicular to facing
        visor_perp_x = head_x + math.cos(rad + 1.57) * 3
        visor_perp_y = head_y + math.sin(rad + 1.57) * 3
        pygame.draw.rect(surf, (200, 200, 210), (int(visor_perp_x)-3, int(visor_perp_y)-2, 6, 4))
        
        # === SWORD ===
        sword_hand_x = cx + math.cos(arm_angle + 0.3) * 12
        sword_hand_y = cy + math.sin(arm_angle + 0.3) * 12
        
        if is_attack:
            # Sword swing arc
            swing_progress = frame / 5.0
            swing_angle = rad + math.radians(70 - 140 * swing_progress)
        else:
            swing_angle = rad + math.radians(30)
        
        sword_length = 22
        sword_end_x = sword_hand_x + math.cos(swing_angle) * sword_length
        sword_end_y = sword_hand_y + math.sin(swing_angle) * sword_length
        
        # Sword blade
        pygame.draw.line(surf, (200, 200, 210), 
                        (sword_hand_x, sword_hand_y), 
                        (sword_end_x, sword_end_y), 5)
        
        # Blade shine
        mid_x = (sword_hand_x + sword_end_x) / 2
        mid_y = (sword_hand_y + sword_end_y) / 2
        pygame.draw.circle(surf, (255, 255, 255, 180), (int(mid_x), int(mid_y)), 2)
        
        # Hilt
        pygame.draw.circle(surf, (120, 90, 50), (int(sword_hand_x), int(sword_hand_y)), 4)
        
        # Crossguard (perpendicular to sword)
        pygame.draw.line(surf, (180, 180, 190), 
                        (sword_hand_x + math.cos(swing_angle + 1.57) * 5, 
                         sword_hand_y + math.sin(swing_angle + 1.57) * 5), 
                        (sword_hand_x + math.cos(swing_angle - 1.57) * 5, 
                         sword_hand_y + math.sin(swing_angle - 1.57) * 5), 3)
        
        return surf

    def get_sprite(self, state="idle", frame=0, direction=0):
        """Get pre-rendered sprite for state/frame/direction"""
        if state == "attack":
            return self.sprites["attack"][direction % 8][frame % 6]
        elif state == "walk":
            return self.sprites["walk"][direction % 8][frame % 6]
        else:
            return self.sprites["idle"][direction % 8]
            sprite = new_surf
        return sprite
    
    def update(self, dt):
        """Update animation frame"""
        self.animation_timer += dt
        if self.animation_timer >= self.frame_duration:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % 6
        return self.current_frame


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
        self.attack_direction = Vector2(1, 0)
        
        # Avatar/Animation system
        self.avatar = PlayerAvatar(size=48)
        self.avatar_state = "idle"  # idle, walk, attack, dodge
        self.avatar_frame = 0
        self.avatar_timer = 0
        self.avatar_facing = 0  # 0-7 direction (0=right, 2=down, 4=left, 6=up)
        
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
        """Draw the player using animated avatar"""
        screen_pos = (int(self.pos.x - camera_offset.x), int(self.pos.y - camera_offset.y))
        
        # Update avatar animation
        self.avatar_timer += 0.016  # Assume ~60fps
        if self.avatar_timer >= 0.1:  # 100ms per frame
            self.avatar_timer = 0
            if self.avatar_state == "attack":
                self.avatar_frame += 1
                if self.avatar_frame >= 6:
                    self.avatar_frame = 0
                    self.avatar_state = "idle"
            elif self.avatar_state == "walk":
                self.avatar_frame = (self.avatar_frame + 1) % 6
        
        # Determine avatar state
        if self.is_attacking:
            self.avatar_state = "attack"
        elif self.vel.length_squared() > 100:
            self.avatar_state = "walk"
        else:
            self.avatar_state = "idle"
        
        # Calculate facing direction (0-7, where 0=right, 2=down, 4=left, 6=up)
        if self.facing.length_squared() > 0:
            angle = math.degrees(math.atan2(self.facing.y, self.facing.x))
            # Convert angle to 8-direction (0-7)
            self.avatar_facing = int((angle + 360 + 22.5) / 45) % 8
        
        # Get the appropriate sprite
        sprite = self.avatar.get_sprite(
            self.avatar_state, 
            self.avatar_frame, 
            self.avatar_facing
        )
        
        # Apply invulnerability flash
        if self.invuln_timer > 0 and int(self.invuln_timer * 10) % 2 == 1:
            # Flash white when hit
            flash_sprite = sprite.copy()
            flash_sprite.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_ADD)
            sprite = flash_sprite
        
        # Draw the avatar sprite centered on player
        surface.blit(sprite, (screen_pos[0] - self.avatar.size//2, 
                            screen_pos[1] - self.avatar.size//2))
        
        # Draw weapon trail (behind/around player)
        self.weapon_trail.update(0.016)
        self.weapon_trail.draw(surface, camera_offset, self.pos, self.facing, self.weapon.data["color"])
        
        # Draw combo counter
        if self.combo_count > 1 and self.combo_timer > 0:
            combo_text = f"{self.combo_count}x"
            combo_color = COLOR_GOLD if self.combo_count >= 3 else COLOR_WHITE
            font = pygame.font.Font(None, 28)
            text_surf = font.render(combo_text, True, combo_color)
            combo_pos = (screen_pos[0], screen_pos[1] - self.avatar.size - 10)
            surface.blit(text_surf, (combo_pos[0] - text_surf.get_width()//2, combo_pos[1]))
        
        # Draw direction indicator (subtle arrow)
        indicator_end = (screen_pos[0] + self.facing.x * 15, 
                        screen_pos[1] + self.facing.y * 15 - self.avatar.size//3)
        pygame.draw.line(surface, COLOR_GRAY, 
                        (screen_pos[0], screen_pos[1] - self.avatar.size//2 - 5),
                        indicator_end, 2)
        indicator_end = screen_pos + self.facing * 20
        pygame.draw.line(surface, COLOR_GRAY, 
                        (screen_pos[0] - 2, screen_pos[1] - self.size//2 - 5),
                        (indicator_end.x - 2, indicator_end.y - self.size//2 - 5), 2)

# Define COLOR_BROWN for weapon handle
COLOR_BROWN = (139, 119, 101)
