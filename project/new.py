import pygame
import sys
import time
import subprocess
import os
import math
import random

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Music variables
current_music = None
music_loaded = False

# Screen dimensions
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Red Light Green Light")

# Game mode variable
current_game_mode = "day"  # Default to day mode

# Moonlight Blue Floral Color Palette
MOONLIGHT_BLUE = (200, 220, 255)
DEEP_MOONLIGHT = (140, 170, 230)
MOONLIGHT_WHITE = (240, 245, 255)
CRYSTAL_WHITE = (255, 255, 255)
SOFT_BLUE = (200, 220, 240)
FLORAL_WHITE = (248, 248, 255)
TWINKLE_BLUE = (170, 190, 255)

# Original colors for second page
BACKGROUND_COLOR = (41, 128, 185)
ACCENT_COLOR = (231, 76, 60)
BUTTON_COLOR = (46, 204, 113)
HOVER_COLOR = (241, 196, 15)
TEXT_COLOR = (255, 255, 255)
CITY_COLOR = (52, 73, 94)
ROAD_COLOR = (44, 62, 80)

# New colors for second page styling
PASTEL_BLUE = (200, 220, 240)

# Load fonts
try:
    title_font = pygame.font.Font(None, 96)
    button_font = pygame.font.Font(None, 42)
    info_font = pygame.font.Font(None, 28)
except:
    title_font = pygame.font.SysFont("arial", 96, bold=True)
    button_font = pygame.font.SysFont("arial", 42, bold=True)
    info_font = pygame.font.SysFont("arial", 28)

# Elegant Floral Petal
class MoonlightFloral:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-100, -20)
        self.size = random.uniform(6, 12)
        self.speed = random.uniform(0.3, 1.2)
        self.color = random.choice([MOONLIGHT_WHITE, CRYSTAL_WHITE, TWINKLE_BLUE])
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-0.5, 0.5)
        self.swing = random.uniform(0, 2 * math.pi)
        self.swing_speed = random.uniform(0.01, 0.02)
        self.swing_range = random.uniform(1, 3)
        self.alpha = random.randint(180, 230)
        self.petal_type = random.choice(["simple", "elegant"])
        
    def update(self):
        self.y += self.speed
        self.rotation += self.rotation_speed
        self.swing += self.swing_speed
        self.x += math.sin(self.swing) * self.swing_range
        
        # Gentle fade effect
        self.alpha = max(120, self.alpha - 0.1)
        
        # Reset if floral falls off screen
        if self.y > HEIGHT + 30 or self.alpha <= 120:
            self.y = random.randint(-100, -20)
            self.x = random.randint(0, WIDTH)
            self.alpha = random.randint(180, 230)
            self.color = random.choice([MOONLIGHT_WHITE, CRYSTAL_WHITE, TWINKLE_BLUE])
            
    def draw(self, surface):
        # Create a floral surface with alpha
        floral_surface = pygame.Surface((int(self.size * 3), int(self.size * 3)), pygame.SRCALPHA)
        
        if self.petal_type == "simple":
            # Simple elegant floral - like a snowflake or star
            points = []
            for i in range(6):
                angle = i * (math.pi / 3)
                # Outer points
                x1 = self.size * 1.5 + math.cos(angle) * self.size
                y1 = self.size * 1.5 + math.sin(angle) * self.size
                points.append((x1, y1))
                
                # Inner points
                x2 = self.size * 1.5 + math.cos(angle + math.pi/6) * (self.size * 0.5)
                y2 = self.size * 1.5 + math.sin(angle + math.pi/6) * (self.size * 0.5)
                points.append((x2, y2))
            
            # Create color with alpha
            color_with_alpha = (*self.color, self.alpha)
            pygame.draw.polygon(floral_surface, color_with_alpha, points)
        else:
            # Elegant floral - like a delicate flower
            center_x, center_y = self.size * 1.5, self.size * 1.5
            
            # Draw petals in a circular pattern
            for i in range(5):
                angle = i * (2 * math.pi / 5)
                petal_x = center_x + math.cos(angle) * self.size
                petal_y = center_y + math.sin(angle) * self.size
                
                # Draw petal as a teardrop shape
                petal_points = [
                    (center_x, center_y),
                    (petal_x, petal_y),
                    (center_x + math.cos(angle + 0.3) * (self.size * 0.7), 
                     center_y + math.sin(angle + 0.3) * (self.size * 0.7)),
                    (center_x + math.cos(angle - 0.3) * (self.size * 0.7), 
                     center_y + math.sin(angle - 0.3) * (self.size * 0.7))
                ]
                # Create color with alpha
                color_with_alpha = (*self.color, self.alpha)
                pygame.draw.polygon(floral_surface, color_with_alpha, petal_points)
            
            # Center of the flower
            center_color = (*MOONLIGHT_WHITE, self.alpha)
            pygame.draw.circle(floral_surface, center_color, 
                            (int(center_x), int(center_y)), int(self.size * 0.3))
        
        # Rotate the floral
        rotated_floral = pygame.transform.rotate(floral_surface, self.rotation)
        floral_rect = rotated_floral.get_rect(center=(int(self.x), int(self.y)))
        
        surface.blit(rotated_floral, floral_rect)

