"""
Soulforge - UI System
"""

import pygame
import math
from pygame.math import Vector2
from utils import *

class UIManager:
    """Manages all UI elements"""
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Fonts cached in __init__
        self.title_font = pygame.font.Font(None, 64)
        self.menu_font = pygame.font.Font(None, 48)
        self.normal_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
        self.souls_font = pygame.font.Font(None, 36)
        self.level_font = pygame.font.Font(None, 24)
        self.timer_font = pygame.font.Font(None, 38)
        self.dodge_font = pygame.font.Font(None, 16)
        
        # UI State
        self.notifications = []
        self.notification_timer = 0
        
        # Menu positions
        self.title_y = screen_height // 4
        
        # Upgrade cards positions
        self.upgrade_card_width = 300
        self.upgrade_card_height = 400
        self.upgrade_card_spacing = 40
        
        # End screen data
        self.end_screen_data = None
    
    def show_notification(self, text, color=COLOR_WHITE, duration=2.0):
        """Show a floating notification"""
        self.notifications.append({"text": text, "color": color, "timer": duration, "alpha": 255})
    
    def update(self, dt):
        """Update UI animations"""
        for notif in self.notifications[:]:
            notif["timer"] -= dt
            notif["alpha"] = int(255 * (notif["timer"] / 2.0))
            if notif["timer"] <= 0:
                self.notifications.remove(notif)
    
    def draw_menu(self, surface):
        """Draw main menu"""
        # Background
        surface.fill(COLOR_BLACK)
        
        # Title
        title_text = "SOULFORGE"
        self.draw_glow_text(surface, title_text, 
                          (self.screen_width // 2, self.title_y),
                          self.title_font, COLOR_GOLD, glow_size=4)
        
        # Subtitle
        draw_text(surface, "A Medieval Action Roguelite",
                 (self.screen_width // 2, self.title_y + 70),
                 28, COLOR_GRAY, center=True)
        
        # Menu options
        options = [
            ("START RUN", (self.screen_width // 2, self.screen_height // 2)),
            ("CONTROLS", (self.screen_width // 2, self.screen_height // 2 + 60)),
            ("QUIT", (self.screen_width // 2, self.screen_height // 2 + 120))
        ]
        
        mouse_pos = pygame.mouse.get_pos()
        
        for text, pos in options:
            # Check hover
            text_surface = self.menu_font.render(text, True, COLOR_WHITE)
            rect = text_surface.get_rect(center=pos)
            
            if rect.collidepoint(mouse_pos):
                color = COLOR_GOLD
                scale = 1.1
            else:
                color = COLOR_WHITE
                scale = 1.0
            
            draw_text(surface, text, pos, 42, color, center=True)
        
        # Controls info at bottom
        controls_text = "WASD: Move | Mouse: Aim/Attack | Space: Dodge"
        draw_text(surface, controls_text,
                 (self.screen_width // 2, self.screen_height - 50),
                 20, COLOR_GRAY, center=True)
    
    def draw_hud(self, surface, player, run_time, difficulty_level):
        """Draw in-game HUD"""
        # ---- Top-left status panel (HP + stamina) ----
        # ---- Top-left status panel (HP + stamina) ----
        panel_x, panel_y = 16, 16
        panel_w, panel_h = 290, 78
        # Panel background with soft border
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((10, 10, 15, 180))
        pygame.draw.rect(panel, (60, 50, 35, 220), panel.get_rect(), 2, border_radius=4)
        surface.blit(panel, (panel_x, panel_y))

        # HP bar
        hp_bar_width = 250
        hp_bar_height = 22
        hp_x = panel_x + 20
        hp_y = panel_y + 12
        # Background trough
        pygame.draw.rect(surface, (20, 18, 18), (hp_x - 1, hp_y - 1, hp_bar_width + 2, hp_bar_height + 2),
                         border_radius=3)
        pygame.draw.rect(surface, (50, 30, 30), (hp_x, hp_y, hp_bar_width, hp_bar_height), border_radius=3)
        # Fill — gradient from base to highlight
        hp_pct = player.hp / max(player.max_hp, 1)
        fill_width = int(hp_bar_width * hp_pct)
        if fill_width > 0:
            base = (180, 40, 40) if hp_pct < 0.3 else (60, 160, 70)
            hi = (240, 90, 90) if hp_pct < 0.3 else (130, 220, 130)
            pygame.draw.rect(surface, base, (hp_x, hp_y, fill_width, hp_bar_height), border_radius=3)
            pygame.draw.rect(surface, hi, (hp_x, hp_y, fill_width, hp_bar_height // 2), border_radius=3)
        # Border
        pygame.draw.rect(surface, (140, 110, 60), (hp_x, hp_y, hp_bar_width, hp_bar_height), 1, border_radius=3)
        # HP text
        hp_text = f"{int(player.hp)} / {player.max_hp}"
        draw_text(surface, hp_text, (hp_x + hp_bar_width // 2, hp_y + 2),
                  22, COLOR_WHITE, center=True, shadow=True)

        # Stamina bar
        stam_h = 10
        stam_y = hp_y + hp_bar_height + 6
        pygame.draw.rect(surface, (18, 18, 14), (hp_x - 1, stam_y - 1, hp_bar_width + 2, stam_h + 2),
                         border_radius=2)
        pygame.draw.rect(surface, (40, 36, 20), (hp_x, stam_y, hp_bar_width, stam_h), border_radius=2)
        stam_pct = player.stamina / player.max_stamina
        sw = int(hp_bar_width * stam_pct)
        if sw > 0:
            pygame.draw.rect(surface, (210, 180, 50), (hp_x, stam_y, sw, stam_h), border_radius=2)
            pygame.draw.rect(surface, (250, 220, 110), (hp_x, stam_y, sw, stam_h // 2), border_radius=2)
        
        # ---- Top-right panel (Souls + Level + XP) ----
        right_panel_w, right_panel_h = 230, 78
        right_panel_x = self.screen_width - right_panel_w - 16
        right_panel_y = 16
        rp = pygame.Surface((right_panel_w, right_panel_h), pygame.SRCALPHA)
        rp.fill((10, 10, 15, 180))
        pygame.draw.rect(rp, (60, 50, 35, 220), rp.get_rect(), 2, border_radius=4)
        surface.blit(rp, (right_panel_x, right_panel_y))

        # Souls (large, glowing)
        souls_text = f"☠ {int(player.souls)}"
        souls_surf = self.souls_font.render(souls_text, True, COLOR_GOLD)
        sx = right_panel_x + right_panel_w - souls_surf.get_width() - 14
        sy = right_panel_y + 8
        glow = self.souls_font.render(souls_text, True, (90, 60, 0))
        surface.blit(glow, (sx + 2, sy + 2))
        surface.blit(souls_surf, (sx, sy))

        # Level + XP bar
        level_text = f"LV {player.level}"
        lv_surf = self.level_font.render(level_text, True, COLOR_WHITE)
        lv_x = right_panel_x + 14
        lv_y = right_panel_y + right_panel_h - 28
        surface.blit(lv_surf, (lv_x, lv_y))
        xp_bar_x = lv_x + lv_surf.get_width() + 8
        xp_bar_y = lv_y + 6
        xp_bar_w = right_panel_x + right_panel_w - 14 - xp_bar_x
        xp_bar_h = 10
        xp_pct = player.xp / max(player.xp_to_next, 1)
        pygame.draw.rect(surface, (20, 14, 28), (xp_bar_x - 1, xp_bar_y - 1, xp_bar_w + 2, xp_bar_h + 2),
                         border_radius=2)
        pygame.draw.rect(surface, (35, 24, 50), (xp_bar_x, xp_bar_y, xp_bar_w, xp_bar_h), border_radius=2)
        xw = int(xp_bar_w * xp_pct)
        if xw > 0:
            pygame.draw.rect(surface, (140, 70, 200), (xp_bar_x, xp_bar_y, xw, xp_bar_h), border_radius=2)
            pygame.draw.rect(surface, (200, 130, 240), (xp_bar_x, xp_bar_y, xw, xp_bar_h // 2),
                             border_radius=2)

        # ---- Top-center timer + difficulty ----
        minutes = int(run_time) // 60
        seconds = int(run_time) % 60
        timer_text = f"{minutes:02d}:{seconds:02d}"
        timer_surf = self.timer_font.render(timer_text, True, COLOR_WHITE)
        tw, th = timer_surf.get_width(), timer_surf.get_height()
        tc_x = self.screen_width // 2 - tw // 2 - 16
        tc_y = 12
        tc_panel = pygame.Surface((tw + 32, 60), pygame.SRCALPHA)
        tc_panel.fill((10, 10, 15, 180))
        pygame.draw.rect(tc_panel, (60, 50, 35, 220), tc_panel.get_rect(), 2, border_radius=4)
        surface.blit(tc_panel, (tc_x, tc_y))
        # Shadow + main text
        shadow = self.timer_font.render(timer_text, True, (0, 0, 0))
        surface.blit(shadow, (self.screen_width // 2 - tw // 2 + 2, tc_y + 8 + 2))
        surface.blit(timer_surf, (self.screen_width // 2 - tw // 2, tc_y + 8))

        # Difficulty
        diff_text = f"DIFFICULTY {difficulty_level}"
        diff_color = COLOR_GREEN if difficulty_level <= 3 else COLOR_YELLOW if difficulty_level <= 6 else COLOR_RED
        draw_text(surface, diff_text, (self.screen_width // 2, tc_y + 42), 18, diff_color, center=True)
        
        # Dodge cooldown indicator
        if not player.dodge_timer <= 0:
            dodge_cd = player.dodge_timer / player.dodge_cooldown
            cd_size = 40
            cd_x = 20
            cd_y = self.screen_height - 60
            
            # Background circle
            pygame.draw.circle(surface, COLOR_DARK_GRAY, (cd_x + cd_size//2, cd_y + cd_size//2), cd_size//2)
            
            # Cooldown arc
            points = self.get_arc_points(cd_x + cd_size//2, cd_y + cd_size//2, cd_size//2 - 2, 0, 360 * (1-dodge_cd))
            if len(points) > 2:
                pygame.draw.polygon(surface, COLOR_CYAN, points)
            
            draw_text(surface, "DODGE", (cd_x + cd_size//2, cd_y + cd_size//2), 16, COLOR_WHITE, center=True)
        
        # Attack cooldown indicator
        if not player.attack_cooldown.ready():
            attack_cd = player.attack_cooldown.get_ratio()
            cd_x = 70
            cd_y = self.screen_height - 60
            pygame.draw.rect(surface, COLOR_DARK_GRAY, (cd_x, cd_y, 6, 40))
            fill = int(40 * attack_cd)
            pygame.draw.rect(surface, COLOR_ORANGE, (cd_x, cd_y + (40 - fill), 6, fill))
        
        # Active upgrades icons (right side)
        self.draw_upgrade_icons(surface, player, self.screen_width - 50, 120)
        
        # Notifications
        self.draw_notifications(surface)
    
    def draw_upgrade_icons(self, surface, player, x, start_y):
        """Draw icons for active upgrades"""
        y = start_y
        icon_size = 30
        spacing = 5
        
        upgrades_to_show = [
            ("AS", player.upgrades["attack_speed"], COLOR_ORANGE),
            ("DM", player.upgrades["damage_mult"] - 1, COLOR_RED),
            ("SP", player.upgrades["speed_mult"] - 1, COLOR_CYAN),
            ("RG", player.upgrades["regen"], COLOR_GREEN),
            ("LS", player.upgrades["lifesteal"], COLOR_PURPLE),
        ]
        
        for label, value, color in upgrades_to_show:
            if value > 0:
                pygame.draw.rect(surface, color, (x - icon_size, y, icon_size, icon_size))
                draw_text(surface, label, (x - icon_size//2, y + icon_size//2 - 8), 16, COLOR_WHITE, center=True)
                if value >= 1:
                    draw_text(surface, str(int(value * 100) if label != "DM" and label != "SP" and label != "LS" else int(value * 100)),
                             (x - icon_size//2, y + icon_size//2 + 5), 12, COLOR_WHITE, center=True)
                y += icon_size + spacing
    
    def draw_notifications(self, surface):
        """Draw notification messages"""
        y = 100
        for notif in self.notifications:
            text_surface = self.normal_font.render(notif["text"], True, notif["color"])
            text_surface.set_alpha(notif["alpha"])
            
            # Center the notification
            x = (self.screen_width - text_surface.get_width()) // 2
            surface.blit(text_surface, (x, y))
            y += 35
    
    def draw_upgrade_screen(self, surface, choices):
        """Draw level up upgrade selection screen"""
        # Dark overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, 0))
        
        # Title
        draw_text(surface, "LEVEL UP!",
                 (self.screen_width // 2, 80), 56, COLOR_GOLD, center=True, shadow=True)
        
        draw_text(surface, "Choose an upgrade:",
                 (self.screen_width // 2, 140), 28, COLOR_GRAY, center=True)
        
        # Draw cards
        total_width = len(choices) * self.upgrade_card_width + (len(choices) - 1) * self.upgrade_card_spacing
        start_x = (self.screen_width - total_width) // 2
        
        mouse_pos = pygame.mouse.get_pos()
        
        for i, upgrade in enumerate(choices):
            x = start_x + i * (self.upgrade_card_width + self.upgrade_card_spacing)
            y = 200
            
            # Card rect
            card_rect = pygame.Rect(x, y, self.upgrade_card_width, self.upgrade_card_height)
            
            # Check hover
            is_hovered = card_rect.collidepoint(mouse_pos)
            
            # Rarity color
            rarity_color = RARITY_COLORS.get(upgrade["rarity"], COLOR_WHITE)
            
            # Card background
            bg_color = tuple(min(255, c + 20) for c in COLOR_DARK_GRAY) if is_hovered else COLOR_DARK_GRAY
            pygame.draw.rect(surface, bg_color, card_rect)
            pygame.draw.rect(surface, rarity_color, card_rect, 3 if is_hovered else 2)
            
            # Icon
            icon_text = upgrade.get("icon", "?")
            self.draw_glow_text(surface, icon_text,
                              (x + self.upgrade_card_width // 2, y + 80),
                              self.title_font, rarity_color)
            
            # Name
            draw_text(surface, upgrade["name"],
                     (x + self.upgrade_card_width // 2, y + 150),
                     28, COLOR_WHITE, center=True, shadow=True)
            
            # Description
            desc_words = upgrade["description"].split()
            lines = []
            current_line = []
            for word in desc_words:
                current_line.append(word)
                if len(current_line) >= 4:
                    lines.append(" ".join(current_line))
                    current_line = []
            if current_line:
                lines.append(" ".join(current_line))
            
            desc_y = y + 200
            for line in lines:
                draw_text(surface, line,
                         (x + self.upgrade_card_width // 2, desc_y),
                         22, COLOR_GRAY, center=True)
                desc_y += 28
            
            # Rarity
            rarity_text = upgrade["rarity"].upper()
            draw_text(surface, rarity_text,
                     (x + self.upgrade_card_width // 2, y + self.upgrade_card_height - 40),
                     18, rarity_color, center=True)
            
            # Selection number
            draw_text(surface, f"[{i + 1}]",
                     (x + self.upgrade_card_width // 2, y + self.upgrade_card_height - 20),
                     20, COLOR_WHITE, center=True)
    
    def draw_pause(self, surface):
        """Draw pause screen"""
        # Dark overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # Title
        draw_text(surface, "PAUSED",
                 (self.screen_width // 2, self.screen_height // 2 - 50),
                 56, COLOR_WHITE, center=True, shadow=True)
        
        # Options
        options = [
            "Press ESC to Resume",
            "Press Q to Return to Hub"
        ]
        
        y = self.screen_height // 2
        for option in options:
            draw_text(surface, option, (self.screen_width // 2, y), 28, COLOR_GRAY, center=True)
            y += 40
    
    def draw_hub(self, surface, save_data, meta_upgrades):
        """Draw hub world UI"""
        surface.fill(COLOR_BLACK)
        
        # Hub title
        draw_text(surface, "SOULFORGE",
                 (self.screen_width // 2, 60), 56, COLOR_GOLD, center=True, shadow=True)
        
        # Banked souls
        souls_text = f"BANKED SOULS: {save_data['banked_souls']}"
        draw_text(surface, souls_text, (self.screen_width // 2, 120), 32, COLOR_PURPLE, center=True)
        
        # Stats
        stats_y = 160
        stats = [
            f"Total Deaths: {save_data.get('total_deaths', 0)}",
            f"Total Kills: {save_data.get('total_kills', 0)}",
            f"Best Time: {int(save_data.get('best_time', 0)//60):02d}:{int(save_data.get('best_time', 0)%60):02d}"
        ]
        
        for stat in stats:
            draw_text(surface, stat, (self.screen_width // 2, stats_y), 22, COLOR_GRAY, center=True)
            stats_y += 30
        
        # Upgrade section title
        draw_text(surface, "PERMANENT UPGRADES",
                 (self.screen_width // 2, 260), 32, COLOR_WHITE, center=True)
        
        # Draw upgrade buttons
        upgrades = meta_upgrades.get_all_upgrades_with_status(save_data)
        
        start_y = 300
        button_height = 50
        button_spacing = 10
        
        mouse_pos = pygame.mouse.get_pos()
        
        for i, upgrade_info in enumerate(upgrades):
            y = start_y + i * (button_height + button_spacing)
            
            # Button rect
            button_rect = pygame.Rect(self.screen_width // 2 - 250, y, 500, button_height)
            
            # Status colors
            if upgrade_info["status"] == "purchased":
                bg_color = (60, 100, 60)
                text_color = COLOR_GREEN
            elif upgrade_info["status"] == "available":
                bg_color = (60, 60, 100)
                text_color = COLOR_GOLD
            else:
                bg_color = COLOR_DARK_GRAY
                text_color = COLOR_GRAY
            
            # Hover effect
            if button_rect.collidepoint(mouse_pos) and upgrade_info["status"] in ["available", "purchased"]:
                bg_color = tuple(min(255, c + 20) for c in bg_color)
            
            pygame.draw.rect(surface, bg_color, button_rect)
            pygame.draw.rect(surface, text_color, button_rect, 2)
            
            # Name and level
            name_text = upgrade_info["data"]["name"]
            if upgrade_info["current_level"] > 0 and upgrade_info["data"]["max_level"] > 1:
                name_text += f" ({upgrade_info['current_level']}/{upgrade_info['data']['max_level']})"
            
            draw_text(surface, name_text,
                     (button_rect.x + 10, button_rect.centery - 5),
                     24, text_color)
            
            # Description
            draw_text(surface, upgrade_info["data"]["description"],
                     (button_rect.x + 10, button_rect.centery + 15),
                     16, COLOR_GRAY)
            
            # Cost or status
            if upgrade_info["status"] == "purchased" and upgrade_info["current_level"] >= upgrade_info["data"]["max_level"]:
                cost_text = "MAXED"
            elif upgrade_info["cost"] > 0:
                cost_text = f"☠ {upgrade_info['cost']}"
            else:
                cost_text = "LOCKED"
            
            draw_text(surface, cost_text,
                     (button_rect.right - 10, button_rect.centery),
                     22, COLOR_GOLD if upgrade_info["status"] == "available" else COLOR_GRAY, center=False)
        
        # Start run button
        start_btn = pygame.Rect(self.screen_width // 2 - 100, self.screen_height - 80, 200, 50)
        
        btn_color = (80, 60, 40) if not start_btn.collidepoint(mouse_pos) else (100, 80, 50)
        pygame.draw.rect(surface, btn_color, start_btn)
        pygame.draw.rect(surface, COLOR_GOLD, start_btn, 3)
        
        draw_text(surface, "START RUN",
                 (start_btn.centerx, start_btn.centery - 8),
                 28, COLOR_GOLD, center=True)
        draw_text(surface, "Press SPACE",
                 (start_btn.centerx, start_btn.centery + 15),
                 16, COLOR_GRAY, center=True)
        
        # Back button
        back_btn = pygame.Rect(20, self.screen_height - 70, 100, 40)
        back_color = (80, 40, 40) if not back_btn.collidepoint(mouse_pos) else (100, 50, 50)
        pygame.draw.rect(surface, back_color, back_btn)
        pygame.draw.rect(surface, COLOR_RED, back_btn, 2)
        draw_text(surface, "BACK", (back_btn.centerx, back_btn.centery - 5), 24, COLOR_WHITE, center=True)
    
    def draw_game_over(self, surface):
        """Draw game over screen"""
        # Dark overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((30, 10, 10, 220))
        surface.blit(overlay, (0, 0))
        
        if not self.end_screen_data:
            return
        
        data = self.end_screen_data
        
        # Title
        draw_text(surface, "YOU DIED",
                 (self.screen_width // 2, 150), 72, COLOR_RED, center=True, shadow=True)
        
        # Stats
        stats_y = 260
        draw_text(surface, f"Enemies Killed: {data.get('kills', 0)}",
                 (self.screen_width // 2, stats_y), 28, COLOR_WHITE, center=True)
        draw_text(surface, f"Run Time: {data.get('time', '00:00')}",
                 (self.screen_width // 2, stats_y + 40), 28, COLOR_WHITE, center=True)
        
        # Souls banked
        draw_text(surface, f"☠ {data.get('souls_banked', 0)} SOULS BANKED",
                 (self.screen_width // 2, stats_y + 100), 36, COLOR_PURPLE, center=True, shadow=True)
        
        # Buttons
        self.draw_end_buttons(surface)
    
    def draw_victory(self, surface):
        """Draw victory screen"""
        # Golden overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((20, 15, 5, 200))
        surface.blit(overlay, (0, 0))
        
        if not self.end_screen_data:
            return
        
        data = self.end_screen_data
        
        # Title
        draw_text(surface, "VICTORY!",
                 (self.screen_width // 2, 150), 72, COLOR_GOLD, center=True, shadow=True)
        
        draw_text(surface, "The Abyss has been conquered!",
                 (self.screen_width // 2, 210), 24, COLOR_WHITE, center=True)
        
        # Stats
        stats_y = 280
        draw_text(surface, f"Enemies Killed: {data.get('kills', 0)}",
                 (self.screen_width // 2, stats_y), 28, COLOR_WHITE, center=True)
        draw_text(surface, f"Run Time: {data.get('time', '00:00')}",
                 (self.screen_width // 2, stats_y + 40), 28, COLOR_WHITE, center=True)
        
        # Souls with bonus
        draw_text(surface, f"☠ {data.get('souls_banked', 0)} SOULS BANKED (+500 VICTORY BONUS)",
                 (self.screen_width // 2, stats_y + 100), 36, COLOR_GOLD, center=True, shadow=True)
        
        # Buttons
        self.draw_end_buttons(surface)
    
    def draw_end_buttons(self, surface):
        """Draw buttons for end screens"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Return to Hub button
        hub_btn = pygame.Rect(self.screen_width // 2 - 120, 450, 240, 50)
        hub_color = (60, 60, 80) if not hub_btn.collidepoint(mouse_pos) else (80, 80, 100)
        pygame.draw.rect(surface, hub_color, hub_btn)
        pygame.draw.rect(surface, COLOR_WHITE, hub_btn, 2)
        draw_text(surface, "Return to Hub",
                 (hub_btn.centerx, hub_btn.centery - 5), 28, COLOR_WHITE, center=True)
        draw_text(surface, "[ENTER]", (hub_btn.centerx, hub_btn.centery + 18), 18, COLOR_GRAY, center=True)
        
        # Quick Restart button
        restart_btn = pygame.Rect(self.screen_width // 2 - 120, 520, 240, 50)
        restart_color = (60, 80, 60) if not restart_btn.collidepoint(mouse_pos) else (80, 100, 80)
        pygame.draw.rect(surface, restart_color, restart_btn)
        pygame.draw.rect(surface, COLOR_GREEN, restart_btn, 2)
        draw_text(surface, "Quick Restart",
                 (restart_btn.centerx, restart_btn.centery - 5), 28, COLOR_GREEN, center=True)
        draw_text(surface, "[SPACE]", (restart_btn.centerx, restart_btn.centery + 18), 18, COLOR_GRAY, center=True)
    
    def setup_game_over(self, player, run_time, souls_banked):
        """Setup game over data"""
        minutes = int(run_time) // 60
        seconds = int(run_time) % 60
        
        self.end_screen_data = {
            "kills": player.kills,
            "time": f"{minutes:02d}:{seconds:02d}",
            "souls_banked": souls_banked,
            "souls_earned": player.run_souls
        }
    
    def setup_victory(self, player, run_time, souls_banked):
        """Setup victory data"""
        minutes = int(run_time) // 60
        seconds = int(run_time) % 60
        
        self.end_screen_data = {
            "kills": player.kills,
            "time": f"{minutes:02d}:{seconds:02d}",
            "souls_banked": souls_banked,
            "souls_earned": player.run_souls
        }
    
    def handle_upgrade_click(self, mouse_pos):
        """Handle upgrade screen clicks"""
        # Calculate card positions
        choices = 3
        total_width = choices * self.upgrade_card_width + (choices - 1) * self.upgrade_card_spacing
        start_x = (self.screen_width - total_width) // 2
        
        for i in range(choices):
            x = start_x + i * (self.upgrade_card_width + self.upgrade_card_spacing)
            y = 200
            card_rect = pygame.Rect(x, y, self.upgrade_card_width, self.upgrade_card_height)
            
            if card_rect.collidepoint(mouse_pos):
                return i
        return None
    
    def handle_menu_click(self, mouse_pos):
        """Handle main menu clicks"""
        options = [
            (("START RUN"), pygame.Rect(self.screen_width // 2 - 100, self.screen_height // 2 - 20, 200, 40)),
            (("CONTROLS"), pygame.Rect(self.screen_width // 2 - 100, self.screen_height // 2 + 40, 200, 40)),
            (("QUIT"), pygame.Rect(self.screen_width // 2 - 100, self.screen_height // 2 + 100, 200, 40))
        ]
        
        for text, rect in options:
            if rect.collidepoint(mouse_pos):
                if "START" in text:
                    return "start"
                elif "QUIT" in text:
                    return "quit"
        return None
    
    def handle_hub_click(self, mouse_pos, save_data, meta_upgrades):
        """Handle hub world clicks"""
        # Start run button
        start_btn = pygame.Rect(self.screen_width // 2 - 100, self.screen_height - 80, 200, 50)
        if start_btn.collidepoint(mouse_pos):
            return "start_run"
        
        # Back button
        back_btn = pygame.Rect(20, self.screen_height - 70, 100, 40)
        if back_btn.collidepoint(mouse_pos):
            return "back"
        
        # Upgrade buttons
        upgrades = meta_upgrades.get_all_upgrades_with_status(save_data)
        
        start_y = 300
        button_height = 50
        button_spacing = 10
        
        for i, upgrade_info in enumerate(upgrades):
            y = start_y + i * (button_height + button_spacing)
            button_rect = pygame.Rect(self.screen_width // 2 - 250, y, 500, button_height)
            
            if button_rect.collidepoint(mouse_pos):
                if upgrade_info["status"] == "available":
                    return f"buy_{upgrade_info['id']}"
        
        return None
    
    def handle_endscreen_click(self, mouse_pos):
        """Handle end screen button clicks"""
        # Hub button
        hub_btn = pygame.Rect(self.screen_width // 2 - 120, 450, 240, 50)
        if hub_btn.collidepoint(mouse_pos):
            return "hub"
        
        # Restart button
        restart_btn = pygame.Rect(self.screen_width // 2 - 120, 520, 240, 50)
        if restart_btn.collidepoint(mouse_pos):
            return "retry"
        
        return None
    
    def draw_glow_text(self, surface, text, pos, font, color, glow_size=3):
        """Draw text with glow effect"""
        # Glow layers
        for i in range(glow_size, 0, -1):
            alpha = int(100 / i)
            glow_color = (*color[:3], alpha)
            glow_surface = font.render(text, True, color)
            
            for dx in [-i, 0, i]:
                for dy in [-i, 0, i]:
                    if dx != 0 or dy != 0:
                        surface.blit(glow_surface, (pos[0] - glow_surface.get_width()//2 + dx,
                                                   pos[1] - glow_surface.get_height()//2 + dy))
        
        # Main text
        text_surface = font.render(text, True, color)
        surface.blit(text_surface, (pos[0] - text_surface.get_width()//2,
                                    pos[1] - text_surface.get_height()//2))
    
    def get_arc_points(self, cx, cy, radius, start_angle, end_angle, segments=20):
        """Get points for drawing an arc/circle segment"""
        import math
        points = [(cx, cy)]
        
        for i in range(segments + 1):
            angle = math.radians(start_angle + (end_angle - start_angle) * i / segments)
            x = cx + math.cos(angle) * radius
            y = cy + math.sin(angle) * radius
            points.append((x, y))
        
        return points


RARITY_COLORS = {
    "common": (200, 200, 200),
    "rare": (100, 180, 255),
    "epic": (180, 100, 220),
    "legendary": (255, 215, 0)
}
