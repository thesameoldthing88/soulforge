"""
Soulforge - Resolution/Display Manager
Handles scaling for any screen resolution including ultrawide
"""

import pygame
from pygame.math import Vector2

# Virtual resolution - the game is designed for this size
VIRTUAL_WIDTH = 1920
VIRTUAL_HEIGHT = 1080

class DisplayManager:
    """Manages display scaling for any resolution"""
    
    def __init__(self, screen_width, screen_height):
        self.native_width = screen_width
        self.native_height = screen_height
        
        # Calculate scaling to fit virtual resolution into native
        # While maintaining aspect ratio
        self.scale_x = screen_width / VIRTUAL_WIDTH
        self.scale_y = screen_height / VIRTUAL_HEIGHT
        
        # Use the smaller scale to maintain aspect ratio (letterbox if needed)
        self.scale = min(self.scale_x, self.scale_y)
        
        # Calculate the scaled virtual size
        self.scaled_width = int(VIRTUAL_WIDTH * self.scale)
        self.scaled_height = int(VIRTUAL_HEIGHT * self.scale)
        
        # Calculate offsets to center the game
        self.offset_x = (screen_width - self.scaled_width) // 2
        self.offset_y = (screen_height - self.scaled_height) // 2
        
        # Create the virtual surface we render to
        self.virtual_screen = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
        
        print(f"Display: {screen_width}x{screen_height}")
        print(f"Virtual: {VIRTUAL_WIDTH}x{VIRTUAL_HEIGHT}")
        print(f"Scale: {self.scale:.3f}")
        print(f"Offset: ({self.offset_x}, {self.offset_y})")
    
    def begin_frame(self):
        """Start rendering to virtual screen"""
        return self.virtual_screen
    
    def end_frame(self, target_surface):
        """Scale virtual screen to native resolution and blit"""
        if self.scale != 1.0:
            # Scale the virtual screen to native size
            scaled = pygame.transform.scale(self.virtual_screen, 
                                          (self.scaled_width, self.scaled_height))
            target_surface.blit(scaled, (self.offset_x, self.offset_y))
        else:
            target_surface.blit(self.virtual_screen, (0, 0))
    
    def screen_to_virtual(self, screen_pos):
        """Convert screen coordinates to virtual coordinates"""
        x = (screen_pos[0] - self.offset_x) / self.scale
        y = (screen_pos[1] - self.offset_y) / self.scale
        return (int(x), int(y))
    
    def virtual_to_screen(self, virtual_pos):
        """Convert virtual coordinates to screen coordinates"""
        x = virtual_pos[0] * self.scale + self.offset_x
        y = virtual_pos[1] * self.scale + self.offset_y
        return (int(x), int(y))
    
    def get_virtual_mouse_pos(self):
        """Get mouse position in virtual coordinates"""
        mouse_x, mouse_y = pygame.mouse.get_pos()
        # Check if mouse is within game area
        if (self.offset_x <= mouse_x < self.offset_x + self.scaled_width and
            self.offset_y <= mouse_y < self.offset_y + self.scaled_height):
            return self.screen_to_virtual((mouse_x, mouse_y))
        return None


# Alternative approach: Native resolution with camera scaling
class NativeResolutionManager:
    """Uses native resolution but scales game elements"""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Reference resolution for scaling calculations
        self.ref_width = 1920
        self.ref_height = 1080
        
        # Calculate scale factor based on height (primary metric)
        self.ui_scale = screen_height / self.ref_height
        self.game_scale = self.ui_scale
        
        # For very wide screens, we might want to show more of the world
        # instead of stretching
        self.is_ultrawide = screen_width / screen_height > 2.0
        
        if self.is_ultrawide:
            print(f"Ultrawide detected: {screen_width}x{screen_height}")
            # Show more world horizontally instead of stretching
            self.game_scale = screen_height / self.ref_height
            # Don't stretch UI, keep it at reference proportions
            self.ui_scale = min(self.game_scale, 1.5)  # Cap UI scale
        
        print(f"UI Scale: {self.ui_scale:.3f}, Game Scale: {self.game_scale:.3f}")
    
    def scale_ui_value(self, value):
        """Scale a UI element size/position"""
        return int(value * self.ui_scale)
    
    def scale_game_value(self, value):
        """Scale a game element (optional)"""
        return int(value * self.game_scale)
    
    def get_screen_center(self):
        """Get center of screen in pixels"""
        return (self.screen_width // 2, self.screen_height // 2)
    
    def scale_rect(self, rect):
        """Scale a rectangle for UI placement"""
        return pygame.Rect(
            int(rect.x * self.ui_scale),
            int(rect.y * self.ui_scale),
            int(rect.width * self.ui_scale),
            int(rect.height * self.ui_scale)
        )