# Sparkling Star Effect
class MoonlightSparkle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.uniform(1, 3)
        self.base_size = self.size
        self.pulse_speed = random.uniform(0.05, 0.1)
        self.pulse_phase = random.uniform(0, 2 * math.pi)
        self.color = random.choice([MOONLIGHT_WHITE, TWINKLE_BLUE, CRYSTAL_WHITE])
        self.alpha = random.randint(100, 200)
        
    def update(self):
        self.pulse_phase += self.pulse_speed
        self.size = self.base_size * (1 + 0.3 * math.sin(self.pulse_phase))
        
    def draw(self, surface):
        sparkle_surface = pygame.Surface((int(self.size * 4), int(self.size * 4)), pygame.SRCALPHA)
        
        # Draw a simple cross shape for sparkle
        line_color = (*self.color, self.alpha)
        pygame.draw.line(sparkle_surface, line_color, 
                       (self.size * 2 - self.size, self.size * 2),
                       (self.size * 2 + self.size, self.size * 2), 2)
        pygame.draw.line(sparkle_surface, line_color, 
                       (self.size * 2, self.size * 2 - self.size),
                       (self.size * 2, self.size * 2 + self.size), 2)
        
        surface.blit(sparkle_surface, (int(self.x - self.size * 2), int(self.y - self.size * 2)))

