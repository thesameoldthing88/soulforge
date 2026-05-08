"""
SOULFORGE - A Medieval Action Roguelite
Main entry point and game loop
"""

import pygame
import sys
import json
import os
import math
import random
from pygame.math import Vector2

from player import Player
from enemy import EnemyManager
from boss import BossManager
from world import World, Zone
from upgrades import UpgradeManager, MetaUpgradeManager
from ui import UIManager
from pickups import PickupManager
from utils import *
from settings import SETTINGS
from display_manager import DisplayManager, VIRTUAL_WIDTH, VIRTUAL_HEIGHT

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Screen setup - will be configured in Game class
FPS = 60

# Screen dimensions - updated when display is created
SCREEN_WIDTH = VIRTUAL_WIDTH
SCREEN_HEIGHT = VIRTUAL_HEIGHT

class Game:
    def __init__(self):
        # Get display settings
        self.settings = SETTINGS
        self.fullscreen = self.settings.settings.fullscreen
        self.screen_width, self.screen_height = self.settings.get_display_size()
        
        # Create screen with proper flags
        flags = self.settings.get_display_flags()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), flags)
        pygame.display.set_caption("Soulforge - Medieval Action Roguelite")
        
        # Initialize display manager for resolution scaling
        self.display = DisplayManager(self.screen_width, self.screen_height)
        
        # Make cursor visible (for menus)
        pygame.mouse.set_visible(True)
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Game state
        self.state = STATE_MENU  # menu, playing, paused, hub, game_over, victory
        self.previous_state = None
        
        # Load saved data
        self.save_data = self.load_save()
        
        # Initialize managers with virtual resolution (1920x1080 base)
        # UI will be scaled automatically
        self.ui = UIManager(VIRTUAL_WIDTH, VIRTUAL_HEIGHT)
        self.meta_upgrades = MetaUpgradeManager(self.save_data)
        
        # Visual effects
        self.particles = ParticleSystem()
        self.damage_numbers = []  # List of DamageNumber instances
        self.hit_stop = HitStopManager()
        self.shake = ShakeManager()
        self.pickups = PickupManager()
        self.transition = ScreenTransition(duration=0.4)
        
        # Footstep dust timer
        self.footstep_timer = 0
        self.footstep_interval = 0.12
        
        # Menu ember particles
        self.menu_embers = []
        
        # Game world
        self.world = None
        self.player = None
        self.enemy_manager = None
        self.boss_manager = None
        self.upgrade_manager = None
        
        # Run timing
        self.run_start_time = 0
        self.run_elapsed = 0
        self.difficulty_level = 1
        self.last_difficulty_increase = 0
        
        # Camera
        self.camera_offset = Vector2(0, 0)
        
    def load_save(self):
        """Load or create save file"""
        save_path = "save_data.json"
        default_save = {
            "banked_souls": 0,
            "max_hp_upgrade": 0,
            "damage_upgrade": 0,
            "speed_upgrade": 0,
            "unlocked_weapons": ["iron_sword"],
            "unlocked_classes": ["knight"],
            "unlocked_zones": ["cursed_forest"],
            "total_deaths": 0,
            "total_kills": 0,
            "bosses_defeated": [],
            "best_time": 0
        }
        
        if os.path.exists(save_path):
            try:
                with open(save_path, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults for new fields
                    for key, value in default_save.items():
                        if key not in loaded:
                            loaded[key] = value
                    return loaded
            except:
                return default_save
        return default_save
    
    def save_game(self):
        """Save progress to file"""
        with open("save_data.json", 'w') as f:
            json.dump(self.save_data, f, indent=2)
    
    def start_new_run(self, zone_chain=None):
        """Initialize a new run with error handling (with fade)."""
        if not self.transition.is_transitioning:
            self.transition.start_fade_out(lambda zc=zone_chain: self._do_start_run(zc), duration=0.3)
    
    def _do_start_run(self, zone_chain=None):
        try:
            print("Starting new run...")
            
            # Clear effects from previous run
            self.particles.clear()
            self.damage_numbers.clear()
            
            # Create world with selected zones
            available_zones = self.save_data.get("unlocked_zones", ["cursed_forest"])
            if zone_chain is None:
                if len(available_zones) >= 3:
                    zone_chain = random.sample(available_zones, 3)
                else:
                    zone_chain = available_zones + ["cursed_forest"] * (3 - len(available_zones))
            
            print(f"Creating world with zones: {zone_chain}")
            self.world = World(zone_chain)
            
            # Create player with meta upgrades applied
            start_pos = (WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
            print(f"Creating player at {start_pos}")
            self.player = Player(start_pos, self.meta_upgrades)
            
            # Initialize managers
            print("Initializing enemy manager...")
            self.enemy_manager = EnemyManager(self.difficulty_level)
            self.boss_manager = BossManager()
            self.upgrade_manager = UpgradeManager()
            
            # Reset camera
            self.camera_offset = Vector2(0, 0)
            
            # Reset run timers
            self.run_start_time = pygame.time.get_ticks()
            self.run_elapsed = 0
            self.difficulty_level = 1
            self.last_difficulty_increase = 0
            
            print("Run started successfully!")
            self.state = STATE_PLAYING
            
        except Exception as e:
            print(f"ERROR starting run: {e}")
            import traceback
            traceback.print_exc()
            self.state = STATE_HUB
        
    def enter_hub(self):
        """Enter the hub world for meta progression (with fade)."""
        if not self.transition.is_transitioning:
            self.transition.start_fade_out(lambda: self._do_enter_hub(), duration=0.3)
    
    def _do_enter_hub(self):
        self.state = STATE_HUB
        self.player = None
        self.world = None
        self.enemy_manager = None
        self.boss_manager = None
        self.particles.clear()
        self.damage_numbers.clear()
    
    def update(self, dt):
        """Main update loop"""
        # Update screen transition
        self.transition.update(dt)
        
        if self.state == STATE_PLAYING:
            self.update_playing(dt)
        elif self.state == STATE_HUB:
            self.update_hub(dt)
        
        # Update menu embers
        if self.state == STATE_MENU:
            self.update_menu_embers(dt)
        
        # Update UI notifications
        self.ui.update(dt)
    
    def update_playing(self, dt):
        """Update gameplay state with visual effects"""
        # Apply hit stop (freeze time on impact)
        effective_dt = self.hit_stop.update(dt)
        
        # If fully frozen, skip game logic but continue particles
        game_dt = effective_dt if effective_dt > 0 else 0
        
        # Update visual systems every frame
        self.particles.update(dt)  # Always update particles
        self.shake.update(dt)  # Always update shake decay
        
        # Update damage numbers
        for dn in self.damage_numbers[:]:
            dn.update(dt)
            if not dn.alive:
                self.damage_numbers.remove(dn)
        
        # Skip game logic if frozen (except continuing animations)
        if game_dt <= 0:
            return
        
        dt = game_dt  # Use the effective delta time
        
        # Update run timer
        self.run_elapsed = (pygame.time.get_ticks() - self.run_start_time) / 1000
        
        # Increase difficulty every 30 seconds
        if self.run_elapsed - self.last_difficulty_increase >= 30:
            self.difficulty_level += 1
            self.last_difficulty_increase = self.run_elapsed
            self.enemy_manager.increase_difficulty(self.difficulty_level)
            self.ui.show_notification(f"DIFFICULTY INCREASED - Level {self.difficulty_level}", COLOR_RED)
        
        # Get current zone
        current_zone = self.world.get_current_zone()
        
        # Set ambient zone for particles
        if current_zone:
            self.particles.set_ambient_zone(current_zone.type)
            self.particles._camera_offset = self.camera_offset
            self.particles._surface_w = VIRTUAL_WIDTH
            self.particles._surface_h = VIRTUAL_HEIGHT
        
        # Update player with effects
        self.player.particles = self.particles  # Give player access to particles
        self.player.shake = self.shake  # Give player access to shake
        
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        self.player.update(dt, keys, mouse_buttons, mouse_pos, self.camera_offset, 
                          current_zone.walls if current_zone else [])
        
        # Player footstep dust when moving
        if self.player.vel.length() > 100 and not self.player.is_dodging:
            self.footstep_timer -= dt
            if self.footstep_timer <= 0:
                self.footstep_timer = self.footstep_interval
                self.particles.emit_footstep_dust(self.player.pos, self.player.vel)
        else:
            self.footstep_timer = 0
        
        # Update camera to follow player with smooth lerp
        target_x = self.player.pos.x - self.screen_width // 2
        target_y = self.player.pos.y - self.screen_height // 2
        
        # Smooth camera follow (lerp)
        lerp_factor = 0.15  # Lower = smoother, higher = snappier
        self.camera_offset.x += (target_x - self.camera_offset.x) * lerp_factor
        self.camera_offset.y += (target_y - self.camera_offset.y) * lerp_factor
        
        # Clamp camera to world bounds
        self.camera_offset.x = max(0, min(self.camera_offset.x, WORLD_WIDTH - self.screen_width))
        self.camera_offset.y = max(0, min(self.camera_offset.y, WORLD_HEIGHT - self.screen_height))
        
        # Apply camera shake
        shake_offset = self.shake.get_offset()
        self.camera_offset += shake_offset
        
        # Check player attack hits
        if self.player.is_attacking and self.player.attack_timer >= 0.15:
            # Only deal damage mid-attack (not at very start or end)
            hitbox = self.player.get_attack_hitbox()
            if hitbox:
                is_heavy = self.player.attack_timer > 0.25  # Heavy attack duration
                
                # Check collision with enemies
                for enemy in self.enemy_manager.enemies:
                    if not enemy.alive:
                        continue
                    
                    # Simple distance check against hitbox
                    # Convert hitbox points to check if enemy is inside
                    hit_center = self.player.pos + self.player.attack_direction * 40
                    hit_radius = 50 if is_heavy else 35
                    
                    if distance(hit_center, enemy.pos) < hit_radius + enemy.size//2:
                        # Deal damage with effects
                        self.player.deal_damage(enemy, is_heavy, 
                                              self.particles, self.damage_numbers, 
                                              self.shake, self.hit_stop)
        
        # Update enemies with effects (passing zone walls for collision, pickups for drops)
        zone_walls = current_zone.walls if current_zone else []
        self.enemy_manager.update(dt, self.player, self.camera_offset,
                                  self.particles, self.shake, self.damage_numbers,
                                  self.hit_stop, walls=zone_walls, pickups=self.pickups)

        # Update boss with effects (pickups for shower-on-death)
        self.boss_manager.update(dt, self.player, self.world,
                                 self.particles, self.shake, self.damage_numbers,
                                 self.hit_stop, pickups=self.pickups)

        # Update pickups (movement, magnet, collection)
        self.pickups.update(dt, self.player, self.particles)
        
        # Player trail
        if self.player.is_dodging:
            self.particles.emit_trail(self.player.pos, self.player.color, 
                                     self.player.vel, is_dash=True)
        elif self.player.vel.length() > 100:
            self.particles.emit_trail(self.player.pos, self.player.color, self.player.vel)
        
        # Update world (zone transitions, etc.)
        zone_result = self.world.update(dt, self.player)
        if zone_result == "next_zone":
            self.enemy_manager.clear_enemies()
            self.ui.show_notification(f"ENTERING: {self.world.get_current_zone().name.upper()}", COLOR_GOLD)
        elif zone_result == "boss_spawn":
            zone = self.world.get_current_zone()
            if zone and zone.boss_type:
                self.boss_manager.spawn_boss(zone.boss_type, zone.boss_spawn_pos)
                self.ui.show_notification(f"BOSS APPROACHES: {zone.boss_type.upper()}", COLOR_RED)
                # Big dramatic entrance
                self.shake.add_shake(0.8, 1.0)
        
        # Spawn enemies
        self.enemy_manager.handle_spawning(dt, self.player, self.world, self.run_elapsed)
        
        # Check player death
        if self.player.hp <= 0:
            self.particles.emit_death_burst(self.player.pos, self.player.color, count=30)
            self.game_over()
        
        # Check victory (all zones cleared)
        if self.world.all_zones_cleared:
            self.victory()
        
        # Check level up - add sparkle effect
        if self.player.xp >= self.player.xp_to_next:
            self.player.level_up()
            self.particles.emit_level_up_sparkles(self.player.pos)
            self.state = STATE_UPGRADE
            self.upgrade_manager.generate_choices()
    
    def update_hub(self, dt):
        """Update hub state"""
        pass  # Hub is mostly UI-driven
    
    def game_over(self):
        """Handle player death"""
        # Spawn blood pool at death site
        self.particles.emit_death_burst(self.player.pos, self.player.color, count=30)
        self.particles.emit_blood_pool(self.player.pos, size=28)
        
        # Bank souls (keep 50%)
        banked = int(self.player.run_souls * 0.5)
        self.save_data["banked_souls"] += banked
        self.save_data["total_deaths"] += 1
        self.save_data["total_kills"] += self.player.kills
        
        # Track best time
        if self.run_elapsed > self.save_data["best_time"]:
            self.save_data["best_time"] = self.run_elapsed
        
        self.save_game()
        
        self.ui.setup_game_over(self.player, self.run_elapsed, banked)
        self.state = STATE_GAME_OVER
    
    def victory(self):
        """Handle run victory"""
        # Bank all souls
        bonus = 500  # Victory bonus
        total_banked = self.player.run_souls + bonus
        self.save_data["banked_souls"] += total_banked
        self.save_data["total_kills"] += self.player.kills
        
        if self.run_elapsed > self.save_data["best_time"]:
            self.save_data["best_time"] = self.run_elapsed
        
        self.save_game()
        
        self.ui.setup_victory(self.player, self.run_elapsed, total_banked)
        self.state = STATE_VICTORY
    
    def draw(self):
        """Main draw loop with virtual resolution scaling"""
        try:
            # Start rendering to virtual screen (1920x1080)
            virtual_surface = self.display.begin_frame()
            virtual_surface.fill(COLOR_BLACK)
            
            # Draw everything to virtual surface
            if self.state in [STATE_PLAYING, STATE_PAUSED, STATE_UPGRADE]:
                self.draw_playing_to_surface(virtual_surface)
            elif self.state == STATE_HUB:
                self.ui.draw_hub(virtual_surface, self.save_data, self.meta_upgrades)
            elif self.state == STATE_MENU:
                self.draw_menu(virtual_surface)
            elif self.state == STATE_GAME_OVER:
                self.draw_playing_to_surface(virtual_surface)
                self.ui.draw_game_over(virtual_surface)
            elif self.state == STATE_VICTORY:
                self.draw_playing_to_surface(virtual_surface)
                self.ui.draw_victory(virtual_surface)
            
            # Screen transition overlay
            self.transition.draw(virtual_surface)
            
            # Scale virtual screen to native resolution
            self.display.end_frame(self.screen)
            
            pygame.display.flip()
            
        except Exception as e:
            print(f"ERROR in draw: {e}")
            import traceback
            traceback.print_exc()
            # Fill screen with error color
            self.screen.fill((50, 0, 0))
            font = pygame.font.Font(None, 36)
            text = font.render("Rendering Error - Check Console", True, (255, 255, 255))
            self.screen.blit(text, (self.screen_width//2 - text.get_width()//2, self.screen_height//2))
            pygame.display.flip()
    
    def draw_playing_to_surface(self, surface):
        """Draw gameplay to a surface (virtual 1920x1080)"""
        try:
            if not self.world or not self.player:
                return
            
            # Draw world (floor, walls, obstacles)
            self.world.draw(surface, self.camera_offset, self.world.current_zone_idx)
            
            # Draw blood pools (underneath entities)
            self.particles.draw_blood_pools_only(surface, self.camera_offset)
            
            # Draw damage numbers
            for dn in self.damage_numbers:
                dn.draw(surface, self.camera_offset)
            
            # Draw enemies
            self.enemy_manager.draw(surface, self.camera_offset)

            # Draw boss
            self.boss_manager.draw(surface, self.camera_offset)

            # Draw player
            self.player.draw(surface, self.camera_offset)

            # Draw pickups (orbs / flasks on the floor)
            self.pickups.draw(surface, self.camera_offset)

            # Draw particles (sparks, trails, etc.)
            self.particles.draw(surface, self.camera_offset)
            
            # Draw lighting overlay
            self.draw_lighting_to_surface(surface)
            
            # Draw UI (HUD, upgrade screen, etc.)
            self.ui.draw_hud(surface, self.player, self.run_elapsed, self.difficulty_level)
            
            # Draw boss health bar (full width, dramatic)
            if self.boss_manager.current_boss and self.boss_manager.current_boss.alive:
                self.draw_boss_hp_bar(surface, self.boss_manager.current_boss)
            
            # Draw minimap
            self.draw_minimap(surface)
            
            # Draw upgrade screen if active
            if self.state == STATE_UPGRADE:
                self.ui.draw_upgrade_screen(surface, self.upgrade_manager.current_choices)
            elif self.state == STATE_PAUSED:
                self.ui.draw_pause(surface)
                
        except Exception as e:
            print(f"ERROR in draw_playing: {e}")
            import traceback
            traceback.print_exc()
    
    def draw_lighting_to_surface(self, surface):
        """Atmospheric darkness mask with light cutouts and a subtle vignette."""
        if not self.player:
            return

        zone_type = self.world.get_current_zone().type if self.world and self.world.get_current_zone() else ZONE_FOREST

        # Per-zone dark tint (RGB) + base darkness alpha
        if zone_type == ZONE_ABYSS:
            tint, base_alpha = (8, 4, 18), 170
        elif zone_type == ZONE_KEEP:
            tint, base_alpha = (14, 10, 6), 120
        else:
            tint, base_alpha = (8, 14, 10), 130

        darkness = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        darkness.fill((*tint, base_alpha))

        # Helper: punch a soft circular light into the darkness (lower alpha = more light)
        def punch_light(cx, cy, radius, falloff=0.65, light_tint=None):
            steps = 18
            for i in range(steps, 0, -1):
                r = int(radius * i / steps)
                if r <= 0:
                    continue
                # Alpha goes from base_alpha at the rim to ~0 at the center
                t = (i / steps) ** falloff
                alpha = int(base_alpha * t)
                color = light_tint if light_tint is not None else (*tint, alpha)
                if light_tint is not None:
                    color = (*light_tint[:3], alpha)
                pygame.draw.circle(darkness, color, (cx, cy), r)

        # Player light
        player_screen_x = int(self.player.pos.x - self.camera_offset.x)
        player_screen_y = int(self.player.pos.y - self.camera_offset.y)
        # Use BLEND_RGBA_MIN to "carve" alpha down to zero at the bright center
        torch = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        torch_radius = 320
        for i in range(20, 0, -1):
            r = int(torch_radius * i / 20)
            a = int(base_alpha * (i / 20) ** 1.3)
            pygame.draw.circle(torch, (0, 0, 0, a), (player_screen_x, player_screen_y), r)
        darkness.blit(torch, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        # Forward-facing cone — slightly extends sight in the aim direction
        if self.player.facing.length_squared() > 0:
            facing_angle = math.degrees(math.atan2(self.player.facing.y, self.player.facing.x))
            cone_length = 260
            cone_half = 28
            pts = [(player_screen_x, player_screen_y)]
            for ao in (-cone_half, -cone_half / 2, 0, cone_half / 2, cone_half):
                a = math.radians(facing_angle + ao)
                pts.append((player_screen_x + math.cos(a) * cone_length,
                            player_screen_y + math.sin(a) * cone_length))
            cone_surf = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(cone_surf, (0, 0, 0, base_alpha // 2),
                                [(int(p[0]), int(p[1])) for p in pts])
            # Soften the cone edge
            try:
                cone_surf = pygame.transform.smoothscale(
                    pygame.transform.smoothscale(cone_surf, (VIRTUAL_WIDTH // 4, VIRTUAL_HEIGHT // 4)),
                    (VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
            except Exception:
                pass
            darkness.blit(cone_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        # Boss eerie red glow (additive on top of darkness)
        if self.boss_manager and self.boss_manager.current_boss and self.boss_manager.current_boss.alive:
            boss = self.boss_manager.current_boss
            bx = int(boss.pos.x - self.camera_offset.x)
            by = int(boss.pos.y - self.camera_offset.y)
            glow = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
            for i in range(6, 0, -1):
                r = i * 30
                pygame.draw.circle(glow, (160, 30, 30, 14), (bx, by), r)
            surface.blit(glow, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        # Apply darkness as standard alpha blend
        surface.blit(darkness, (0, 0))

        # Subtle vignette — pre-rendered once. Concentric rings, darker at edges.
        if not hasattr(self, "_vignette_cache") or self._vignette_cache_size != (VIRTUAL_WIDTH, VIRTUAL_HEIGHT):
            vig = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
            cx, cy = VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2
            max_r = int(math.hypot(cx, cy))
            steps = 40
            ring_w = max(2, max_r // steps + 2)
            for i in range(steps):
                # Inner edge of vignette starts ~55% out; alpha ramps up to corners
                t = i / (steps - 1)
                r = int(max_r * (0.55 + 0.45 * t))
                alpha = int((t ** 2) * 140)
                pygame.draw.circle(vig, (0, 0, 0, alpha), (cx, cy), r, ring_w)
            self._vignette_cache = vig
            self._vignette_cache_size = (VIRTUAL_WIDTH, VIRTUAL_HEIGHT)
        surface.blit(self._vignette_cache, (0, 0))
    
    def handle_events(self):
        """Process input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click(event.button, event.pos)
    
    def handle_keydown(self, key):
        """Handle key press"""
        # F11 always toggles fullscreen
        if key == pygame.K_F11:
            self.toggle_fullscreen()
            return
        
        if self.state == STATE_MENU:
            if key == pygame.K_RETURN:
                self.enter_hub()
            elif key == pygame.K_ESCAPE:
                self.running = False
        
        elif self.state == STATE_PLAYING:
            if key == pygame.K_ESCAPE:
                self.previous_state = STATE_PLAYING
                self.state = STATE_PAUSED
            elif key == pygame.K_e:
                # Interact
                pass
            elif key == pygame.K_SPACE:
                if self.player:
                    self.player.dodge()
        
        elif self.state == STATE_PAUSED:
            if key == pygame.K_ESCAPE:
                self.state = self.previous_state
            elif key == pygame.K_q:
                self.enter_hub()
        
        elif self.state == STATE_UPGRADE:
            if key == pygame.K_1:
                self.select_upgrade(0)
            elif key == pygame.K_2:
                self.select_upgrade(1)
            elif key == pygame.K_3:
                self.select_upgrade(2)
        
        elif self.state == STATE_HUB:
            if key == pygame.K_ESCAPE:
                self.state = STATE_MENU
            elif key == pygame.K_SPACE or key == pygame.K_RETURN:
                self.start_new_run()
        
        elif self.state == STATE_GAME_OVER:
            if key == pygame.K_RETURN:
                self.enter_hub()
            elif key == pygame.K_SPACE:
                self.start_new_run()
        
        elif self.state == STATE_VICTORY:
            if key == pygame.K_RETURN:
                self.enter_hub()
    
    def handle_mouse_click(self, button, pos):
        """Handle mouse click"""
        # Convert screen pos to virtual pos
        virtual_pos = self.display.screen_to_virtual(pos)
        
        if self.state == STATE_MENU:
            result = self.ui.handle_menu_click(virtual_pos)
            if result == "start":
                self.enter_hub()
            elif result == "quit":
                self.running = False
        
        elif self.state == STATE_HUB:
            result = self.ui.handle_hub_click(virtual_pos, self.save_data, self.meta_upgrades)
            if result == "start_run":
                self.start_new_run()
            elif result and result.startswith("buy_"):
                upgrade_id = result[4:]
                self.meta_upgrades.purchase(upgrade_id, self.save_data)
                self.save_game()
        
        elif self.state == STATE_UPGRADE:
            choice = self.ui.handle_upgrade_click(virtual_pos)
            if choice is not None:
                self.select_upgrade(choice)
        
        elif self.state == STATE_GAME_OVER or self.state == STATE_VICTORY:
            result = self.ui.handle_endscreen_click(virtual_pos)
            if result == "hub":
                self.enter_hub()
            elif result == "retry":
                self.start_new_run()
    
    def select_upgrade(self, choice_idx):
        """Select a mid-run upgrade"""
        if self.upgrade_manager.select_upgrade(choice_idx, self.player):
            self.state = STATE_PLAYING
    
    def toggle_fullscreen(self):
        """Toggle fullscreen/windowed mode"""
        is_fullscreen = self.settings.toggle_fullscreen()
        
        # Get new display size
        self.screen_width, self.screen_height = self.settings.get_display_size()
        
        # Recreate screen with new flags
        flags = self.settings.get_display_flags()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), flags)
        
        # Update display manager with new resolution
        self.display = DisplayManager(self.screen_width, self.screen_height)
        
        # Update UI to new resolution (but it uses virtual coordinates)
        self.ui = UIManager(VIRTUAL_WIDTH, VIRTUAL_HEIGHT)
        
        print(f"Display mode: {'Fullscreen' if is_fullscreen else 'Windowed'} {self.screen_width}x{self.screen_height}")
    
    def draw_boss_hp_bar(self, surface, boss):
        """Draw a dramatic full-width boss health bar at the top of the screen."""
        bar_height = 22
        bar_y = 100
        margin = 200
        bar_x = margin
        bar_w = VIRTUAL_WIDTH - margin * 2
        
        # Boss name
        name_text = boss.name.upper()
        name_font = pygame.font.Font(None, 30)
        name_surf = name_font.render(name_text, True, (200, 180, 140))
        name_x = VIRTUAL_WIDTH // 2 - name_surf.get_width() // 2
        name_shadow = name_font.render(name_text, True, (30, 10, 10))
        surface.blit(name_shadow, (name_x + 2, bar_y - 30 + 2))
        surface.blit(name_surf, (name_x, bar_y - 30))
        
        # Phase text
        phase_text = f"PHASE {boss.current_phase}/{boss.phases}"
        phase_surf = pygame.font.Font(None, 20).render(phase_text, True, (180, 160, 120))
        surface.blit(phase_surf, (bar_x + bar_w - phase_surf.get_width(), bar_y - 22))
        
        # Background slot
        bg_rect = pygame.Rect(bar_x - 2, bar_y - 2, bar_w + 4, bar_height + 4)
        pygame.draw.rect(surface, (10, 8, 6), bg_rect, border_radius=3)
        slot_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_height)
        pygame.draw.rect(surface, (30, 22, 18), slot_rect, border_radius=2)
        
        # HP fill
        hp_pct = max(0, boss.hp / boss.max_hp)
        fill_w = int(bar_w * hp_pct)
        if fill_w > 0:
            fill_rect = pygame.Rect(bar_x, bar_y, fill_w, bar_height)
            if hp_pct > 0.6:
                bar_color = (180, 140, 30)
                hi_color = (230, 190, 60)
            elif hp_pct > 0.3:
                bar_color = (200, 100, 20)
                hi_color = (240, 150, 40)
            else:
                bar_color = (180, 30, 30)
                hi_color = (220, 60, 40)
            
            # Pulsing glow when HP is low
            if hp_pct < 0.25:
                pulse = (math.sin(pygame.time.get_ticks() / 150) + 1) / 2
                bar_color = tuple(min(255, int(c + pulse * 60)) for c in bar_color)
            
            pygame.draw.rect(surface, bar_color, fill_rect, border_radius=2)
            hi_rect = pygame.Rect(bar_x, bar_y, fill_w, bar_height // 2)
            pygame.draw.rect(surface, hi_color, hi_rect, border_radius=2)
            
            # Segment lines for style
            for seg_x in range(bar_x + 40, bar_x + fill_w, 40):
                pygame.draw.line(surface, (0, 0, 0), (seg_x, bar_y), (seg_x, bar_y + bar_height), 1)
        
        # Ornamental border
        pygame.draw.rect(surface, (120, 90, 50), bg_rect, 2, border_radius=3)
        # Corner studs
        for cx, cy in [(bar_x, bar_y), (bar_x + bar_w, bar_y + bar_height)]:
            pygame.draw.circle(surface, (150, 110, 50), (cx, cy), 4)
        for cx, cy in [(bar_x + bar_w, bar_y), (bar_x, bar_y + bar_height)]:
            pygame.draw.circle(surface, (150, 110, 50), (cx, cy), 4)
    
    def draw_minimap(self, surface):
        """Draw a minimap in the bottom-right corner."""
        if not self.world or not self.player or not self.enemy_manager:
            return
        
        mm_w, mm_h = 160, 120
        mm_x = VIRTUAL_WIDTH - mm_w - 16
        mm_y = VIRTUAL_HEIGHT - mm_h - 16
        
        mm_surf = pygame.Surface((mm_w, mm_h), pygame.SRCALPHA)
        mm_surf.fill((0, 0, 0, 120))
        pygame.draw.rect(mm_surf, (80, 70, 50, 160), (0, 0, mm_w, mm_h), 1)
        
        sx = mm_w / WORLD_WIDTH
        sy = mm_h / WORLD_HEIGHT
        
        zone = self.world.get_current_zone()
        if zone:
            for wall in zone.walls:
                rx = int(wall.x * sx)
                ry = int(wall.y * sy)
                rw = max(1, int(wall.width * sx))
                rh = max(1, int(wall.height * sy))
                pygame.draw.rect(mm_surf, (60, 55, 45, 180), (rx, ry, rw, rh))
        
        # Enemies
        for e in self.enemy_manager.enemies:
            ex = int(e.pos.x * sx)
            ey = int(e.pos.y * sy)
            c = (255, 200, 50, 200) if e.is_elite else (255, 60, 60, 180)
            pygame.draw.circle(mm_surf, c, (ex, ey), 2 if not e.is_elite else 3)
        
        # Boss
        if self.boss_manager.current_boss and self.boss_manager.current_boss.alive:
            b = self.boss_manager.current_boss
            bx = int(b.pos.x * sx)
            by = int(b.pos.y * sy)
            pulse = (math.sin(pygame.time.get_ticks() / 200) + 1) / 2
            r = int(4 + pulse * 2)
            pygame.draw.circle(mm_surf, (255, 30, 30, 220), (bx, by), r)
            pygame.draw.circle(mm_surf, (255, 30, 30, 100), (bx, by), r + 3, 1)
        
        # Pickups
        for p in self.pickups.pickups:
            px = int(p.pos.x * sx)
            py = int(p.pos.y * sy)
            pcolor = (160, 80, 220, 180) if p.kind == "soul" else (255, 60, 60, 160) if p.kind == "health" else (220, 200, 60, 160)
            pygame.draw.circle(mm_surf, pcolor, (px, py), 2)
        
        # Player dot
        px = int(self.player.pos.x * sx)
        py = int(self.player.pos.y * sy)
        pygame.draw.circle(mm_surf, (80, 180, 255, 230), (px, py), 3)
        if self.player.facing.length_squared() > 0:
            fx = int((self.player.pos.x + self.player.facing.x * 60) * sx)
            fy = int((self.player.pos.y + self.player.facing.y * 60) * sy)
            pygame.draw.line(mm_surf, (80, 180, 255, 150), (px, py), (fx, fy), 1)
        
        surface.blit(mm_surf, (mm_x, mm_y))
    
    def draw_menu(self, surface):
        """Draw animated main menu with ember particles."""
        surface.fill(COLOR_BLACK)
        
        # Draw ember particles
        for ember in self.menu_embers:
            ex, ey, evx, evy, esize, ealpha, elife, emaxlife = ember
            afrac = elife / emaxlife
            a = int(ealpha * afrac)
            color = (255, 140 + random.randint(0, 40), 30 + random.randint(0, 30))
            if esize > 1.5:
                gl = pygame.Surface((int(esize * 6), int(esize * 6)), pygame.SRCALPHA)
                pygame.draw.circle(gl, (255, 100, 20, max(0, min(255, a // 4))), (int(esize * 3), int(esize * 3)), int(esize * 3))
                surface.blit(gl, (int(ex - esize * 3), int(ey - esize * 3)), special_flags=pygame.BLEND_RGBA_ADD)
            pygame.draw.circle(surface, color, (int(ex), int(ey)), max(1, int(esize)))
        
        # Bottom gradient
        for i in range(200):
            alpha = min(255, i)
            y = VIRTUAL_HEIGHT - 200 + i
            pygame.draw.line(surface, (0, 0, 0), (0, y), (VIRTUAL_WIDTH, y))
        
        # Animated title glow
        time_ms = pygame.time.get_ticks()
        title_glow_extra = int((math.sin(time_ms / 800) + 1) / 2 * 15)
        self.ui.draw_glow_text(surface, "SOULFORGE",
                              (VIRTUAL_WIDTH // 2, 260),
                              self.ui.title_font, COLOR_GOLD, glow_size=4 + title_glow_extra // 10)
        
        draw_text(surface, "A Medieval Action Roguelite",
                 (VIRTUAL_WIDTH // 2, 330), 26, (140, 130, 110), center=True)
        
        # Decorative line
        line_w = 300
        line_y = 350
        pygame.draw.line(surface, (80, 65, 40), (VIRTUAL_WIDTH // 2 - line_w // 2, line_y),
                        (VIRTUAL_WIDTH // 2 + line_w // 2, line_y), 1)
        for ox in [-line_w // 2, line_w // 2]:
            pygame.draw.circle(surface, COLOR_GOLD, (VIRTUAL_WIDTH // 2 + ox, line_y), 3)
        pygame.draw.circle(surface, (150, 120, 60), (VIRTUAL_WIDTH // 2, line_y), 2)
        
        # Menu options with hover
        mouse_pos_virtual = self.display.screen_to_virtual(pygame.mouse.get_pos())
        options = [
            ("START RUN", (VIRTUAL_WIDTH // 2, 430)),
            ("QUIT", (VIRTUAL_WIDTH // 2, 500)),
        ]
        
        for text, pos in options:
            text_surface = self.ui.menu_font.render(text, True, COLOR_WHITE)
            rect = text_surface.get_rect(center=pos)
            hovered = rect.collidepoint(mouse_pos_virtual)
            color = COLOR_GOLD if hovered else COLOR_WHITE
            draw_text(surface, text, pos, 42, color, center=True, shadow=True)
            if hovered:
                uw = text_surface.get_width() + 20
                pygame.draw.line(surface, COLOR_GOLD,
                                (pos[0] - uw // 2, pos[1] + 24),
                                (pos[0] + uw // 2, pos[1] + 24), 2)
        
        # Controls
        controls = "WASD Move | Mouse Aim | LClick Attack | RClick Heavy | Space Dodge | F11 Fullscreen"
        draw_text(surface, controls,
                 (VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT - 40), 18, (80, 75, 65), center=True)
    
    def update_menu_embers(self, dt):
        """Spawn and update ember particles for the menu."""
        if random.random() < 0.3:
            x = random.uniform(0, VIRTUAL_WIDTH)
            y = VIRTUAL_HEIGHT + 10
            vx = random.uniform(-15, 15)
            vy = random.uniform(-80, -30)
            size = random.uniform(1.5, 4.0)
            alpha = random.randint(120, 200)
            lifetime = random.uniform(4, 8)
            self.menu_embers.append([x, y, vx, vy, size, alpha, lifetime, lifetime])
        
        new_embers = []
        for ember in self.menu_embers:
            ember[0] += ember[2] * dt
            ember[1] += ember[3] * dt
            ember[2] += random.uniform(-10, 10) * dt
            ember[4] *= (1 - 0.05 * dt)
            ember[6] -= dt
            if ember[6] > 0 and ember[4] > 0.3:
                new_embers.append(ember)
        self.menu_embers = new_embers[-200:]
    
    def run(self):
        """Main game loop with error handling"""
        print("Game starting...")
        frame_count = 0
        
        while self.running:
            try:
                dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds
                
                self.handle_events()
                self.update(dt)
                self.draw()
                
                frame_count += 1
                if frame_count % 300 == 0:  # Every 5 seconds at 60fps
                    print(f"Frame {frame_count}, State: {self.state}, FPS: {int(self.clock.get_fps())}")
                    
            except Exception as e:
                print(f"ERROR in game loop: {e}")
                import traceback
                traceback.print_exc()
                
                # Try to recover by going to menu
                print("Attempting to recover to menu...")
                self.state = STATE_MENU
                self.player = None
                self.world = None
                self.enemy_manager = None
                
                # Small delay to prevent rapid error spam
                pygame.time.delay(100)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
