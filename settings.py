"""
Soulforge - Settings Manager
Handles game configuration, display modes, and user preferences
"""

import pygame
import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, Any

@dataclass
class GameSettings:
    """Game settings data class"""
    # Display
    fullscreen: bool = True
    window_width: int = 1280
    window_height: int = 720
    vsync: bool = True
    
    # Audio
    master_volume: float = 1.0
    music_volume: float = 0.8
    sfx_volume: float = 1.0
    
    # Gameplay
    screenshake_enabled: bool = True
    screenshake_intensity: float = 1.0
    damage_numbers_enabled: bool = True
    auto_aim_strength: float = 0.3
    
    # Controls
    key_bindings: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.key_bindings is None:
            self.key_bindings = {
                "up": pygame.K_w,
                "down": pygame.K_s,
                "left": pygame.K_a,
                "right": pygame.K_d,
                "dodge": pygame.K_SPACE,
                "attack": "mouse_left",
                "heavy_attack": "mouse_right",
                "interact": pygame.K_e,
                "pause": pygame.K_ESCAPE,
                "use_ability": pygame.K_q
            }


class SettingsManager:
    """Manages game settings with save/load functionality"""
    
    def __init__(self):
        self.settings_file = "settings.json"
        self.settings = GameSettings()
        self.load_settings()
    
    def load_settings(self):
        """Load settings from file or create defaults"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    data = json.load(f)
                    
                # Update settings with loaded data
                for key, value in data.items():
                    if hasattr(self.settings, key):
                        setattr(self.settings, key, value)
                        
            except Exception as e:
                print(f"Failed to load settings: {e}")
                self.save_settings()  # Create default file
        else:
            self.save_settings()
    
    def save_settings(self):
        """Save current settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(asdict(self.settings), f, indent=2)
        except Exception as e:
            print(f"Failed to save settings: {e}")
    
    def get_display_flags(self):
        """Get pygame display flags based on settings"""
        flags = pygame.DOUBLEBUF
        if self.settings.fullscreen:
            flags |= pygame.FULLSCREEN
        else:
            flags |= pygame.RESIZABLE
        return flags
    
    def get_display_size(self):
        """Get current display size"""
        if self.settings.fullscreen:
            # Get native desktop resolution for fullscreen
            info = pygame.display.Info()
            return (info.current_w, info.current_h)
        return (self.settings.window_width, self.settings.window_height)
    
    def toggle_fullscreen(self):
        """Toggle between fullscreen and windowed"""
        self.settings.fullscreen = not self.settings.fullscreen
        self.save_settings()
        return self.settings.fullscreen
    
    def get_setting(self, key: str, default=None):
        """Get a setting value"""
        return getattr(self.settings, key, default)
    
    def set_setting(self, key: str, value):
        """Set a setting value"""
        if hasattr(self.settings, key):
            setattr(self.settings, key, value)
            self.save_settings()
            return True
        return False


# Global settings instance
SETTINGS = SettingsManager()
