"""
Soulforge - Utilities and Constants
"""

import pygame
import random
import math
from pygame.math import Vector2

# Screen settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# World size
WORLD_WIDTH = 2400
WORLD_HEIGHT = 2400

# Colors
COLOR_BLACK = (10, 10, 15)
COLOR_WHITE = (240, 240, 240)
COLOR_RED = (200, 50, 50)
COLOR_GREEN = (50, 180, 80)
COLOR_BLUE = (60, 120, 220)
COLOR_YELLOW = (220, 200, 50)
COLOR_GOLD = (255, 215, 0)
COLOR_PURPLE = (150, 50, 200)
COLOR_GRAY = (100, 100, 110)
COLOR_DARK_GRAY = (50, 50, 60)
COLOR_ORANGE = (220, 120, 50)
COLOR_CYAN = (80, 200, 220)

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_HUB = "hub"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"
STATE_UPGRADE = "upgrade"

# Zone types
ZONE_FOREST = "cursed_forest"
ZONE_KEEP = "fallen_keep"
ZONE_ABYSS = "abyss_gate"

ZONE_COLORS = {
    ZONE_FOREST: (20, 40, 20),
    ZONE_KEEP: (40, 35, 30),
    ZONE_ABYSS: (25, 15, 35)
}

# Direction vectors
DIRECTIONS = {
    "up": Vector2(0, -1),
    "down": Vector2(0, 1),
    "left": Vector2(-1, 0),
    "right": Vector2(1, 0),
    "upleft": Vector2(-0.707, -0.707),
    "upright": Vector2(0.707, -0.707),
    "downleft": Vector2(-0.707, 0.707),
    "downright": Vector2(0.707, 0.707)
}

def normalize_vector(vec):
    """Normalize a vector, return zero vector if too small"""
    if isinstance(vec, tuple):
        vec = Vector2(vec)
    if vec.length_squared() > 0:
        return vec.normalize()
    return Vector2(0, 0)

def distance(a, b):
    """Distance between two points"""
    if isinstance(a, tuple):
        a = Vector2(a)
    if isinstance(b, tuple):
        b = Vector2(b)
    return a.distance_to(b)

def lerp(a, b, t):
    """Linear interpolation"""
    return a + (b - a) * t

def clamp(value, min_val, max_val):
    """Clamp value between min and max"""
    return max(min_val, min(value, max_val))