# Running Rabbit (Updated for Moonlight Theme)
class MoonlightRabbit:
    def __init__(self):
        self.x = WIDTH * 0.1
        self.y = HEIGHT * 0.85
        self.width = 55
        self.height = 75
        self.speed = 3.5
        self.frame = 0
        self.running = True
        self.resting = False
        
    def update(self, progress):
        if self.running:
            # Move rabbit along with loading progress
            target_x = WIDTH * 0.1 + (WIDTH * 0.7) * progress
            self.x = min(target_x, self.x + self.speed)
            
            # Animation frame for running
            self.frame = (self.frame + 0.12) % 4
            
            # When loading is complete, start resting animation
            if progress >= 1.0 and not self.resting:
                self.running = False
                self.resting = True
                self.frame = 0
                
        elif self.resting:
            # Resting animation (sitting)
            self.frame = min(self.frame + 0.015, 2)
            
    def draw(self, surface):
        # Body (moonlight white with soft glow)
        pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                          (self.x, self.y, self.width, self.height))
        
        # Head
        head_radius = self.width // 2.8
        pygame.draw.circle(surface, MOONLIGHT_WHITE, 
                         (int(self.x + self.width * 0.7), int(self.y + head_radius)), 
                         head_radius)
        
        # Ears
        ear_height = head_radius * 1.7
        inner_ear_color = TWINKLE_BLUE
        
        if self.running:
            # Ears bounce while running
            ear_bounce = math.sin(self.frame * 2) * 2.5
            # Left ear
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.5, self.y - ear_height + ear_bounce, 
                               head_radius // 2, ear_height))
            pygame.draw.ellipse(surface, inner_ear_color, 
                              (self.x + self.width * 0.5 + 2, self.y - ear_height + ear_bounce + 2, 
                               head_radius // 2 - 4, ear_height - 4))
            # Right ear
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.7, self.y - ear_height - ear_bounce, 
                               head_radius // 2, ear_height))
            pygame.draw.ellipse(surface, inner_ear_color, 
                              (self.x + self.width * 0.7 + 2, self.y - ear_height - ear_bounce + 2, 
                               head_radius // 2 - 4, ear_height - 4))
        else:
            # Ears relax when resting
            ear_droop = self.frame * 1.2
            # Left ear
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.5, self.y - ear_height + ear_droop, 
                               head_radius // 2, ear_height))
            pygame.draw.ellipse(surface, inner_ear_color, 
                              (self.x + self.width * 0.5 + 2, self.y - ear_height + ear_droop + 2, 
                               head_radius // 2 - 4, ear_height - 4))
            # Right ear
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.7, self.y - ear_height + ear_droop, 
                               head_radius // 2, ear_height))
            pygame.draw.ellipse(surface, inner_ear_color, 
                              (self.x + self.width * 0.7 + 2, self.y - ear_height + ear_droop + 2, 
                               head_radius // 2 - 4, ear_height - 4))
        
        # Eyes - gentle blue tones
        eye_size = head_radius // 3.5
        pygame.draw.circle(surface, DEEP_MOONLIGHT, 
                         (int(self.x + self.width * 0.65), int(self.y + head_radius // 1.6)), 
                         eye_size)
        pygame.draw.circle(surface, DEEP_MOONLIGHT, 
                         (int(self.x + self.width * 0.85), int(self.y + head_radius // 1.6)), 
                         eye_size)
        
        # Eye highlights
        pygame.draw.circle(surface, MOONLIGHT_WHITE, 
                         (int(self.x + self.width * 0.67), int(self.y + head_radius // 1.6 - 1)), 
                         eye_size // 3)
        pygame.draw.circle(surface, MOONLIGHT_WHITE, 
                         (int(self.x + self.width * 0.87), int(self.y + head_radius // 1.6 - 1)), 
                         eye_size // 3)
        
        # Nose
        nose_size = eye_size // 2
        pygame.draw.circle(surface, SOFT_BLUE, 
                         (int(self.x + self.width * 0.75), int(self.y + head_radius // 1.3)), 
                         nose_size)
        
        # Legs - different positions based on running animation
        if self.running:
            leg_offset = math.sin(self.frame * 2) * 4
            # Front legs
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.2, self.y + self.height - 8, 
                               self.width // 4, 12 + leg_offset))
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.6, self.y + self.height - 8, 
                               self.width // 4, 12 - leg_offset))
        else:
            # Sitting position - folded legs
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x, self.y + self.height - 6, 
                               self.width // 3, 8))
            pygame.draw.ellipse(surface, MOONLIGHT_WHITE, 
                              (self.x + self.width * 0.7, self.y + self.height - 6, 
                               self.width // 3, 8))

# Moonlight Loading Bar
class MoonlightLoadingBar:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.progress = 0
        self.glow_alpha = 0
        self.glow_direction = 1
        
    def update(self, progress):
        self.progress = progress
        
        # Pulsing glow effect
        self.glow_alpha += 0.02 * self.glow_direction
        if self.glow_alpha >= 1.0:
            self.glow_direction = -1
        elif self.glow_alpha <= 0.4:
            self.glow_direction = 1
            
    def draw(self, surface):
        # Background with rounded corners
        bg_color = (*MOONLIGHT_WHITE, 80)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, MOONLIGHT_WHITE, self.rect, 2, border_radius=8)
        
        # Progress fill with moonlight gradient
        if self.progress > 0:
            progress_rect = pygame.Rect(
                self.rect.x, self.rect.y,
                int(self.rect.width * self.progress), self.rect.height
            )
            
            # Create progress surface for alpha effects
            progress_surface = pygame.Surface((progress_rect.width, progress_rect.height), pygame.SRCALPHA)
            
            # Gradient fill from soft blue to moonlight blue
            for i in range(progress_rect.height):
                ratio = i / progress_rect.height
                r = int(SOFT_BLUE[0] * (1 - ratio) + MOONLIGHT_BLUE[0] * ratio)
                g = int(SOFT_BLUE[1] * (1 - ratio) + MOONLIGHT_BLUE[1] * ratio)
                b = int(SOFT_BLUE[2] * (1 - ratio) + MOONLIGHT_BLUE[2] * ratio)
                alpha = int(160 + 95 * math.sin(i * 0.15 + self.glow_alpha * math.pi))
                line_color = (r, g, b, alpha)
                pygame.draw.line(progress_surface, line_color, 
                               (0, i), (progress_rect.width, i))
            
            # Apply rounded corners mask
            mask = pygame.Surface((progress_rect.width, progress_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, progress_rect.width, progress_rect.height), 
                           border_radius=8)
            progress_surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            
            surface.blit(progress_surface, progress_rect)
            
            # Border for progress
            pygame.draw.rect(surface, DEEP_MOONLIGHT, progress_rect, 1, border_radius=8)

# Moonlight Floral Loading Screen
def show_moonlight_floral_loading():
    loading_time = 3.5
    start_time = time.time()
    
    # Create loading elements
    loading_bar = MoonlightLoadingBar(WIDTH//2 - 200, HEIGHT//2 + 50, 400, 20)
    rabbit = MoonlightRabbit()
    florals = [MoonlightFloral() for _ in range(20)]
    sparkles = [MoonlightSparkle() for _ in range(15)]
    
    # Background floral elements
    background_florals = []
    for _ in range(8):
        background_florals.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(0, HEIGHT),
            'size': random.uniform(15, 25),
            'pulse': random.uniform(0, 2 * math.pi),
            'pulse_speed': random.uniform(0.01, 0.03)
        })
    
       # Load and play song1 for loading screen
    song1_path = r"C:\4th Year project\project\music\song1.mp3"
    if load_music(song1_path):
        play_music(loop=True)
    else:
        print("Loading screen music not found, continuing without audio")   

    while True:
        current_time = time.time() - start_time
        progress = min(current_time / loading_time, 1.0)
        
        # Check if loading is complete
        if progress >= 1.0:
            # Wait a moment to show the resting rabbit
            if current_time > loading_time + 1.2:
                break
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                progress = 1.0
        
        # Update elements
        loading_bar.update(progress)
        rabbit.update(progress)
        
        for floral in florals:
            floral.update()
            
        for sparkle in sparkles:
            sparkle.update()
            
        for bg_floral in background_florals:
            bg_floral['pulse'] += bg_floral['pulse_speed']
        
        # Draw everything
        # Beautiful moonlight gradient background
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            # Gradient from deep night blue to lighter moonlight
            r = int(30 * (1 - ratio) + 100 * ratio)
            g = int(40 * (1 - ratio) + 140 * ratio)
            b = int(80 * (1 - ratio) + 200 * ratio)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))
        
        # Draw background florals (static but pulsing)
        for bg_floral in background_florals:
            pulse_scale = 0.8 + 0.2 * math.sin(bg_floral['pulse'])
            size = bg_floral['size'] * pulse_scale
            alpha = 40 + int(20 * math.sin(bg_floral['pulse']))
            
            floral_surface = pygame.Surface((int(size * 2), int(size * 2)), pygame.SRCALPHA)
            
            # Simple star-like floral
            for i in range(8):
                angle = i * (math.pi / 4)
                outer_x = size + math.cos(angle) * size
                outer_y = size + math.sin(angle) * size
                inner_x = size + math.cos(angle + math.pi/8) * (size * 0.4)
                inner_y = size + math.sin(angle + math.pi/8) * (size * 0.4)
                
                points = [
                    (size, size),
                    (outer_x, outer_y),
                    (inner_x, inner_y)
                ]
                floral_color = (*MOONLIGHT_WHITE, alpha)
                pygame.draw.polygon(floral_surface, floral_color, points)
            
            screen.blit(floral_surface, (int(bg_floral['x'] - size), int(bg_floral['y'] - size)))
        
        # Draw elegant florals
        for floral in florals:
            floral.draw(screen)
            
        # Draw sparkles
        for sparkle in sparkles:
            sparkle.draw(screen)
        
        # Draw title with moonlight styling
        title_alpha = min(255, int(progress * 400))
        title = title_font.render("Red Light Green Light", True, MOONLIGHT_WHITE)
        title.set_alpha(title_alpha)
        
        # Title glow effect
        glow_surface = pygame.Surface((title.get_width() + 40, title.get_height() + 40), pygame.SRCALPHA)
        for r in range(20, 0, -1):
            alpha = int(15 * (r / 20) * (title_alpha / 255))
            glow_color = (*MOONLIGHT_BLUE, alpha)
            pygame.draw.rect(glow_surface, glow_color, 
                           (20 - r, 20 - r, title.get_width() + 2*r, title.get_height() + 2*r),
                           border_radius=12)
        
        screen.blit(glow_surface, (WIDTH//2 - glow_surface.get_width()//2, HEIGHT//2 - 180))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 160))
        
        # Draw loading bar
        loading_bar.draw(screen)
        
        # Draw rabbit
        rabbit.draw(screen)
        
        # Draw loading text
        if progress < 1.0:
            dots = "." * (int(current_time * 2) % 4)
            loading_text = info_font.render(f"Loading{dots}", True, MOONLIGHT_WHITE)
            screen.blit(loading_text, (WIDTH//2 - loading_text.get_width()//2, HEIGHT//2 + 85))
        else:
            ready_text = info_font.render("Ready! Press any key to continue...", True, MOONLIGHT_WHITE)
            pulse_alpha = int(128 + 127 * math.sin(current_time * 3))
            ready_text.set_alpha(pulse_alpha)
            screen.blit(ready_text, (WIDTH//2 - ready_text.get_width()//2, HEIGHT//2 + 85))
        
        pygame.display.flip()
        time.sleep(1/60)
    
        # Fade out loading screen music
    fade_out_music(1.0)

# =============================================================================
# ORIGINAL SECOND PAGE CLASSES WITH YOUR REQUESTED MODIFICATIONS
# =============================================================================

# Glowing Moon for Second Page
class GlowingMoon:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.glow_phase = 0
        
    def update(self):
        self.glow_phase += 0.02
        
    def draw(self, surface):
        # Outer glow
        glow_size = self.size * (1.8 + 0.2 * math.sin(self.glow_phase))
        glow_surface = pygame.Surface((int(glow_size * 2), int(glow_size * 2)), pygame.SRCALPHA)
        
        # Create radial gradient for glow
        for r in range(int(glow_size), 0, -1):
            alpha = int(60 * (r / glow_size))
            glow_color = (*MOONLIGHT_BLUE, alpha)
            pygame.draw.circle(glow_surface, glow_color, 
                             (int(glow_size), int(glow_size)), r)
        
        surface.blit(glow_surface, (int(self.x - glow_size), int(self.y - glow_size)))
        
        # Moon itself
        pygame.draw.circle(surface, MOONLIGHT_WHITE, (int(self.x), int(self.y)), int(self.size))
        
        # Moon details (craters)
        for i in range(3):
            angle = i * (2 * math.pi / 3) + self.glow_phase
            crater_x = self.x + math.cos(angle) * (self.size * 0.4)
            crater_y = self.y + math.sin(angle) * (self.size * 0.4)
            pygame.draw.circle(surface, (200, 220, 255), (int(crater_x), int(crater_y)), int(self.size * 0.15))

# Aesthetic Transparent Button for Second Page
class AestheticButton:
    def __init__(self, x, y, width, height, text):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.is_hovered = False
        self.hover_progress = 0
        self.glow_timer = 0
        
    def update(self):
        # Update hover animation
        if self.is_hovered:
            self.hover_progress = min(self.hover_progress + 0.1, 1)
        else:
            self.hover_progress = max(self.hover_progress - 0.1, 0)
            
        self.glow_timer += 0.05
                
    def draw(self, surface):
        # Button surface with alpha
        button_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        
        # Base transparent fill with hover effect
        base_alpha = 80 + int(40 * self.hover_progress)
        base_color = (*PASTEL_BLUE, base_alpha)
        
        # Draw button with soft glow when hovered
        if self.hover_progress > 0:
            glow_alpha = int(60 * self.hover_progress * (0.8 + 0.2 * math.sin(self.glow_timer)))
            glow_color = (*MOONLIGHT_WHITE, glow_alpha)
            pygame.draw.rect(button_surface, glow_color, (0, 0, self.rect.width, self.rect.height), 
                           border_radius=15)
        
        # Main button
        pygame.draw.rect(button_surface, base_color, (0, 0, self.rect.width, self.rect.height), 
                        border_radius=15)
        border_color = (*MOONLIGHT_WHITE, 180)
        pygame.draw.rect(button_surface, border_color, (0, 0, self.rect.width, self.rect.height), 
                        2, border_radius=15)
        
        # Button text
        text_color = MOONLIGHT_WHITE if self.hover_progress > 0.5 else (230, 235, 255)
        text_surf = button_font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=(self.rect.width // 2, self.rect.height // 2))
        button_surface.blit(text_surf, text_rect)
        
        # Blit the button onto the main surface
        surface.blit(button_surface, self.rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

# Mode Selection Dropdown
class ModeDropdown:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_open = False
        self.is_hovered = False
        self.hover_progress = 0
        self.glow_timer = 0
        self.current_mode = "Day Mode"
        
        # Mode options
        self.modes = ["Day Mode", "Night Mode"]
        self.mode_buttons = []
        
        # Create buttons for each mode
        for i, mode in enumerate(self.modes):
            mode_btn = AestheticButton(x, y + height + (i * height), width, height, mode)
            self.mode_buttons.append(mode_btn)
        
    def update(self):
        # Update hover animation for main button
        if self.is_hovered:
            self.hover_progress = min(self.hover_progress + 0.1, 1)
        else:
            self.hover_progress = max(self.hover_progress - 0.1, 0)
            
        self.glow_timer += 0.05
        
        # Update mode buttons if dropdown is open
        if self.is_open:
            for btn in self.mode_buttons:
                btn.update()
                
    def draw(self, surface):
        # Draw main mode button
        button_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
    
        # Base transparent fill with hover effect
        base_alpha = 80 + int(40 * self.hover_progress)
        base_color = (*PASTEL_BLUE, base_alpha)
        
        # Draw button with soft glow when hovered
        if self.hover_progress > 0:
            glow_alpha = int(60 * self.hover_progress * (0.8 + 0.2 * math.sin(self.glow_timer)))
            glow_color = (*MOONLIGHT_WHITE, glow_alpha)
            pygame.draw.rect(button_surface, glow_color, (0, 0, self.rect.width, self.rect.height), 
                        border_radius=15)
    
        # Main button
        pygame.draw.rect(button_surface, base_color, (0, 0, self.rect.width, self.rect.height), 
                        border_radius=15)
        border_color = (*MOONLIGHT_WHITE, 180)
        pygame.draw.rect(button_surface, border_color, (0, 0, self.rect.width, self.rect.height), 
                        2, border_radius=15)
    
        # Button text with dropdown indicator
        text_color = MOONLIGHT_WHITE if self.hover_progress > 0.5 else (230, 235, 255)
        mode_text = f"MODE: {self.current_mode}"
        text_surf = button_font.render(mode_text, True, text_color)
        text_rect = text_surf.get_rect(center=(self.rect.width // 2, self.rect.height // 2))
        button_surface.blit(text_surf, text_rect)
        
        # Dropdown indicator (arrow)
        arrow_size = 8
        arrow_y = self.rect.height // 2
        if self.is_open:
            # Up arrow
            pygame.draw.polygon(button_surface, text_color, [
                (self.rect.width - 25, arrow_y - arrow_size//2),
                (self.rect.width - 15, arrow_y - arrow_size//2),
                (self.rect.width - 20, arrow_y + arrow_size//2)
            ])
        else:
            # Down arrow
            pygame.draw.polygon(button_surface, text_color, [
                (self.rect.width - 25, arrow_y + arrow_size//2),
                (self.rect.width - 15, arrow_y + arrow_size//2),
                (self.rect.width - 20, arrow_y - arrow_size//2)
            ])
        
        surface.blit(button_surface, self.rect)
        
        # Draw dropdown if open
        if self.is_open:
            # # Create dark blue box for dropdown
            # dropdown_height = len(self.modes) * self.rect.height
            # dropdown_rect = pygame.Rect(self.rect.x, self.rect.y - dropdown_height, self.rect.width, dropdown_height)
            
            # # Draw dark blue background with border
            # pygame.draw.rect(surface, (30, 40, 80), dropdown_rect, border_radius=15)
            # pygame.draw.rect(surface, MOONLIGHT_BLUE, dropdown_rect, 2, border_radius=15)
            
            # Draw mode buttons
            for btn in self.mode_buttons:
                btn.draw(surface)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
        # Check hover for mode buttons if dropdown is open
        if self.is_open:
            for btn in self.mode_buttons:
                btn.check_hover(pos)
                
    def handle_click(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check if main button is clicked
            if self.rect.collidepoint(pos):
                self.is_open = not self.is_open
                return True
                
            # Check if mode buttons are clicked
            if self.is_open:
                for i, btn in enumerate(self.mode_buttons):
                    if btn.rect.collidepoint(pos):
                        self.current_mode = self.modes[i]
                        self.is_open = False
                        global current_game_mode
                        current_game_mode = "day" if self.current_mode == "Day Mode" else "night"
                        return True
                        
            # Close dropdown if clicking elsewhere
            if self.is_open and not any(btn.rect.collidepoint(pos) for btn in self.mode_buttons):
                self.is_open = False
                
        return False

# Simple Particle System
class SimpleParticle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.uniform(1, 2)
        self.speed = random.uniform(0.5, 1.5)
        
    def update(self):
        self.y -= self.speed
        if self.y < -10:
            self.y = HEIGHT + 10
            self.x = random.randint(0, WIDTH)
            
    def draw(self, surface):
        pygame.draw.circle(surface, TEXT_COLOR, (int(self.x), int(self.y)), int(self.size))

# Moving City Background (Subway Surfers style)
class CityBackground:
    def __init__(self):
        self.buildings = []
        self.generate_buildings()
        
    def generate_buildings(self):
        self.buildings = []
        building_width = 80
        spacing = 40
        num_buildings = WIDTH // (building_width + spacing) + 2
        
        for i in range(num_buildings):
            x = i * (building_width + spacing)
            height = random.randint(100, 400)
            windows = []
            
            # Add windows to building
            for wy in range(20, height - 20, 30):
                for wx in range(10, building_width - 10, 25):
                    if random.random() > 0.3:  # 70% chance of window
                        windows.append((wx, wy))
            
            self.buildings.append({
                'x': x,
                'height': height,
                'width': building_width,
                'windows': windows,
                'speed': random.uniform(0.5, 1.5)
            })
    
    def update(self):
        for building in self.buildings:
            building['x'] -= building['speed']
            if building['x'] < -building['width']:
                building['x'] = WIDTH
                building['height'] = random.randint(100, 400)
    
    def draw(self, surface):
        # Draw sky
        surface.fill(BACKGROUND_COLOR)
        
        # Draw buildings
        for building in self.buildings:
            x, height, width = building['x'], building['height'], building['width']
            
            # Building main structure
            pygame.draw.rect(surface, CITY_COLOR, (x, HEIGHT - height, width, height))
            
            # Building highlights
            pygame.draw.line(surface, (60, 90, 120), (x, HEIGHT - height), (x, HEIGHT), 2)
            pygame.draw.line(surface, (60, 90, 120), (x + width, HEIGHT - height), (x + width, HEIGHT), 2)
            
            # Windows
            for wx, wy in building['windows']:
                window_color = (241, 196, 15) if random.random() > 0.7 else (52, 152, 219)
                pygame.draw.rect(surface, window_color, 
                               (x + wx, HEIGHT - height + wy, 15, 20))

# Simple Traffic Light
class SimpleTrafficLight:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = "red"
        self.timer = 0
        
    def update(self, dt):
        self.timer += dt
        if self.timer >= 2.0:
            self.state = "green" if self.state == "red" else "red"
            self.timer = 0
            
    def draw(self, surface):
        # Traffic light pole
        pygame.draw.rect(surface, (100, 100, 100), (self.x - 5, self.y, 10, 100))
        
        # Traffic light box
        pygame.draw.rect(surface, (50, 50, 50), (self.x - 25, self.y - 80, 50, 80), border_radius=10)
        pygame.draw.rect(surface, (30, 30, 30), (self.x - 25, self.y - 80, 50, 80), 2, border_radius=10)
        
        # Lights
        red_color = ACCENT_COLOR if self.state == "red" else (80, 0, 0)
        green_color = BUTTON_COLOR if self.state == "green" else (0, 80, 0)
        
        pygame.draw.circle(surface, red_color, (self.x, self.y - 55), 12)
        pygame.draw.circle(surface, green_color, (self.x, self.y - 25), 12)

# Scrollable Rules Modal
class ScrollableRulesModal:
    def __init__(self):
        self.visible = False
        self.scroll_y = 0
        self.max_scroll = 0
        self.scroll_dragging = False
        self.scroll_drag_start = 0
        
    def show(self):
        self.visible = True
        self.scroll_y = 0
        
    def hide(self):
        self.visible = False
        self.scroll_y = 0
        
    def handle_event(self, event):
        if not self.visible:
            return False
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:  # Scroll up
                self.scroll_y = max(0, self.scroll_y - 20)
                return True
            elif event.button == 5:  # Scroll down
                self.scroll_y = min(self.max_scroll, self.scroll_y + 20)
                return True
            elif event.button == 1:  # Left click
                # Check if clicking on scrollbar
                scrollbar_rect = pygame.Rect(WIDTH//2 + 300, HEIGHT//2 - 200, 10, 400)
                if scrollbar_rect.collidepoint(event.pos):
                    self.scroll_dragging = True
                    self.scroll_drag_start = event.pos[1]
                    return True
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.scroll_dragging = False
                return True
                
        elif event.type == pygame.MOUSEMOTION:
            if self.scroll_dragging:
                # Calculate new scroll position based on drag
                drag_delta = event.pos[1] - self.scroll_drag_start
                scroll_ratio = drag_delta / 400  # 400 is the scrollbar height
                self.scroll_y = max(0, min(self.max_scroll, self.scroll_y + scroll_ratio * self.max_scroll))
                self.scroll_drag_start = event.pos[1]
                return True
                
        return False
        
    def draw(self, surface):
        if not self.visible:
            return
            
        # Semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # Modal box
        modal_rect = pygame.Rect(WIDTH//2 - 350, HEIGHT//2 - 250, 700, 500)
        pygame.draw.rect(surface, (30, 40, 80), modal_rect, border_radius=25)
        pygame.draw.rect(surface, MOONLIGHT_BLUE, modal_rect, 3, border_radius=25)
        
        # Title
        title = button_font.render("HOW TO PLAY - RED LIGHT GREEN LIGHT", True, MOONLIGHT_WHITE)
        surface.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 230))
        
        # Create content surface for scrolling
        content_height = 700  # Taller than the visible area to enable scrolling
        content_surface = pygame.Surface((650, content_height), pygame.SRCALPHA)
        content_surface.fill((0, 0, 0, 0))  # Transparent
        
        # Rules content
        rules = [
            "GAME OBJECTIVE:",
            "  Reach the finish line without getting caught moving!",
            "",
            "HOW TO PLAY:",
            "  GREEN LIGHT - Run forward as fast as you can!",
            "  RED LIGHT - Stop moving immediately!",
            "  If you move during RED LIGHT - You are out!",
            "  Reach the finish line to win the game!",
            "",
            "CONTROLS:",
            "  Use arrow keys or WASD keys for movement",
            "",
            "TIPS:",
            "  • Listen carefully for the commands",
            "  • Stop instantly when you hear RED LIGHT",
            "  • Use quick bursts during GREEN LIGHT",
            "  • Watch the traffic light for visual cues"
        ]
        
        # Draw rules on content surface
        y_offset = 0
        for i, rule in enumerate(rules):
            # Color code different sections
            if any(keyword in rule for keyword in ["GAME OBJECTIVE", "HOW TO PLAY", "CONTROLS", "TIPS"]):
                text_color = MOONLIGHT_WHITE
                font_style = pygame.font.SysFont("verdana", 26, bold=True)
            elif any(keyword in rule for keyword in ["GREEN LIGHT", "RED LIGHT"]):
                text_color = HOVER_COLOR
                font_style = info_font
            else:
                text_color = (200, 220, 255)
                font_style = info_font
                
            text = font_style.render(rule, True, text_color)
            content_surface.blit(text, (10, y_offset))
            y_offset += 32 if font_style == info_font else 36
        
        # Update max scroll based on content
        self.max_scroll = max(0, content_height - 400)
        
        # Apply scrolling
        visible_rect = pygame.Rect(0, self.scroll_y, 650, 400)
        
        # Draw content with clipping
        clip_rect = pygame.Rect(WIDTH//2 - 325, HEIGHT//2 - 180, 650, 400)
        surface.set_clip(clip_rect)
        surface.blit(content_surface, (WIDTH//2 - 325, HEIGHT//2 - 180 - self.scroll_y))
        surface.set_clip(None)
        
        # Draw scrollbar if content is taller than visible area
        if content_height > 400:
            scrollbar_rect = pygame.Rect(WIDTH//2 + 300, HEIGHT//2 - 180, 10, 400)
            pygame.draw.rect(surface, (100, 100, 120), scrollbar_rect, border_radius=5)
            
            # Calculate scroll thumb position and size
            thumb_height = max(30, 400 * 400 / content_height)
            thumb_ratio = self.scroll_y / self.max_scroll
            thumb_y = HEIGHT//2 - 180 + thumb_ratio * (400 - thumb_height)
            thumb_rect = pygame.Rect(WIDTH//2 + 300, thumb_y, 10, thumb_height)
            pygame.draw.rect(surface, MOONLIGHT_BLUE, thumb_rect, border_radius=5)
        
        # Close instruction
        close_text = info_font.render("Press ESC to close", True, HOVER_COLOR)
        surface.blit(close_text, (WIDTH//2 - close_text.get_width()//2, HEIGHT//2 + 230))

# Second Page - Original but with Moon and Styled Title
def show_original_second_page(play_btn, mode_dropdown, rules_btn, quit_btn, city_bg, traffic_lights, particles, rules_modal, moon):
    # Update background and animations
    city_bg.update()
    
    for particle in particles:
        particle.update()
        
    for light in traffic_lights:
        light.update(1/60)
    
    play_btn.update()
    mode_dropdown.update()
    rules_btn.update()
    quit_btn.update()
    
    moon.update()
    
    # Draw everything
    city_bg.draw(screen)
    
    # Draw road
    pygame.draw.rect(screen, ROAD_COLOR, (0, HEIGHT - 100, WIDTH, 100))
    
    # Draw road markings
    for i in range(0, WIDTH, 40):
        pygame.draw.rect(screen, TEXT_COLOR, (i, HEIGHT - 50, 20, 5))
    
    # Draw particles
    for particle in particles:
        particle.draw(screen)
    
    # Draw traffic lights
    for light in traffic_lights:
        light.draw(screen)
    
    # Draw moon
    moon.draw(screen)
    
    # Draw title with stylish typography
    title1 = title_font.render("RED LIGHT", True, MOONLIGHT_WHITE)
    title2 = title_font.render("GREEN LIGHT", True, DEEP_MOONLIGHT)
    
    # Glow effects for titles
    glow_surface1 = pygame.Surface((title1.get_width() + 20, title1.get_height() + 20), pygame.SRCALPHA)
    glow_surface2 = pygame.Surface((title2.get_width() + 20, title2.get_height() + 20), pygame.SRCALPHA)
    
    # Soft white glow for first title
    for r in range(10, 0, -1):
        alpha = int(15 * (r / 10))
        glow_color1 = (*MOONLIGHT_WHITE, alpha)
        pygame.draw.rect(glow_surface1, glow_color1, 
                       (10 - r, 10 - r, title1.get_width() + 2*r, title1.get_height() + 2*r),
                       border_radius=8)
    
    # Blue glow for second title
    for r in range(10, 0, -1):
        alpha = int(15 * (r / 10))
        glow_color2 = (*MOONLIGHT_BLUE, alpha)
        pygame.draw.rect(glow_surface2, glow_color2, 
                       (10 - r, 10 - r, title2.get_width() + 2*r, title2.get_height() + 2*r),
                       border_radius=8)
    
    # Position titles
    screen.blit(glow_surface1, (WIDTH//2 - glow_surface1.get_width()//2, 93))
    screen.blit(glow_surface2, (WIDTH//2 - glow_surface2.get_width()//2, 173))
    
    screen.blit(title1, (WIDTH//2 - title1.get_width()//2, 100))
    screen.blit(title2, (WIDTH//2 - title2.get_width()//2, 180))
    
    # Draw buttons
    play_btn.draw(screen)
    mode_dropdown.draw(screen)
    rules_btn.draw(screen)
    quit_btn.draw(screen)
    
    # Draw footer
    footer = info_font.render("Press PLAY to start your adventure", True, MOONLIGHT_WHITE)
    screen.blit(footer, (WIDTH//2 - footer.get_width()//2, HEIGHT - 40))
    
    # Draw rules modal if visible
    rules_modal.draw(screen)

# Launch game function - Updated to handle different modes
def launch_game():
    try:
        print(f"Launching Red Light Green Light in {current_game_mode} mode...")
        # Stop music before launching game
        stop_music()
        pygame.quit()
        
        # Determine which game file to launch based on mode
        if current_game_mode == "day":
            game_file = "daymodegame.py"
        else:
            game_file = "nightmodegame.py"
            
        if os.path.exists(game_file):
            subprocess.run([sys.executable, game_file])
            print(f"Game session ended - {current_game_mode} mode")
        else:
            print(f"ERROR: {game_file} file not found!")
            print("Please make sure the game files are in the same directory")
            input("Press Enter to continue...")
            return False
        return True
        
    except Exception as e:
        print(f"Error launching game: {e}")
        input("Press Enter to continue...")
        return False
    
    # Music Control Functions
def load_music(song_path):
    """Load and play background music"""
    global current_music, music_loaded
    
    try:
        if os.path.exists(song_path):
            pygame.mixer.music.load(song_path)
            pygame.mixer.music.set_volume(0.3)  # Set volume to 30%
            music_loaded = True
            current_music = song_path
            print(f"Loaded music: {os.path.basename(song_path)}")
            return True
        else:
            print(f"Music file not found: {song_path}")
            return False
    except Exception as e:
        print(f"Error loading music: {e}")
        return False

def play_music(loop=True):
    """Play the loaded music"""
    if music_loaded:
        pygame.mixer.music.play(-1 if loop else 0)  # -1 for infinite loop
        print("Music started")

def stop_music():
    """Stop background music"""
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        print("Music stopped")

def fade_out_music(duration=1.0):
    """Fade out music smoothly"""
    if pygame.mixer.music.get_busy():
        # Get current volume
        current_volume = pygame.mixer.music.get_volume()
        steps = 20
        step_duration = duration / steps
        step_reduction = current_volume / steps
        
        for i in range(steps):
            new_volume = current_volume - (step_reduction * (i + 1))
            pygame.mixer.music.set_volume(max(0, new_volume))
            time.sleep(step_duration)
        
        pygame.mixer.music.stop()
        pygame.mixer.music.set_volume(0.3)  # Reset volume for next play
        print("Music faded out")

def toggle_music():
    """Toggle music on/off"""
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.pause()
        print("Music paused")
    else:
        pygame.mixer.music.unpause()
        print("Music resumed")

# Main game loop
def main():
    clock = pygame.time.Clock()
    running = True
    
    # Create aesthetic UI components for second page
    button_width, button_height = 300, 70
    button_spacing = 85
    start_y = 300
    
    play_btn = AestheticButton(WIDTH//2 - button_width//2, start_y, button_width, button_height, "PLAY")
    rules_btn = AestheticButton(WIDTH//2 - button_width//2, start_y + button_spacing, button_width, button_height, "HOW TO PLAY")
    quit_btn = AestheticButton(WIDTH//2 - button_width//2, start_y + button_spacing * 2, button_width, button_height, "QUIT")
    mode_dropdown = ModeDropdown(WIDTH//2 - button_width//2, start_y + button_spacing * 3, button_width, button_height)
    
    city_bg = CityBackground()
    traffic_lights = [
        SimpleTrafficLight(200, HEIGHT - 100),
        SimpleTrafficLight(WIDTH - 200, HEIGHT - 100)
    ]
    particles = [SimpleParticle() for _ in range(30)]
    rules_modal = ScrollableRulesModal()
    
    # Create moon for second page
    moon = GlowingMoon(WIDTH - 120, 120, 45)
    
    # Show moonlight floral loading screen
    show_moonlight_floral_loading()

    # Load and play song2 for main menu (second page)
    song2_path = r"C:\\4th Year project\project\music\song2.mp3"
    if load_music(song2_path):
        play_music(loop=True)
    else:
        print("Main menu music not found, continuing without audio")
    
    # Main menu loop (second page)
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        # Update hover states
        play_btn.check_hover(mouse_pos)
        mode_dropdown.check_hover(mouse_pos)
        rules_btn.check_hover(mouse_pos)
        quit_btn.check_hover(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Handle mode dropdown events
            if mode_dropdown.handle_click(mouse_pos, event):
                continue
                
            # Handle scrollable rules modal events
            if rules_modal.handle_event(event):
                continue
                
            # Handle button clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_btn.rect.collidepoint(mouse_pos):
                    if launch_game():
                        running = False
                elif rules_btn.rect.collidepoint(mouse_pos):
                    rules_modal.show()
                elif quit_btn.rect.collidepoint(mouse_pos):
                    # Stop music before quitting
                    stop_music()
                    running = False
                elif rules_modal.visible:
                    # Close modal if clicking outside
                    rules_modal.hide()
            
            # Close rules modal with ESC
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    rules_modal.hide()
        
        # Draw second page with all modifications
        show_original_second_page(play_btn, mode_dropdown, rules_btn, quit_btn, city_bg, traffic_lights, particles, rules_modal, moon)
        
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
    