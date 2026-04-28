"""
Soulforge - Pickup System
Drops souls as orbs, plus health flasks and stamina shards from elites/bosses.
Items pop out on spawn, magnet to the player when in range, and self-collect.
"""

import math
import random
import pygame
from pygame.math import Vector2

from utils import COLOR_PURPLE, COLOR_GOLD, COLOR_RED


SOUL = "soul"
HEALTH = "health"
STAMINA = "stamina"


class Pickup:
    def __init__(self, pos, kind, value):
        self.pos = Vector2(pos)
        # Initial pop-out velocity (fans out from the kill site)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(80, 180)
        self.vel = Vector2(math.cos(angle) * speed,
                           math.sin(angle) * speed - 40)
        self.kind = kind
        self.value = value
        self.lifetime = 30.0
        self.alive = True
        self.bob_phase = random.random() * math.pi * 2
        self.spawn_time = pygame.time.get_ticks()

    def update(self, dt, player):
        # Pop-out friction
        if self.vel.length_squared() > 1:
            self.pos += self.vel * dt
            self.vel *= 0.86

        # Magnet behavior
        diff = player.pos - self.pos
        d = diff.length()

        # Different magnet/pickup ranges per kind
        if self.kind == SOUL:
            magnet_range, pickup_range = 160, 22
        else:
            magnet_range, pickup_range = 90, 20

        if d < pickup_range:
            self.alive = False
            return True
        if 0 < d < magnet_range:
            # Stronger pull the closer you get
            t = 1.0 - (d / magnet_range)
            speed = 100 + t * 800
            self.pos += diff.normalize() * speed * dt

        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
        return False

    def draw(self, surface, camera_offset):
        sx = int(self.pos.x - camera_offset.x)
        sy = int(self.pos.y - camera_offset.y
                - 4 - math.sin(pygame.time.get_ticks() / 220 + self.bob_phase) * 3)

        # Blink near despawn
        if self.lifetime < 3.0 and int(self.lifetime * 8) % 2 == 0:
            return

        if self.kind == SOUL:
            self._draw_soul(surface, sx, sy)
        elif self.kind == HEALTH:
            self._draw_health(surface, sx, sy)
        elif self.kind == STAMINA:
            self._draw_stamina(surface, sx, sy)

    def _draw_soul(self, surface, sx, sy):
        pulse = (math.sin(pygame.time.get_ticks() / 200 + self.bob_phase) + 1) * 0.5
        # Outer glow (additive)
        glow_r = 14 + int(pulse * 4)
        glow = pygame.Surface((glow_r * 2 + 4, glow_r * 2 + 4), pygame.SRCALPHA)
        gcx = glow.get_width() // 2
        for i in range(glow_r, 0, -1):
            alpha = int(60 * (1 - i / glow_r) ** 1.6)
            pygame.draw.circle(glow, (160, 80, 220, alpha), (gcx, gcx), i)
        surface.blit(glow, (sx - gcx, sy - gcx),
                     special_flags=pygame.BLEND_RGBA_ADD)
        # Core orb
        pygame.draw.circle(surface, (60, 25, 90), (sx, sy), 6)
        pygame.draw.circle(surface, (180, 130, 240), (sx, sy), 5)
        pygame.draw.circle(surface, (240, 220, 255), (sx - 1, sy - 2), 2)
        # Trailing wisp
        wisp_y = sy - int(8 + pulse * 4)
        pygame.draw.circle(surface, (140, 90, 200), (sx, wisp_y), 2)

    def _draw_health(self, surface, sx, sy):
        # Glow
        glow = pygame.Surface((26, 26), pygame.SRCALPHA)
        for i in range(10, 0, -1):
            pygame.draw.circle(glow, (200, 60, 60, int(40 * (1 - i / 10) ** 1.5)),
                               (13, 13), i)
        surface.blit(glow, (sx - 13, sy - 13), special_flags=pygame.BLEND_RGBA_ADD)
        # Cork
        pygame.draw.rect(surface, (90, 60, 30), (sx - 3, sy - 8, 6, 3))
        # Bottle
        pygame.draw.rect(surface, (40, 8, 8), (sx - 5, sy - 6, 10, 12), border_radius=2)
        pygame.draw.rect(surface, (200, 30, 30), (sx - 4, sy - 4, 8, 9))
        # Liquid shine
        pygame.draw.line(surface, (255, 140, 140), (sx - 3, sy - 3), (sx - 3, sy + 3))
        # Highlight on glass
        pygame.draw.line(surface, (255, 200, 200), (sx + 2, sy - 2), (sx + 2, sy + 1))

    def _draw_stamina(self, surface, sx, sy):
        glow = pygame.Surface((20, 20), pygame.SRCALPHA)
        for i in range(8, 0, -1):
            pygame.draw.circle(glow, (240, 200, 60, int(50 * (1 - i / 8) ** 1.5)),
                               (10, 10), i)
        surface.blit(glow, (sx - 10, sy - 10), special_flags=pygame.BLEND_RGBA_ADD)
        # Diamond shard
        pts = [(sx, sy - 7), (sx + 4, sy), (sx, sy + 5), (sx - 4, sy)]
        pygame.draw.polygon(surface, (220, 180, 50), pts)
        pygame.draw.polygon(surface, (255, 235, 130), pts, 1)
        pygame.draw.line(surface, (255, 250, 200), (sx - 1, sy - 5), (sx - 2, sy - 1))


class PickupManager:
    def __init__(self):
        self.pickups = []

    def spawn_soul(self, pos, total_value):
        """Split soul reward across 1-5 orbs so they fan out visually."""
        if total_value <= 0:
            return
        count = max(1, min(5, total_value // 4))
        per = max(1, total_value // count)
        remainder = total_value - per * count
        for i in range(count):
            v = per + (1 if i < remainder else 0)
            self.pickups.append(Pickup(pos, SOUL, v))

    def spawn_health(self, pos, amount=25):
        self.pickups.append(Pickup(pos, HEALTH, amount))

    def spawn_stamina(self, pos, amount=40):
        self.pickups.append(Pickup(pos, STAMINA, amount))

    def update(self, dt, player, particles=None):
        """Update all pickups; collected ones apply effect to player."""
        for p in self.pickups[:]:
            collected = p.update(dt, player)
            if collected:
                if p.kind == SOUL:
                    player.souls += p.value
                    player.run_souls += p.value
                    if particles:
                        particles.emit_hit_sparks(p.pos, Vector2(0, -1),
                                                  color=COLOR_PURPLE,
                                                  intensity=0.4)
                elif p.kind == HEALTH:
                    player.heal(p.value)
                    if particles:
                        particles.emit_hit_sparks(p.pos, Vector2(0, -1),
                                                  color=COLOR_RED,
                                                  intensity=0.6)
                elif p.kind == STAMINA:
                    player.stamina = min(player.stamina + p.value, player.max_stamina)
                    if particles:
                        particles.emit_hit_sparks(p.pos, Vector2(0, -1),
                                                  color=COLOR_GOLD,
                                                  intensity=0.5)
            if not p.alive and p in self.pickups:
                self.pickups.remove(p)

    def draw(self, surface, camera_offset):
        for p in self.pickups:
            p.draw(surface, camera_offset)

    def clear(self):
        self.pickups.clear()