def draw_pixel_rect(surface, color, rect, pixel_size=2):
    """Draw a pixel-art style rectangle"""
    x, y, w, h = rect
    # Snap to pixel grid
    x = (x // pixel_size) * pixel_size
    y = (y // pixel_size) * pixel_size
    w = (w // pixel_size) * pixel_size
    h = (h // pixel_size) * pixel_size
    pygame.draw.rect(surface, color, (x, y, w, h))

def draw_health_bar(surface, pos, size, current, maximum, color=None, bg_color=None):
    """Draw a health bar"""
    if color is None:
        color = COLOR_RED
    if bg_color is None:
        bg_color = COLOR_DARK_GRAY
    
    x, y = pos
    w, h = size
    
    # Background
    pygame.draw.rect(surface, bg_color, (x, y, w, h))
    
    # Health fill
    pct = current / max(maximum, 1)
    fill_w = int(w * pct)
    pygame.draw.rect(surface, color, (x, y, fill_w, h))
    
    # Border
    pygame.draw.rect(surface, COLOR_WHITE, (x, y, w, h), 1)

def draw_text(surface, text, pos, font_size=24, color=COLOR_WHITE, center=False, 
              shadow=True, shadow_color=COLOR_BLACK):
    """Draw text with optional shadow"""
    font = pygame.font.Font(None, font_size)
    
    if center:
        text_surface = font.render(text, True, color)
        pos = (pos[0] - text_surface.get_width() // 2, pos[1] - text_surface.get_height() // 2)
    
    if shadow:
        shadow_surf = font.render(text, True, shadow_color)
        surface.blit(shadow_surf, (pos[0] + 2, pos[1] + 2))
    
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, pos)

def get_direction_from_input(keys):
    """Get movement direction from WASD keys"""
    direction = Vector2(0, 0)
    
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        direction.y -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        direction.y += 1
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        direction.x -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        direction.x += 1
    
    if direction.length_squared() > 0:
        return direction.normalize()
    return direction

def get_mouse_world_pos(mouse_screen_pos, camera_offset):
    """Convert screen mouse position to world position"""
    return Vector2(mouse_screen_pos[0] + camera_offset.x, 
                   mouse_screen_pos[1] + camera_offset.y)

def angle_between(vec1, vec2):
    """Get angle between two vectors in degrees"""
    if isinstance(vec1, tuple):
        vec1 = Vector2(vec1)
    if isinstance(vec2, tuple):
        vec2 = Vector2(vec2)
    return vec1.angle_to(vec2)

def rotate_vector(vec, angle_degrees):
    """Rotate a vector by angle in degrees"""
    if isinstance(vec, tuple):
        vec = Vector2(vec)
    return vec.rotate(angle_degrees)

class Particle:
    """Simple particle effect"""
    def __init__(self, pos, velocity, color, lifetime, size=3):
        self.pos = Vector2(pos)
        self.velocity = Vector2(velocity)
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.alive = True
    
    def update(self, dt):
        self.pos += self.velocity * dt
        self.velocity *= 0.98  # Air resistance
        self.lifetime -= dt
        
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        color_with_alpha = (*self.color[:3], alpha)
        
        # Draw pixel
        pygame.draw.rect(surface, self.color, 
                        (x - self.size//2, y - self.size//2, self.size, self.size))

class Animation:
    """Simple animation handler"""
    def __init__(self, frames, frame_duration):
        self.frames = frames
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.timer = 0
        self.finished = False
    
    def update(self, dt):
        if self.finished and not self.loop:
            return
        
        self.timer += dt
        if self.timer >= self.frame_duration:
            self.timer = 0
            self.current_frame += 1
            
            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.finished = True
    
    def get_current(self):
        return self.frames[min(self.current_frame, len(self.frames) - 1)]
    
    def reset(self):
        self.current_frame = 0
        self.timer = 0
        self.finished = False

class ShakeManager:
    """Screen shake effect"""
    def __init__(self):
        self.intensity = 0
        self.duration = 0
        self.timer = 0
    
    def add_shake(self, intensity, duration):
        if intensity > self.intensity:
            self.intensity = intensity
            self.duration = duration
            self.timer = duration
    
    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt
            self.intensity = self.timer / self.duration
        else:
            self.intensity = 0
    
    def get_offset(self):
        if self.intensity <= 0:
            return Vector2(0, 0)
        
        return Vector2(
            random.uniform(-self.intensity, self.intensity) * 10,
            random.uniform(-self.intensity, self.intensity) * 10
        )

class FloatingText:
    """Floating damage/feedback text"""
    def __init__(self, text, pos, color, lifetime=1.0, size=20):
        self.text = text
        self.pos = Vector2(pos)
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.velocity = Vector2(0, -30)  # Float upward
        self.alive = True
    
    def update(self, dt):
        self.pos += self.velocity * dt
        self.lifetime -= dt
        
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        # Modulate size based on lifetime
        current_size = int(self.size * (1.0 + 0.5 * (1 - self.lifetime/self.max_lifetime)))
        
        draw_text(surface, self.text, (x, y), current_size, self.color, center=True, shadow=True)

def create_pixel_sprite(width, height, color, highlight=None):
    """Create a simple pixel-art style surface"""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # Base color
    pygame.draw.rect(surface, color, (0, 0, width, height))
    
    # Highlight
    if highlight:
        pygame.draw.rect(surface, highlight, (2, 2, width-4, height//3))
    
    # Border
    pygame.draw.rect(surface, (*[c*0.7 for c in color[:3]], 255), (0, 0, width, height), 2)
    
    return surface

class Timer:
    """Simple timer utility"""
    def __init__(self, duration):
        self.duration = duration
        self.elapsed = 0
        self.finished = False
        self.paused = False
    
    def update(self, dt):
        if not self.paused and not self.finished:
            self.elapsed += dt
            if self.elapsed >= self.duration:
                self.finished = True
    
    def reset(self):
        self.elapsed = 0
        self.finished = False
    
    def get_progress(self):
        return min(self.elapsed / self.duration, 1.0)
    
    def is_finished(self):
        return self.finished

class Cooldown:
    """Cooldown timer for abilities"""
    def __init__(self, duration):
        self.duration = duration
        self.remaining = 0
    
    def update(self, dt):
        if self.remaining > 0:
            self.remaining -= dt
            if self.remaining < 0:
                self.remaining = 0
    
    def start(self):
        self.remaining = self.duration
    
    def ready(self):
        return self.remaining <= 0
    
    def get_ratio(self):
        return 1 - (self.remaining / self.duration)


# ============================================================
# VISUAL EFFECTS SYSTEM (IMMEDIATE IMPROVEMENTS)
# ============================================================

class ParticleSystem:
    """Global particle effect manager"""
    def __init__(self):
        self.particles = []
        self.blood_pools = []
        self.hit_stops = []  # For hit pause effects
        # Ambient particles
        self.ambient_particles = []
        self.ambient_timer = 0
        self.ambient_zone = ZONE_FOREST
    
    def update(self, dt):
        """Update all particles"""
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.alive]
        # Blood pools
        for pool in self.blood_pools:
            pool.update(dt)
        self.blood_pools = [p for p in self.blood_pools if p.alive]
        # Ambient particles
        for p in self.ambient_particles:
            p.update(dt)
        self.ambient_particles = [p for p in self.ambient_particles if p.alive]
        self.update_ambient(dt)
    
    def set_ambient_zone(self, zone_type):
        """Set the ambient zone type for particle generation"""
        self.ambient_zone = zone_type
    
    def update_ambient(self, dt):
        """Spawn and update ambient particles"""
        self.ambient_timer -= dt
        if self.ambient_timer <= 0:
            self.ambient_timer = random.uniform(0.15, 0.6)
            # We need camera_offset to spawn offscreen - will be set by game loop
            if hasattr(self, '_camera_offset') and self._camera_offset is not None:
                cam = self._camera_offset
                sw = getattr(self, '_surface_w', 1920)
                sh = getattr(self, '_surface_h', 1080)
                # Spawn at the top edge of visible area
                x = cam.x + random.uniform(0, sw)
                y = cam.y - 20
                if self.ambient_zone == ZONE_FOREST:
                    colors = [(120, 80, 30), (140, 100, 40), (60, 90, 40), (90, 60, 25)]
                    p = AmbientParticle(Vector2(x, y), Vector2(random.uniform(-15, 15), random.uniform(20, 50)),
                                        random.choice(colors), lifetime=random.uniform(4, 8),
                                        size=random.randint(3, 6), zone_type="forest")
                    self.ambient_particles.append(p)
                elif self.ambient_zone == ZONE_KEEP:
                    colors = [(130, 120, 100), (150, 140, 120), (110, 100, 80)]
                    p = AmbientParticle(Vector2(x, y), Vector2(random.uniform(-5, 5), random.uniform(10, 30)),
                                        random.choice(colors), lifetime=random.uniform(3, 6),
                                        size=random.randint(1, 3), zone_type="keep")
                    self.ambient_particles.append(p)
                elif self.ambient_zone == ZONE_ABYSS:
                    colors = [(140, 60, 200), (100, 40, 160), (180, 120, 220)]
                    p = AmbientParticle(Vector2(x, y), Vector2(random.uniform(-10, 10), random.uniform(-20, 20)),
                                        random.choice(colors), lifetime=random.uniform(2, 5),
                                        size=random.randint(2, 4), zone_type="abyss")
                    self.ambient_particles.append(p)
        # Cap ambient particles for performance
        if len(self.ambient_particles) > 60:
            self.ambient_particles = self.ambient_particles[-60:]
        # Update ambient particles
        for p in self.ambient_particles[:]:
            p.update(dt)
            if not p.alive:
                self.ambient_particles.remove(p)
    
    def draw(self, surface, camera_offset):
        sw = surface.get_width()
        sh = surface.get_height()
        for pool in self.blood_pools:
            sx = int(pool.pos.x - camera_offset.x)
            sy = int(pool.pos.y - camera_offset.y)
            if -40 < sx < sw + 40 and -40 < sy < sh + 40:
                pool.draw(surface, camera_offset)
        for p in self.ambient_particles:
            sx = int(p.pos.x - camera_offset.x)
            sy = int(p.pos.y - camera_offset.y)
            if -40 < sx < sw + 40 and -40 < sy < sh + 40:
                p.draw(surface, camera_offset)
        for particle in self.particles:
            particle.draw(surface, camera_offset)
    
    def draw_blood_pools_only(self, surface, camera_offset):
        """Draw only blood pools (called beneath entities)"""
        sw = surface.get_width()
        sh = surface.get_height()
        for pool in self.blood_pools:
            sx = int(pool.pos.x - camera_offset.x)
            sy = int(pool.pos.y - camera_offset.y)
            if -40 < sx < sw + 40 and -40 < sy < sh + 40:
                pool.draw(surface, camera_offset)
    
    def emit_hit_sparks(self, pos, direction, color=None, intensity=1.0, is_critical=False):
        """Emit sparks on hit impact
        
        Args:
            pos: Vector2 hit position
            direction: Vector2 hit direction (normalized)
            color: Optional color, defaults to yellow/orange
            intensity: 0.5 to 2.0 multiplier for particle count
            is_critical: If true, creates more dramatic effect
        """
        if color is None:
            color = COLOR_GOLD if is_critical else COLOR_ORANGE
        
        base_count = 8 if is_critical else 5
        count = int(base_count * intensity)
        
        for i in range(count):
            # Spread particles in cone opposite to hit direction
            angle_spread = 60 if not is_critical else 90
            angle = random.uniform(-angle_spread/2, angle_spread/2)
            spread_dir = rotate_vector(direction, angle)
            
            speed = random.uniform(80, 180) * (1.5 if is_critical else 1.0)
            vel = spread_dir * speed
            
            size = random.randint(2, 5) if is_critical else random.randint(2, 4)
            lifetime = random.uniform(0.2, 0.4)
            
            # Vary color slightly
            color_var = tuple(max(0, min(255, c + random.randint(-30, 30))) for c in color[:3])
            
            self.particles.append(SparkParticle(pos, vel, color_var, lifetime, size))
    
    def emit_blood_spray(self, pos, direction, count=10):
        """Blood effect for enemy death or heavy hits"""
        for _ in range(count):
            spread = random.uniform(-45, 45)
            vel_dir = rotate_vector(direction, spread)
            speed = random.uniform(50, 150)
            vel = vel_dir * speed
            
            size = random.randint(3, 6)
            lifetime = random.uniform(0.4, 0.8)
            
            # Blood colors: dark red to bright red
            blood_color = (random.randint(100, 180), random.randint(10, 40), random.randint(20, 60))
            
            self.particles.append(BloodParticle(pos, vel, blood_color, lifetime, size))
    
    def emit_death_burst(self, pos, color, size=60, count=15):
        """Explosion of particles on enemy death"""
        # Cap total particles
        if len(self.particles) > 400:
            count = min(count, 6)
        for i in range(count):
            angle = (360 / count) * i + random.uniform(-10, 10)
            rad = math.radians(angle)
            direction = Vector2(math.cos(rad), math.sin(rad))
            speed = random.uniform(100, 250)
            vel = direction * speed
            
            p_size = random.randint(4, 8)
            lifetime = random.uniform(0.3, 0.6)
            
            self.particles.append(DeathParticle(pos, vel, color, lifetime, p_size))
        
        # Add some "soul" particles that float up
        for _ in range(5):
            vel = Vector2(random.uniform(-30, 30), random.uniform(-80, -150))
            self.particles.append(SoulParticle(pos, vel, COLOR_PURPLE, 1.0, 4))
    
    def emit_trail(self, pos, color, velocity, is_dash=False):
        """Trail effect behind fast-moving entities"""
        if is_dash:
            # Longer, more dramatic dash trail
            vel = Vector2(random.uniform(-20, 20), random.uniform(-20, 20))
            lifetime = random.uniform(0.2, 0.35)
            size = random.randint(4, 7)
            alpha_color = (*color[:3], 150)
            self.particles.append(TrailParticle(pos.copy(), vel, alpha_color, lifetime, size))
        else:
            # Subtle movement trail
            if random.random() < 0.3:  # 30% chance per frame
                vel = Vector2(random.uniform(-10, 10), random.uniform(-10, 10))
                lifetime = random.uniform(0.15, 0.25)
                size = random.randint(2, 3)
                self.particles.append(TrailParticle(pos.copy(), vel, color, lifetime, size))
    
    def emit_dust(self, pos, intensity=1.0):
        """Dust kickup from landing/dashing"""
        count = int(6 * intensity)
        for _ in range(count):
            angle = random.uniform(0, 180)  # Upward arc
            rad = math.radians(angle)
            direction = Vector2(math.cos(rad), -math.sin(rad))
            speed = random.uniform(30, 100)
            vel = direction * speed
            
            gray = random.randint(80, 120)
            color = (gray, gray, gray - 10)
            lifetime = random.uniform(0.3, 0.5)
            size = random.randint(3, 6)
            
            self.particles.append(DustParticle(pos, vel, color, lifetime, size))
    
    def emit_level_up_sparkles(self, pos):
        """Celebration effect on level up"""
        for i in range(24):
            angle = (360 / 24) * i
            rad = math.radians(angle)
            direction = Vector2(math.cos(rad), math.sin(rad))
            speed = random.uniform(150, 300)
            vel = direction * speed
            
            colors = [COLOR_GOLD, COLOR_YELLOW, COLOR_WHITE, COLOR_ORANGE]
            color = random.choice(colors)
            lifetime = random.uniform(0.5, 0.8)
            size = random.randint(3, 6)
            
            self.particles.append(SparkleParticle(pos, vel, color, lifetime, size))
    
    def emit_footstep_dust(self, pos, direction):
        """Small dust puff at player's feet while moving"""
        if len(self.particles) > 300:
            return
        offset = Vector2(random.uniform(-5, 5), random.uniform(2, 8))
        vel = Vector2(random.uniform(-20, 20), random.uniform(-15, 5))
        color = (90 + random.randint(0, 30), 80 + random.randint(0, 20), 60 + random.randint(0, 20))
        self.particles.append(DustParticle(pos + offset, vel, color, random.uniform(0.15, 0.3), random.randint(2, 4)))
    
    def emit_blood_pool(self, pos, size=12):
        """Spawn a persistent blood pool"""
        # Cap at 50 blood pools for performance
        if len(self.blood_pools) >= 50:
            self.blood_pools.pop(0)
        self.blood_pools.append(BloodPool(pos, size))
    
    def clear(self):
        """Clear all particles and blood pools"""
        self.particles.clear()
        self.blood_pools.clear()


class SparkParticle(Particle):
    """Fast-moving spark that fades quickly"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.gravity = Vector2(0, 200)  # Sparks fall
    
    def update(self, dt):
        self.velocity += self.gravity * dt
        super().update(dt)
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        # Draw as elongated line for motion blur effect
        vel_mag = self.velocity.length()
        if vel_mag > 50:
            dx = -self.velocity.x / vel_mag * self.size
            dy = -self.velocity.y / vel_mag * self.size
            pygame.draw.line(surface, self.color, (x, y), (int(x + dx), int(y + dy)), 2)
        else:
            pygame.draw.rect(surface, self.color, (x - self.size//2, y - self.size//2, self.size, self.size))


class BloodParticle(Particle):
    """Blood that splatters and sticks briefly"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.stick_timer = 0
        self.sticking = False
    
    def update(self, dt):
        if not self.sticking:
            self.velocity *= 0.95  # Air resistance
            self.pos += self.velocity * dt
            
            # Slow down and start sticking
            if self.velocity.length() < 20:
                self.stick_timer += dt
                if self.stick_timer > 0.1:
                    self.sticking = True
        
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        if self.sticking:
            # Flatten when sticking
            pygame.draw.ellipse(surface, self.color, 
                              (x - self.size, y - self.size//3, self.size * 2, self.size//1.5))
        else:
            pygame.draw.circle(surface, self.color, (x, y), self.size)


class DeathParticle(Particle):
    """Big dramatic explosion particle"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.rotation = random.uniform(0, 360)
        self.rot_speed = random.uniform(-180, 180)
    
    def update(self, dt):
        super().update(dt)
        self.rotation += self.rot_speed * dt
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(255 * (self.lifetime / self.max_lifetime) ** 0.5)
        color_with_alpha = (*self.color[:3], min(255, alpha))
        
        # Draw with rotation
        size = int(self.size * (0.5 + 0.5 * (self.lifetime / self.max_lifetime)))
        points = []
        for i in range(5):  # Star/pentagon shape
            angle = math.radians(self.rotation + i * 72)
            px = x + math.cos(angle) * size
            py = y + math.sin(angle) * size
            points.append((px, py))
        
        if len(points) >= 3:
            pygame.draw.polygon(surface, color_with_alpha, points)


class SoulParticle(Particle):
    """Floating soul that drifts upward"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.glow_intensity = 0
    
    def update(self, dt):
        # Gentle wobble
        self.velocity.x += math.sin(pygame.time.get_ticks() / 200) * 10 * dt
        self.pos += self.velocity * dt
        self.velocity *= 0.98  # Slow down
        
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        # Pulsing glow
        pulse = (math.sin(pygame.time.get_ticks() / 100) + 1) / 2
        glow_size = self.size + int(pulse * 4)
        
        # Glow
        pygame.draw.circle(surface, (*self.color[:3], 50), (x, y), glow_size)
        # Core
        pygame.draw.circle(surface, self.color, (x, y), self.size)
        # Highlight
        pygame.draw.circle(surface, COLOR_WHITE, (x - 1, y - 1), self.size // 2)


class TrailParticle(Particle):
    """Subtle trail behind moving objects"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
    
    def update(self, dt):
        super().update(dt)
        self.size *= 0.95  # Shrink over time
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(100 * (self.lifetime / self.max_lifetime))
        color_with_alpha = (*self.color[:3], alpha)
        
        pygame.draw.circle(surface, color_with_alpha, (x, y), int(self.size))


class DustParticle(Particle):
    """Dust cloud that expands"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.expansion_rate = 20  # Pixels per second
    
    def update(self, dt):
        super().update(dt)
        self.size += self.expansion_rate * dt
        self.pos += self.velocity * dt
        self.velocity *= 0.9
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        alpha = int(150 * (self.lifetime / self.max_lifetime))
        color_with_alpha = (*self.color[:3], alpha)
        
        pygame.draw.circle(surface, color_with_alpha, (x, y), int(self.size))


class SparkleParticle(Particle):
    """Twinkling particle for celebrations"""
    def __init__(self, pos, velocity, color, lifetime, size):
        super().__init__(pos, velocity, color, lifetime, size)
        self.twinkle_freq = random.uniform(10, 30)
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        # Twinkle effect
        twinkle = (math.sin(pygame.time.get_ticks() / self.twinkle_freq) + 1) / 2
        alpha = int(255 * (self.lifetime / self.max_lifetime) * twinkle)
        
        if alpha > 50:
            pygame.draw.circle(surface, (*self.color[:3], min(255, alpha)), (x, y), self.size)
            # Cross shape for sparkle
            pygame.draw.line(surface, self.color, (x - self.size, y), (x + self.size, y), 2)
            pygame.draw.line(surface, self.color, (x, y - self.size), (x, y + self.size), 2)


class AmbientParticle(Particle):
    """Gentle floating particle for zone atmosphere (leaves, dust, void motes)"""
    def __init__(self, pos, velocity, color, lifetime, size, zone_type="forest"):
        super().__init__(pos, velocity, color, lifetime, size)
        self.zone_type = zone_type
        self.phase = random.uniform(0, math.pi * 2)
        self.sway_speed = random.uniform(1.5, 3.0)
        self.sway_amp = random.uniform(10, 30)
        self.rot = random.uniform(0, 360)
        self.rot_speed = random.uniform(-60, 60)
        self.base_x = pos.x

    def update(self, dt):
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
            return
        t = 1 - self.lifetime / self.max_lifetime
        # Sway horizontally
        self.pos.x = self.base_x + math.sin(pygame.time.get_ticks() / 1000 * self.sway_speed + self.phase) * self.sway_amp
        self.pos.y += self.velocity.y * dt
        self.rot += self.rot_speed * dt
        # Gradually slow vertical drift
        self.velocity.y *= (1 - 0.3 * dt)

    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        sw = surface.get_width()
        sh = surface.get_height()
        if x < -40 or x > sw + 40 or y < -40 or y > sh + 40:
            return
        alpha = int(180 * (self.lifetime / self.max_lifetime))
        if self.zone_type == "forest":
            # Rotating leaf shape
            s = self.size
            pts = [(0, -s), (s * 0.8, s * 0.3), (0, s), (-s * 0.8, s * 0.3)]
            rad = math.radians(self.rot)
            rotated = []
            for px, py in pts:
                rx = px * math.cos(rad) - py * math.sin(rad)
                ry = px * math.sin(rad) + py * math.cos(rad)
                rotated.append((x + int(rx), y + int(ry)))
            c = self.color[:3]
            pygame.draw.polygon(surface, c, rotated)
        elif self.zone_type == "keep":
            # Dust mote
            pygame.draw.circle(surface, self.color[:3], (x, y), self.size)
            pygame.draw.circle(surface, (min(255, self.color[0]+40), min(255, self.color[1]+40), min(255, self.color[2]+40)), (x, y), max(1, self.size-1))
        elif self.zone_type == "abyss":
            # Glowing void mote
            pygame.draw.circle(surface, (*self.color[:3], alpha // 3), (x, y), self.size + 3)
            pygame.draw.circle(surface, (*self.color[:3],), (x, y), self.size)
            pygame.draw.circle(surface, (255, 255, 255), (x, y), max(1, self.size - 2))


class BloodPool:
    """Persistent blood pool on the ground"""
    def __init__(self, pos, size=12):
        self.pos = Vector2(pos)
        self.size = size
        self.alpha = 180
        self.lifetime = 15.0  # seconds before fully fading
        self.max_lifetime = 15.0
        self.alive = True
        # Random shape offsets for natural look
        rng = random.Random()
        self.blobs = []
        for _ in range(rng.randint(3, 6)):
            ox = rng.uniform(-size * 0.4, size * 0.4)
            oy = rng.uniform(-size * 0.3, size * 0.3)
            r = rng.uniform(size * 0.3, size * 0.7)
            self.blobs.append((ox, oy, r))

    def update(self, dt):
        self.lifetime -= dt
        fade_start = 5.0
        if self.lifetime < fade_start:
            self.alpha = int(180 * (self.lifetime / fade_start))
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        if self.alpha <= 5:
            return
        for ox, oy, r in self.blobs:
            dark_red = (100 + int(20 * (self.alpha / 180)),
                        10 + int(5 * (self.alpha / 180)),
                        10 + int(5 * (self.alpha / 180)))
            pygame.draw.circle(surface, dark_red, (x + int(ox), y + int(oy)), int(r))


class DamageNumber:
    """Floating damage number with style"""
    def __init__(self, value, pos, is_critical=False, is_heal=False):
        self.value = int(value)
        self.pos = Vector2(pos)
        self.is_critical = is_critical
        self.is_heal = is_heal
        
        # Visual properties
        self.velocity = Vector2(random.uniform(-15, 15), -90 if is_critical else -60)
        self.lifetime = 1.2 if is_critical else 0.8
        self.max_lifetime = self.lifetime
        
        # Color
        if is_heal:
            self.color = COLOR_GREEN
        elif is_critical:
            self.color = COLOR_GOLD
        else:
            self.color = COLOR_WHITE
        
        # Size
        if is_critical:
            self.base_size = 32
            self.shake = 3
        else:
            self.base_size = 22
            self.shake = 0
        
        self.alive = True
        self.text = str(self.value)
    
    def update(self, dt):
        self.pos += self.velocity * dt
        self.velocity.x *= 0.95  # Horizontal friction
        self.velocity.y += 100 * dt  # Gravity
        
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface, camera_offset):
        x = int(self.pos.x - camera_offset.x)
        y = int(self.pos.y - camera_offset.y)
        
        # Calculate current size with bounce effect
        progress = 1 - (self.lifetime / self.max_lifetime)
        if progress < 0.2:
            # Pop in
            size_mult = 1.0 + progress * 2.5
        else:
            # Fade out
            size_mult = 1.0
        
        current_size = int(self.base_size * size_mult)
        
        # Screen shake for crits
        if self.is_critical:
            x += random.randint(-self.shake, self.shake)
            y += random.randint(-self.shake, self.shake)
        
        # Fade alpha
        alpha = int(255 * min(1.0, self.lifetime / 0.3)) if self.lifetime < 0.3 else 255
        
        # Draw with shadow
        font = pygame.font.Font(None, current_size)
        
        # Shadow
        shadow_surf = font.render(self.text, True, (0, 0, 0))
        shadow_surf.set_alpha(alpha)
        surface.blit(shadow_surf, (x - shadow_surf.get_width()//2 + 2, y + 2))
        
        # Main text
        text_surf = font.render(self.text, True, self.color)
        text_surf.set_alpha(alpha)
        surface.blit(text_surf, (x - text_surf.get_width()//2, y))
        
        # Crit indicator
        if self.is_critical:
            crit_text = "CRIT!"
            crit_surf = pygame.font.Font(None, 20).render(crit_text, True, COLOR_RED)
            surface.blit(crit_surf, (x - crit_surf.get_width()//2, y - 25))


class ScreenTransition:
    """Handles fade-to-black and fade-from-black transitions between game states"""
    STATE_IDLE = 0
    STATE_FADE_OUT = 1
    STATE_FADE_IN = 2

    def __init__(self, duration=0.5):
        self.state = self.STATE_IDLE
        self.alpha = 0.0
        self.duration = duration
        self.timer = 0.0
        self.pending_action = None
        self._overlay = None

    def _get_overlay(self, width=1920, height=1080):
        if self._overlay is None or self._overlay.get_size() != (width, height):
            self._overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        return self._overlay

    def start_fade_out(self, callback, duration=None):
        """Begin fading to black. When complete, call callback, then fade back in."""
        self.state = self.STATE_FADE_OUT
        self.timer = 0.0
        self.alpha = 0.0
        self.duration = duration or self.duration
        self.pending_action = callback

    def update(self, dt):
        if self.state == self.STATE_IDLE:
            return
        self.timer += dt
        t = min(1.0, self.timer / self.duration)
        if self.state == self.STATE_FADE_OUT:
            self.alpha = t
            if t >= 1.0:
                # Execute the pending action
                if self.pending_action:
                    self.pending_action()
                    self.pending_action = None
                self.state = self.STATE_FADE_IN
                self.timer = 0.0
        elif self.state == self.STATE_FADE_IN:
            self.alpha = 1.0 - t
            if t >= 1.0:
                self.alpha = 0.0
                self.state = self.STATE_IDLE

    def draw(self, surface):
        if self.state == self.STATE_IDLE or self.alpha <= 0.01:
            return
        overlay = self._get_overlay(surface.get_width(), surface.get_height())
        a = int(255 * max(0.0, min(1.0, self.alpha)))
        overlay.fill((0, 0, 0, a))
        surface.blit(overlay, (0, 0))

    @property
    def is_transitioning(self):
        return self.state != self.STATE_IDLE


class HitStopManager:
    """Manages hit stop/pause for impact feel - FIXED to prevent long freezes"""
    def __init__(self):
        self.freeze_time = 0
        self.slow_motion = False
        self.slow_factor = 1.0
        self.max_freeze = 0.2  # Maximum 200ms freeze (safety cap)
        self.total_frozen = 0  # Track total frozen time for debugging
    
    def trigger(self, duration, slow_mo_duration=0):
        """Trigger a hit stop
        
        Args:
            duration: Seconds to freeze completely (max 0.2s)
            slow_mo_duration: Additional seconds of slow motion
        """
        # Safety cap to prevent long freezes
        safe_duration = min(duration, self.max_freeze)
        self.freeze_time = safe_duration
        self.total_frozen = 0
        
        if slow_mo_duration > 0:
            self.slow_motion = True
            self.slow_factor = 0.3
    
    def update(self, dt):
        """Update hit stop, returns effective dt to use"""
        # Cap dt to prevent issues with lag spikes
        safe_dt = min(dt, 0.1)  # Max 100ms per frame
        
        if self.freeze_time > 0:
            self.freeze_time -= safe_dt
            self.total_frozen += safe_dt
            
            if self.freeze_time <= 0:
                # Freeze just ended, return remaining time
                remaining = abs(self.freeze_time)
                self.freeze_time = 0
                # During freeze, only update particles/effects, not game logic
                # Return 0 to freeze game logic
                return 0
            
            # Still frozen - return 0 to freeze game logic
            return 0
        
        if self.slow_motion:
            self.slow_factor = min(1.0, self.slow_factor + safe_dt * 2)
            if self.slow_factor >= 1.0:
                self.slow_motion = False
        
        return safe_dt * self.slow_factor
    
    def is_frozen(self):
        return self.freeze_time > 0
    
    def reset(self):
        """Emergency reset if things go wrong"""
        self.freeze_time = 0
        self.slow_motion = False
        self.slow_factor = 1.0
        self.total_frozen = 0
