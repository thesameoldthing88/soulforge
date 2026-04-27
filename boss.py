"""
Soulforge - Boss System
"""

import pygame
import random
import math
from pygame.math import Vector2
from utils import *

class Boss:
    def __init__(self, pos, boss_type):
        self.pos = Vector2(pos)
        self.vel = Vector2(0, 0)
        self.type = boss_type
        
        # Boss stats
        stats = BOSS_TYPES.get(boss_type, BOSS_TYPES["forest_warden"])
        self.max_hp = stats["hp"]
        self.hp = self.max_hp
        self.damage = stats["damage"]
        self.speed = stats["speed"]
        self.size = stats["size"]
        self.color = stats["color"]
        self.name = stats["name"]
        
        # Phases
        self.phases = stats["phases"]
        self.current_phase = 1
        self.phase_thresholds = [self.max_hp * (1 - i/self.phases) for i in range(1, self.phases)]
        
        # Combat
        self.attack_patterns = stats["attacks"]
        self.current_attack = None
        self.attack_cooldown = Cooldown(stats["attack_cooldown"])
        self.attack_timer = 0
        self.windup_timer = 0
        self.windup_duration = 0.8
        self.state = "idle"  # idle, windup, attacking, recovering
        
        # Movement
        self.target = None
        self.home_pos = Vector2(pos)
        self.aggro_range = 600
        self.is_enraged = False
        
        # Projectiles
        self.projectiles = []
        
        # Visuals
        self.anim_timer = 0
        self.anim_frame = 0
        self.hit_flash = 0
        
        # Arena bounds
        self.arena_rect = pygame.Rect(pos.x - 400, pos.y - 300, 800, 600)
        
        self.rect = pygame.Rect(self.pos.x - self.size//2, self.pos.y - self.size//2,
                               self.size, self.size)
        self.alive = True
        self.intro_done = False
        self.intro_timer = 2.0
    
    def update(self, dt, player):
        """Update boss"""
        self.target = player
        
        # Intro sequence
        if not self.intro_done:
            self.intro_timer -= dt
            if self.intro_timer <= 0:
                self.intro_done = True
            return []
        
        # Check phase transition
        self.check_phase_transition()
        
        # Update cooldowns and timers
        self.attack_cooldown.update(dt)
        self.anim_timer += dt
        if self.hit_flash > 0:
            self.hit_flash -= dt
        
        # State machine
        if self.state == "idle":
            self.update_idle(dt)
        elif self.state == "windup":
            self.update_windup(dt)
        elif self.state == "attacking":
            self.update_attacking(dt)
        elif self.state == "recovering":
            self.update_recovering(dt)
        
        # Apply movement
        self.pos += self.vel * dt
        
        # Keep in arena bounds
        self.pos.x = clamp(self.pos.x, self.arena_rect.left + self.size//2,
                          self.arena_rect.right - self.size//2)
        self.pos.y = clamp(self.pos.y, self.arena_rect.top + self.size//2,
                          self.arena_rect.bottom - self.size//2)
        
        self.rect.center = self.pos
        
        # Update projectiles
        return self.update_projectiles(dt, player)
    
    def check_phase_transition(self):
        """Check if boss should transition to next phase"""
        if self.current_phase < self.phases:
            threshold = self.phase_thresholds[self.current_phase - 1]
            if self.hp <= threshold:
                self.current_phase += 1
                self.on_phase_change()
    
    def on_phase_change(self):
        """Called when boss enters new phase"""
        # Increase stats, change behavior
        self.speed *= 1.2
        self.damage = int(self.damage * 1.15)
        self.attack_cooldown.duration *= 0.8
    
    def update_idle(self, dt):
        """Idle behavior - move toward player, choose attack"""
        dist = distance(self.pos, self.target.pos)
        
        # Move toward player if far
        if dist > 150:
            direction = normalize_vector(self.target.pos - self.pos)
            self.vel = direction * self.speed * 0.6
        else:
            self.vel *= 0.5
        
        # Choose attack
        if self.attack_cooldown.ready():
            self.select_attack()
    
    def select_attack(self):
        """Select and start an attack pattern"""
        available = self.attack_patterns
        
        # Phase-specific modifications
        if self.current_phase >= 2 and "summon" in available:
            # More summoning in later phases
            weights = [3 if a == "summon" else 1 for a in available]
            attack = random.choices(available, weights=weights)[0]
        else:
            attack = random.choice(available)
        
        self.current_attack = attack
        self.state = "windup"
        self.windup_timer = self.windup_duration * (0.8 if self.current_phase >= 2 else 1.0)
    
    def update_windup(self, dt):
        """Attack windup with telegraph"""
        self.windup_timer -= dt
        self.vel *= 0.3  # Slow movement during windup
        
        if self.windup_timer <= 0:
            self.execute_attack()
    
    def execute_attack(self):
        """Execute the prepared attack"""
        self.state = "attacking"
        self.attack_timer = self.get_attack_duration()
        
        if self.current_attack == "slash":
            self.execute_slash()
        elif self.current_attack == "charge":
            self.execute_charge()
        elif self.current_attack == "projectile":
            self.execute_projectile()
        elif self.current_attack == "summon":
            self.execute_summon()
        elif self.current_attack == "aoe_slam":
            self.execute_aoe_slam()
        elif self.current_attack == "shield_bash":
            self.execute_shield_bash()
        elif self.current_attack == "void_blast":
            self.execute_void_blast()
        elif self.current_attack == "teleport_strike":
            self.execute_teleport_strike()
    
    def execute_slash(self):
        """Wide slash attack"""
        direction = normalize_vector(self.target.pos - self.pos)
        self.vel = direction * self.speed * 2
    
    def execute_charge(self):
        """Charge at player"""
        direction = normalize_vector(self.target.pos - self.pos)
        self.vel = direction * self.speed * 4
    
    def execute_projectile(self):
        """Fire projectiles"""
        count = 3 + self.current_phase
        for i in range(count):
            angle = (360 / count) * i
            rad = math.radians(angle)
            direction = Vector2(math.cos(rad), math.sin(rad))
            
            proj = {
                "pos": self.pos.copy(),
                "vel": direction * 250,
                "damage": self.damage * 0.6,
                "color": self.color,
                "size": 12,
                "lifetime": 4.0,
                "is_homing": False
            }
            self.projectiles.append(proj)
    
    def execute_summon(self):
        """Summon minions"""
        # This will be handled by the manager
        self.summon_request = 2 + self.current_phase
    
    def execute_aoe_slam(self):
        """Area slam attack"""
        self.aoe_active = True
        self.aoe_timer = 0.5
        self.aoe_pos = self.pos.copy()
        self.aoe_radius = 100
    
    def execute_shield_bash(self):
        """Shield bash with stun"""
        direction = normalize_vector(self.target.pos - self.pos)
        self.vel = direction * self.speed * 3
    
    def execute_void_blast(self):
        """Large void projectile"""
        direction = normalize_vector(self.target.pos - self.pos)
        proj = {
            "pos": self.pos.copy(),
            "vel": direction * 200,
            "damage": self.damage * 1.5,
            "color": COLOR_PURPLE,
            "size": 20,
            "lifetime": 5.0,
            "is_homing": True
        }
        self.projectiles.append(proj)
    
    def execute_teleport_strike(self):
        """Teleport behind player and strike"""
        # Teleport
        direction = normalize_vector(self.target.pos - self.pos)
        behind = self.target.pos - direction * 100
        self.pos = behind
        self.vel = direction * self.speed * 4
    
    def update_attacking(self, dt):
        """Active attack phase"""
        self.attack_timer -= dt
        
        # Check attack hits
        self.check_attack_hits()
        
        if self.attack_timer <= 0:
            self.state = "recovering"
            self.recovery_timer = 0.5
            self.aoe_active = False
    
    def check_attack_hits(self, particles=None, shake=None, hit_stop=None):
        """Check if boss attack hits player with effects"""
        dist = distance(self.pos, self.target.pos)
        attack_range = self._get_current_attack_range()
        
        if dist < attack_range:
            if self.current_attack == "shield_bash":
                # Stun effect - shake screen
                if shake:
                    shake.add_shake(0.3, 0.4)
                if hit_stop:
                    hit_stop.trigger(0.1, 0.1)
            
            # AOE slam special handling
            if hasattr(self, 'aoe_active') and self.aoe_active and particles:
                # Create ground burst effect
                particles.emit_dust(self.aoe_pos, intensity=2.0)
            
            # Deal damage with blood effect
            damage_taken = self.target.take_damage(self.damage, particles)
            
            # Hit feedback
            if hit_stop and damage_taken > 0:
                hit_stop.trigger(0.06)
    
    def _get_current_attack_range(self):
        """Get range for current attack"""
        ranges = {
            "slash": 80,
            "charge": 60,
            "shield_bash": 70,
            "teleport_strike": 60,
        }
        return ranges.get(self.current_attack, 50)
    
    def update_recovering(self, dt):
        """Recovery after attack"""
        self.recovery_timer -= dt
        self.vel *= 0.7
        
        if self.recovery_timer <= 0:
            self.state = "idle"
            self.attack_cooldown.start()
    
    def update_projectiles(self, dt, player):
        """Update boss projectiles, return souls if boss dies"""
        souls = []
        
        for proj in self.projectiles[:]:
            # Homing behavior
            if proj.get("is_homing"):
                direction = normalize_vector(player.pos - proj["pos"])
                proj["vel"] = proj["vel"] * 0.95 + direction * 50 * dt
            
            proj["pos"] += proj["vel"] * dt
            proj["lifetime"] -= dt
            
            # Check collision
            if distance(proj["pos"], player.pos) < player.size//2 + proj["size"]:
                player.take_damage(proj["damage"])
                if proj in self.projectiles:
                    self.projectiles.remove(proj)
                continue
            
            # Remove expired
            if proj["lifetime"] <= 0:
                if proj in self.projectiles:
                    self.projectiles.remove(proj)
        
        return souls
    
    def take_damage(self, amount, source_pos=None, particles=None, damage_numbers=None, shake=None, is_critical=False):
        """Take damage with visual effects"""
        old_hp = self.hp
        self.hp -= amount
        self.hit_flash = 0.15
        
        # Knockback
        if source_pos is not None:
            knock_dir = normalize_vector(self.pos - source_pos)
            self.vel += knock_dir * 30  # Bigger enemies resist more
        
        # Screen shake for heavy hits
        if shake:
            shake.add_shake(0.1, 0.15)
        
        # Hit effects
        if particles:
            hit_dir = source_pos - self.pos if source_pos else Vector2(random.uniform(-1,1), random.uniform(-1,1))
            knockback_dir = normalize_vector(hit_dir)
            particles.emit_hit_sparks(self.pos, knockback_dir, self.color, intensity=1.0, is_critical=is_critical)
        
        if damage_numbers is not None:
            damage_numbers.append(DamageNumber(amount, self.pos + Vector2(0, -self.size), is_critical=is_critical))
        
        if self.hp <= 0:
            self.alive = False
            # Big death explosion
            if particles:
                particles.emit_death_burst(self.pos, self.color, size=self.size + 20, count=20)
            return [{"amount": 500, "pos": self.pos.copy()}]
        return []
    
    def draw(self, surface, camera_offset):
        """Draw boss"""
        screen_pos = (self.pos.x - camera_offset.x, self.pos.y - camera_offset.y)
        
        if not self.intro_done:
            # Intro animation - fade in
            alpha = int(255 * (1 - self.intro_timer / 2.0))
        else:
            alpha = 255
        
        # Draw arena bounds (subtle)
        arena_screen = pygame.Rect(
            self.arena_rect.x - camera_offset.x,
            self.arena_rect.y - camera_offset.y,
            self.arena_rect.width,
            self.arena_rect.height
        )
        pygame.draw.rect(surface, (*self.color[:3], 30), arena_screen, 2)
        
        # Shadow
        pygame.draw.ellipse(surface, (0, 0, 0, 100),
                          (screen_pos[0] - self.size//2, screen_pos[1] + self.size//3,
                           self.size, self.size//3))
        
        # Color with flash
        color = COLOR_WHITE if self.hit_flash > 0 else self.color
        
        # Phase glow
        if self.current_phase >= 2:
            glow_color = COLOR_RED if self.current_phase == 2 else COLOR_PURPLE
            pygame.draw.rect(surface, glow_color,
                           (screen_pos[0] - self.size//2 - 6, screen_pos[1] - self.size//2 - 6,
                            self.size + 12, self.size + 12), 3)
        
        # Main body
        pygame.draw.rect(surface, color,
                        (screen_pos[0] - self.size//2, screen_pos[1] - self.size//2,
                         self.size, self.size))
        
        # Boss details based on type
        if self.type == "forest_warden":
            # Horns/helmet
            pygame.draw.rect(surface, COLOR_GRAY,
                           (screen_pos[0] - self.size//4, screen_pos[1] - self.size//2 - 8,
                            self.size//2, 8))
        elif self.type == "ashen_sentinel":
            # Shield
            pygame.draw.rect(surface, COLOR_GRAY,
                           (screen_pos[0] - self.size//2 - 8, screen_pos[1] - self.size//4,
                            6, self.size//2))
            # Spear
            pygame.draw.rect(surface, (*COLOR_GRAY[:3], 200),
                           (screen_pos[0] + self.size//2, screen_pos[1] - self.size//2,
                            4, self.size))
        elif self.type == "abyssal_monarch":
            # Eye
            pygame.draw.rect(surface, COLOR_CYAN,
                           (screen_pos[0] - 6, screen_pos[1] - self.size//4, 12, 8))
        
        # Attack windup indicator - ENHANCED for better visibility
        if self.state == "windup":
            progress = 1 - (self.windup_timer / self.windup_duration)
            
            # Multiple expanding rings for better warning
            base_radius = int(40 + progress * 60)
            for i in range(3):
                ring_radius = base_radius - i * 15
                if ring_radius > 0:
                    alpha = int(150 * progress * (1 - i * 0.2))
                    ring_color = (255, 50 - i * 15, 50 - i * 15)
                    pygame.draw.circle(surface, ring_color,
                                     (int(screen_pos[0]), int(screen_pos[1])),
                                     ring_radius, 2)
            
            # Exclamation mark above head
            if progress > 0.3:
                mark_y = screen_pos[1] - self.size//2 - 60 - int(progress * 20)
                pygame.draw.circle(surface, COLOR_RED, (int(screen_pos[0]), int(mark_y)), 8)
                pygame.draw.rect(surface, COLOR_RED, 
                               (int(screen_pos[0]) - 2, int(mark_y) - 15, 4, 10))
        
        # Enhanced AOE indicator with fill
        if hasattr(self, 'aoe_active') and self.aoe_active:
            # Fill the danger zone
            aoe_surface = pygame.Surface((self.aoe_radius * 2, self.aoe_radius * 2), pygame.SRCALPHA)
            aoe_surface.fill((255, 0, 0, 30))
            pygame.draw.circle(aoe_surface, (255, 100, 100, 100), 
                             (self.aoe_radius, self.aoe_radius), self.aoe_radius)
            pygame.draw.circle(aoe_surface, COLOR_RED, 
                             (self.aoe_radius, self.aoe_radius), self.aoe_radius, 3)
            surface.blit(aoe_surface, (int(screen_pos[0] - self.aoe_radius), 
                                        int(screen_pos[1] - self.aoe_radius)))
        
        # Health bar (boss bar at top of screen is drawn by UI)
        bar_width = 60
        bar_height = 8
        hp_pct = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surface, COLOR_DARK_GRAY,
                        (screen_pos[0] - bar_width//2, screen_pos[1] - self.size//2 - 20,
                         bar_width, bar_height))
        hp_color = COLOR_RED if hp_pct < 0.3 else COLOR_GREEN if hp_pct > 0.6 else COLOR_ORANGE
        pygame.draw.rect(surface, hp_color,
                        (screen_pos[0] - bar_width//2, screen_pos[1] - self.size//2 - 20,
                         int(bar_width * hp_pct), bar_height))
        pygame.draw.rect(surface, COLOR_WHITE,
                        (screen_pos[0] - bar_width//2, screen_pos[1] - self.size//2 - 20,
                         bar_width, bar_height), 1)
        
        # Phase indicators
        for i in range(self.phases):
            x = screen_pos[0] - bar_width//2 + i * (bar_width // self.phases)
            phase_color = COLOR_RED if i < self.current_phase else COLOR_DARK_GRAY
            pygame.draw.rect(surface, phase_color,
                           (x, screen_pos[1] - self.size//2 - 25,
                            bar_width // self.phases - 2, 3))


BOSS_TYPES = {
    "forest_warden": {
        "name": "FOREST WARDEN",
        "hp": 1500,
        "damage": 25,
        "speed": 90,
        "size": 48,
        "color": (80, 120, 60),
        "phases": 2,
        "attacks": ["slash", "charge", "summon"],
        "attack_cooldown": 2.0
    },
    "ashen_sentinel": {
        "name": "ASHEN SENTINEL",
        "hp": 2000,
        "damage": 30,
        "speed": 70,
        "size": 52,
        "color": (140, 130, 120),
        "phases": 3,
        "attacks": ["shield_bash", "charge", "projectile"],
        "attack_cooldown": 2.5
    },
    "abyssal_monarch": {
        "name": "ABYSSAL MONARCH",
        "hp": 3000,
        "damage": 35,
        "speed": 110,
        "size": 56,
        "color": (120, 60, 150),
        "phases": 3,
        "attacks": ["void_blast", "teleport_strike", "projectile", "summon", "aoe_slam"],
        "attack_cooldown": 2.0
    }
}


class BossManager:
    """Manages boss encounters"""
    def __init__(self):
        self.current_boss = None
        self.boss_defeated = False
    
    def spawn_boss(self, boss_type, pos):
        """Spawn a boss"""
        self.current_boss = Boss(pos, boss_type)
        self.boss_defeated = False
    
    def update(self, dt, player, world, particles=None, shake=None, damage_numbers=None, hit_stop=None):
        """Update current boss with effects"""
        if not self.current_boss:
            return []
        
        souls = self.current_boss.update(dt, player)
        
        # Update boss telegraph/danger indicators
        if self.current_boss.state == "windup":
            # Show telegraph effect
            if particles:
                pass  # Could add telegraph particles here
        
        # Check defeat
        if not self.current_boss.alive:
            self.boss_defeated = True
            # Big screen shake on defeat
            if shake:
                shake.add_shake(1.0, 1.5)
            return [{"amount": 500, "pos": self.current_boss.pos.copy()}]
        
        # Check summons
        if hasattr(self.current_boss, 'summon_request'):
            count = self.current_boss.summon_request
            delattr(self.current_boss, 'summon_request')
            return [{"summon": count}, {"amount": 0, "pos": self.current_boss.pos.copy()}]
        
        return souls
    
    def draw(self, surface, camera_offset):
        """Draw boss"""
        if self.current_boss:
            self.current_boss.draw(surface, camera_offset)
            
            # Draw projectiles
            for proj in self.current_boss.projectiles:
                screen_pos = (proj["pos"].x - camera_offset.x, proj["pos"].y - camera_offset.y)
                pygame.draw.circle(surface, proj["color"],
                                 (int(screen_pos[0]), int(screen_pos[1])),
                                 proj["size"])
    
    def is_boss_alive(self):
        """Check if boss is currently alive"""
        return self.current_boss is not None and self.current_boss.alive
    
    def clear_boss(self):
        """Clear current boss"""
        self.current_boss = None
        self.boss_defeated = False
