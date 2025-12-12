from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import math
import sys
import random
import pygame
import os

# ===== SCORE SYSTEM VARIABLES =====
score_system = {
    'current_score': -999,
    'base_distance_points': 0,
    'time_bonus': 0,
    # 'accuracy_bonus': 0,
    'combo_streak': 0,
    'combo_multiplier': 1.0,
    'difficulty_multiplier': 1.0,
    'penalties': 0,
    'last_score_update': 0,
    'score_animation_value': 0,
    'score_popups': [],  # List of active score popups
    'show_score_board': False,
    'score_board_timer': 0
}

# ===== FINAL SCOREBOARD VARIABLES =====
final_scoreboard = {
    'visible': False,
    'animation_progress': 0.0,
    'display_duration': 8.0,
    'display_timer': 0.0,
    'slide_in_direction': 1,
    'particle_effects': [],
    'confetti_active': False,
    'final_score': 0,
    'game_status': ''  # 'WIN' or 'LOSE'
}

# ===== MENU SYSTEM VARIABLES =====
menu_visible = False
game_paused = False
sound_enabled = True
final_score_displayed = False
final_score = 0

# Menu button dimensions and positions
menu_width = 400
menu_height = 450
button_width = 300
button_height = 50
button_spacing = 15

# Button states for hover effects
buttons = {
    "pause": {"hover": False},
    "restart": {"hover": False},
    "sound": {"hover": False},
    "score": {"hover": False},
    "quit": {"hover": False}
}

# ===== UI VARIABLES =====
settings_button_rect = (20, 20, 40, 40)  # x, y, width, height for settings button
score_display_pos = (770, 760)  # Position for score display

# Camera-related variables
camera_pos = (0, 200, 500)
camera_mode = "third_person"
fovY = 60

# Environment variables
FINISH_LINE_Z = -1000
START_LINE_Z = 250
PATH_WIDTH = 800

# Sky and cloud variables
SKY_RADIUS = 2000
NUM_CLOUDS = 15
cloud_positions = []

# Doll-related variables
DOLL_POSITION = (0, 0, -980)
DOLL_HEIGHT = 175
DOLL_HEAD_RADIUS = 42
DOLL_BODY_WIDTH = 70
DOLL_BODY_HEIGHT = 112
DOLL_BODY_DEPTH = 35

# Game state variables
is_red_light = False
last_toggle_time = 0
red_light_duration = 3.0 
green_light_duration = 5.0
doll_rotation = 180
rotation_speed = 720
is_rotating = False

# Player-related variables
player_pos = [0, 0, 200]
player_height = 100 
player_width = 25
player_depth = 20
player_speed = 3
player_is_moving = False
player_alive = True
player_won = False
was_moving_during_red = False

# Add this right after the player variables:
keys_pressed = {
    'w': False, 'a': False, 's': False, 'd': False
}

# Timer-related variables
game_timer = 60.0
start_time = 0
game_active = False
countdown_started = False

player_falling = False
player_rotation = 0
bullet_pos = None
bullet_active = False
bullet_speed = 30
bullet_size = 15

# Tree-related variables
TREE_HEIGHT = 120
TREE_TRUNK_RADIUS = 8
TREE_CROWN_RADIUS = 35
TREE_TYPES = ["pine"]
NUM_TREES = 20  # Number of trees on each side

# ===== MUSIC VARIABLES =====
pygame.mixer.init()
music_loaded = False
current_music = None

# ===== SOUND EFFECT VARIABLES =====
sound_effects_loaded = False
victory_sound = None
game_over_sound = None

# ===== AI SYSTEM VARIABLES =====
ai_system = {
    'adaptive_difficulty': 1.0,
    'player_skill_level': 0.5,
    'reaction_time_history': [],
    'success_patterns': [],
    'learning_rate': 0.1,
    'prediction_accuracy': 0.0
}

# Arrays to store tree positions
left_tree_positions = []
right_tree_positions = []

GUARD_POSITIONS = [(DOLL_POSITION[0] - 150, 0, DOLL_POSITION[2] + 50),(DOLL_POSITION[0] + 150, 0, DOLL_POSITION[2] + 50)]

# ===== SCORE SYSTEM FUNCTIONS =====
def initialize_score_system():
    """Initialize or reset the score system"""
    global score_system
    score_system = {
        'current_score': -999,
        'base_distance_points': 0,
        'time_bonus': 0,
        'combo_streak': 0,
        'combo_multiplier': 1.0,
        'difficulty_multiplier': 1.0,
        'penalties': 0,
        'last_score_update': time.time(),
        'score_animation_value': 0,
        'score_popups': [],
        'show_score_board': False,
        'score_board_timer': 0
    }

def update_light_duration():
    global red_light_duration, green_light_duration
    
    # Make timing adapt based on player progress
    progress = (START_LINE_Z - player_pos[2]) / (START_LINE_Z - FINISH_LINE_Z)
    
    # As player gets closer, red lights get shorter (harder)
    red_light_duration = max(1.0, 3.0 - (progress * 2.0))
    
    # Green lights get shorter too
    green_light_duration = max(1.5, 5.0 - (progress * 3.0))

def update_distance_points():
    """Update points based on distance traveled during green light"""
    if not is_red_light and player_is_moving and player_alive:
        distance_traveled = abs(player_pos[2] - START_LINE_Z)
        max_distance = abs(FINISH_LINE_Z - START_LINE_Z)
        progress = distance_traveled / max_distance
        
        # Base points for moving forward
        points = int(progress * 100)  # Small continuous points
        
        if points > score_system['base_distance_points']:
            # Only add points if we've progressed
            point_gain = points - score_system['base_distance_points']
            score_system['base_distance_points'] = points
            # add_score(point_gain, "Distance")
            score_system['current_score'] += point_gain
            score_system['last_score_update'] = time.time()
            return True
    return False

def update_time_bonus():
    if game_active and player_alive and not player_won:
        time_elapsed = time.time() - start_time
        max_time_bonus = 1000
        new_time_bonus = max(0, int(max_time_bonus - (time_elapsed * 10)))
        
        # Always update and award the difference
        if new_time_bonus != score_system['time_bonus']:
            bonus_gain = new_time_bonus - score_system['time_bonus']
            score_system['time_bonus'] = new_time_bonus
            if bonus_gain > 0:
                add_score(bonus_gain, "Time Bonus")

def apply_movement_penalty():
    """Apply penalty for moving during red light"""
    global score_system
    
    if was_moving_during_red and is_red_light and not is_rotating:
        # Reset combo streak
        score_system['combo_streak'] = 0
        score_system['combo_multiplier'] = 1.0
        
        # Apply penalty
        penalty = 50
        score_system['current_score'] = max(0, score_system['current_score'] - penalty)
        score_system['penalties'] += penalty
        
        # Create penalty popup
        create_score_popup(player_pos[0], player_pos[1] + 100, player_pos[2], 
                          f"-{penalty}", 
                          (1, 0, 0))  # Red for penalty
        return True
    return False

def add_score(points, reason=""):
    """Add points to the current score with animation and popup"""
    global score_system
    
    # Apply multipliers
    multiplied_points = int(points * score_system['combo_multiplier'] * score_system['difficulty_multiplier'])
    
    # Update score
    score_system['current_score'] += multiplied_points
    score_system['last_score_update'] = time.time()
    
    # Show score board for significant point gains
    if multiplied_points >= 100:
        show_score_board(2.0)  # Show for 2 seconds
    
    # Create score popup
    if multiplied_points > 0:
        color = (0, 1, 0)  # Green for positive points
        if "Combo" in reason:
            color = (0, 1, 1)  # Cyan for combo
        elif "Perfect" in reason:
            color = (1, 1, 0)  # Yellow for perfect stops
            
        create_score_popup(player_pos[0], player_pos[1] + 100, player_pos[2], 
                          f"+{multiplied_points}", 
                          color)
    
    # Start score animation
    score_system['score_animation_value'] = 1.0

def create_score_popup(x, y, z, text, color):
    """Create a floating score popup at the specified position"""
    global score_system
    
    popup = {
        'x': x,
        'y': y,
        'z': z,
        'text': text,
        'color': color,
        'life': 2.0,  # Total lifespan in seconds
        'age': 0.0,   # Current age
        'velocity_y': 2.0  # Floating upward speed
    }
    
    score_system['score_popups'].append(popup)

def update_score_popups():
    """Update all active score popups"""
    global score_system
    
    current_time = time.time()
    dt = 0.016  # Approximate frame time
    
    for popup in score_system['score_popups'][:]:
        popup['age'] += dt
        popup['y'] += popup['velocity_y'] * dt
        
        # Remove expired popups
        if popup['age'] >= popup['life']:
            score_system['score_popups'].remove(popup)

def draw_score_popups():
    """Draw all active score popups"""
    global score_system
    
    for popup in score_system['score_popups']:
        # Calculate alpha based on age (fade out)
        progress = popup['age'] / popup['life']
        alpha = 1.0 - progress
        
        # Calculate screen position (simplified projection)
        screen_x = 500 + (popup['x'] * 0.5)  # Rough approximation
        screen_y = 400 + (popup['y'] * 0.5) - (progress * 100)  # Float upward
        
        # Draw the popup text
        glColor4f(popup['color'][0], popup['color'][1], popup['color'][2], alpha)
        draw_text(screen_x - len(popup['text']) * 4, screen_y, popup['text'], 
                 font=GLUT_BITMAP_HELVETICA_18) # pyright: ignore[reportUndefinedVariable]

def update_score_animation():
    """Update the score display animation"""
    global score_system
    
    if score_system['score_animation_value'] > 0:
        # Smooth decay - faster at first, slower at end
        decay_rate = 0.15 if score_system['score_animation_value'] > 1.0 else 0.08
        score_system['score_animation_value'] -= decay_rate
        if score_system['score_animation_value'] < 0:
            score_system['score_animation_value'] = 0

def calculate_final_score():
    """Calculate final score without modifying current_score"""
    base_score = score_system['current_score']
    final_score = base_score
    
    if player_won:
        # Add winning bonuses
        final_score += 1000  # Victory bonus
        final_score += int(game_timer * 20)  # Time bonus
        
        if score_system['penalties'] == 0:
            final_score += 500  # Perfect game bonus
    
    # APPLY MULTIPLIERS to final score
    final_score = int(final_score * score_system['combo_multiplier'] * score_system['difficulty_multiplier'])
    
    return final_score



def update_difficulty_multiplier():
    """Update difficulty multiplier based on game progress"""
    global score_system
    
    if game_active and player_alive:
        distance_traveled = abs(player_pos[2] - START_LINE_Z)
        max_distance = abs(FINISH_LINE_Z - START_LINE_Z)
        progress = distance_traveled / max_distance
        
        # Increase difficulty multiplier as player progresses
        score_system['difficulty_multiplier'] = 1.0 + (progress * 0.5)

def show_score_board(duration=3.0):
    """Show the score board in the center of the screen"""
    global score_system
    score_system['show_score_board'] = True
    score_system['score_board_timer'] = duration

def update_score_board():
    """Update the score board timer"""
    global score_system
    
    if score_system['show_score_board']:
        score_system['score_board_timer'] -= 0.016  # Approximate frame time
        if score_system['score_board_timer'] <= 0:
            score_system['show_score_board'] = False

def draw_score_board():
    """Draw the score board in the center of the screen"""
    if not score_system['show_score_board']:
        return
    
    # Calculate animation progress (fade in/out)
    progress = min(1.0, score_system['score_board_timer'] / 3.0)
    alpha = 1.0 if progress > 0.1 else progress * 10  # Quick fade in, slow fade out
    
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Score board dimensions
    board_width = 500
    board_height = 300
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    # Draw semi-transparent background with border
    glColor4f(0.1, 0.1, 0.3, 0.9 * alpha)
    glBegin(GL_QUADS)
    glVertex2f(board_x, board_y)
    glVertex2f(board_x + board_width, board_y)
    glVertex2f(board_x + board_width, board_y + board_height)
    glVertex2f(board_x, board_y + board_height)
    glEnd()
    
    # Draw border
    glColor4f(0.5, 0.5, 1.0, 1.0 * alpha)
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(board_x, board_y)
    glVertex2f(board_x + board_width, board_y)
    glVertex2f(board_x + board_width, board_y + board_height)
    glVertex2f(board_x, board_y + board_height)
    glEnd()
    
    # Draw title
    glColor4f(1.0, 1.0, 1.0, 1.0 * alpha)
    draw_text_2d(board_x + board_width//2 - 60, board_y + board_height - 50, 
                "SCORE BOARD", font=GLUT_BITMAP_HELVETICA_18)
    
    # Draw current score (large and prominent)
    glColor4f(1.0, 1.0, 0.0, 1.0 * alpha)  # Gold color for main score
    score_text = f"TOTAL: {score_system['current_score']}"
    draw_text_2d(board_x + board_width//2 - 70, board_y + board_height - 100, 
                score_text, font=GLUT_BITMAP_HELVETICA_18)
    
    # Draw score breakdown
    y_offset = board_y + board_height - 150
    line_height = 25
    
    # Distance points
    glColor4f(0.0, 1.0, 0.0, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Distance: {score_system['base_distance_points']}")
    y_offset -= line_height
    
    # Time bonus
    glColor4f(0.0, 1.0, 1.0, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Time Bonus: {score_system['time_bonus']}")
    y_offset -= line_height
    
    # Combo multiplier
    if score_system['combo_multiplier'] > 1.0:
        glColor4f(1.0, 0.5, 1.0, 1.0 * alpha)
        draw_text_2d(board_x + 30, y_offset, f"Combo: x{score_system['combo_multiplier']:.1f}")
        y_offset -= line_height
    
    # Penalties
    if score_system['penalties'] > 0:
        glColor4f(1.0, 0.0, 0.0, 1.0 * alpha)
        draw_text_2d(board_x + 30, y_offset, f"Penalties: -{score_system['penalties']}")
        y_offset -= line_height
    
    # Difficulty multiplier
    glColor4f(0.8, 0.8, 0.8, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Difficulty: x{score_system['difficulty_multiplier']:.1f}")
    
    # Draw progress bar for combo streak
    if score_system['combo_streak'] > 0:
        bar_width = 200
        bar_height = 15
        bar_x = board_x + (board_width - bar_width) // 2
        bar_y = board_y + 50
        
        # Background
        glColor4f(0.3, 0.3, 0.3, 0.7 * alpha)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width, bar_y)
        glVertex2f(bar_x + bar_width, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
        # Progress
        combo_progress = min(score_system['combo_streak'] / 10.0, 1.0)
        glColor4f(0.0, 1.0, 1.0, 1.0 * alpha)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width * combo_progress, bar_y)
        glVertex2f(bar_x + bar_width * combo_progress, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
        # Border
        glColor4f(1.0, 1.0, 1.0, 1.0 * alpha)
        glLineWidth(2.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width, bar_y)
        glVertex2f(bar_x + bar_width, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
        # Combo text
        glColor4f(1.0, 1.0, 1.0, 1.0 * alpha)
        draw_text_2d(bar_x + bar_width//2 - 20, bar_y + bar_height + 5, 
                    f"Combo: {score_system['combo_streak']}")
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def show_final_scoreboard():
    """Show the final scoreboard with animations"""
    global final_scoreboard, game_active
    
    print(f"DEBUG: show_final_scoreboard called. player_won={player_won}, game_active={game_active}")
    
    final_scoreboard['visible'] = True
    final_scoreboard['animation_progress'] = 0.0
    final_scoreboard['display_timer'] = final_scoreboard['display_duration']
    final_scoreboard['slide_in_direction'] = 1
    final_scoreboard['confetti_active'] = player_won
    final_scoreboard['final_score'] = calculate_final_score()
    final_scoreboard['game_status'] = 'VICTORY !' if player_won else 'GAME OVER'

    # Play appropriate sound effect based on game outcome
    if player_won:
        play_victory_sound()
    else:
        play_game_over_sound()
    
    # Properly end the game when scoreboard shows
    game_active = False
    
    print(f"DEBUG: Final scoreboard set up. visible={final_scoreboard['visible']}, status={final_scoreboard['game_status']}")
    
    # Generate confetti particles only for victory
    if player_won:
        final_scoreboard['particle_effects'] = []
        for _ in range(150):
            particle = {
                'x': random.uniform(0, 1000),
                'y': random.uniform(800, 1200),
                'z': 0,
                'color': (
                    random.uniform(0.7, 1.0),
                    random.uniform(0.7, 1.0), 
                    random.uniform(0.7, 1.0)
                ),
                'size': random.uniform(3, 8),
                'speed': random.uniform(2, 8),
                'rotation': random.uniform(0, 360),
                'rotation_speed': random.uniform(-5, 5)
            }
            final_scoreboard['particle_effects'].append(particle)



def hide_final_scoreboard():
    """Hide the final scoreboard with slide-out animation"""
    global final_scoreboard
    final_scoreboard['slide_in_direction'] = -1
    final_scoreboard['confetti_active'] = False

def update_final_scoreboard():
    """Update scoreboard animations and timers"""
    global final_scoreboard
    
    if not final_scoreboard['visible']:
        return
    
    # Update animation progress
    if final_scoreboard['slide_in_direction'] == 1:
        final_scoreboard['animation_progress'] = min(
            final_scoreboard['animation_progress'] + 0.05, 1.0
        )
    else:
        final_scoreboard['animation_progress'] = max(
            final_scoreboard['animation_progress'] - 0.08, 0.0
        )
        if final_scoreboard['animation_progress'] <= 0:
            final_scoreboard['visible'] = False
            return
    
    # Update display timer
    if final_scoreboard['slide_in_direction'] == 1:
        final_scoreboard['display_timer'] -= 0.016
        if final_scoreboard['display_timer'] <= 0:
            hide_final_scoreboard()
    
    # Update confetti particles
    if final_scoreboard['confetti_active']:
        for particle in final_scoreboard['particle_effects']:
            particle['y'] -= particle['speed']
            particle['rotation'] += particle['rotation_speed']
            
            # Reset particles that fall off screen
            if particle['y'] < -50:
                particle['y'] = random.uniform(800, 1200)
                particle['x'] = random.uniform(0, 1000)

def draw_final_scoreboard():
    """Draw the modern animated final scoreboard - 850×800 SIZE"""
    if not final_scoreboard['visible'] or final_scoreboard['animation_progress'] <= 0:
        return
    
    # Calculate animation values
    progress = final_scoreboard['animation_progress']
    ease_out = 1 - (1 - progress) ** 2  # Ease out animation
    
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Draw semi-transparent overlay
    glColor4f(0.0, 0.0, 0.0, 0.7 * progress)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    # LARGER Scoreboard dimensions and position - 850×800
    board_width = 850
    board_height = 800
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    # Animated Y position (slides in from top)
    animated_y = board_y - (1 - ease_out) * 100
    
    # Draw main scoreboard with modern gradient
    draw_modern_panel(board_x, animated_y, board_width, board_height, progress)
    
    # Draw status banner
    status_color = (0.0, 0.8, 0.2, 1.0) if player_won else (0.9, 0.1, 0.1, 1.0)
    draw_status_banner(board_x, animated_y + board_height - 100, board_width, 100, 
                      final_scoreboard['game_status'], status_color, progress)
    
    # Draw score display with animation
    draw_animated_score(board_x + board_width//2, animated_y + board_height - 200, 
                       score_system['base_distance_points'], progress)
    
    # Draw score breakdown - properly positioned
    draw_score_breakdown(board_x + 75, animated_y + board_height - 350, board_width - 150, progress)
    
    # Draw action buttons - BELOW SCORE BREAKDOWN
    draw_scoreboard_buttons(board_x + 175, animated_y + 150, board_width - 350, progress)
    
    # Draw confetti for victory
    if final_scoreboard['confetti_active']:
        draw_confetti(progress)
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_modern_panel(x, y, width, height, progress):
    """Draw a modern panel with gradient and shadow effect"""
    # Shadow effect
    shadow_offset = 8
    glColor4f(0.0, 0.0, 0.0, 0.4 * progress)
    glBegin(GL_QUADS)
    glVertex2f(x + shadow_offset, y - shadow_offset)
    glVertex2f(x + width + shadow_offset, y - shadow_offset)
    glVertex2f(x + width + shadow_offset, y + height - shadow_offset)
    glVertex2f(x + shadow_offset, y + height - shadow_offset)
    glEnd()
    
    # Main panel with gradient
    glBegin(GL_QUADS)
    glColor4f(0.12, 0.12, 0.22, 0.95 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(0.08, 0.08, 0.16, 0.95 * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    # Panel border
    glLineWidth(4.0)
    glBegin(GL_LINE_LOOP)
    glColor4f(0.4, 0.4, 0.8, 1.0 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()

def draw_status_banner(x, y, width, height, status, color, progress):
    """Draw the status banner at the top of the scoreboard"""
    # Banner background with gradient
    glBegin(GL_QUADS)
    glColor4f(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, color[3] * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(color[0], color[1], color[2], color[3] * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    # Banner text
    glColor4f(1.0, 1.0, 1.0, 1.0 * progress)
    text_width = len(status) * 20
    text_x = x + (width - text_width) // 2
    text_y = y + (height - 25) // 2
    
    glRasterPos2f(text_x, text_y)
    for ch in status:
        glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(ch))

def draw_confetti(progress):
    """Draw confetti particles for victory celebration"""
    if not final_scoreboard['confetti_active']:
        return
    
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    for particle in final_scoreboard['particle_effects']:
        glPushMatrix()
        glTranslatef(particle['x'], particle['y'], 0)
        glRotatef(particle['rotation'], 0, 0, 1)
        
        # Draw confetti piece (small rectangle)
        glColor4f(particle['color'][0], particle['color'][1], particle['color'][2], 0.8 * progress)
        glBegin(GL_QUADS)
        glVertex2f(-particle['size'], -particle['size'])
        glVertex2f(particle['size'], -particle['size'])
        glVertex2f(particle['size'], particle['size'])
        glVertex2f(-particle['size'], particle['size'])
        glEnd()
        
        glPopMatrix()
    
    glDisable(GL_BLEND)

def draw_score_breakdown(x, y, width, progress):
    """Draw the detailed score breakdown with proper values"""
    # Title
    glColor4f(0.8, 0.8, 1.0, 1.0 * progress)
    draw_text_2d(x + width//2 - 80, y, "SCORE BREAKDOWN", font=GLUT_BITMAP_HELVETICA_18)
    
    y_offset = y - 45
    line_height = 28
    
    # Calculate actual values for display
    distance_bonus = score_system['base_distance_points']
    time_bonus = score_system['time_bonus'] if not player_won else int(game_timer * 20)
    # accuracy_bonus = score_system['combo_streak'] * 25
    penalties = score_system['penalties']
    
    # Distance points
    draw_score_line(x, y_offset, "Distance Traveled", distance_bonus, 
                   (0.2, 0.8, 0.2), progress)
    y_offset -= line_height
    
    # Time bonus
    draw_score_line(x, y_offset, "Time Bonus", time_bonus, 
                   (0.2, 0.7, 0.8), progress)
    y_offset -= line_height
    
    # Penalties
    if penalties > 0:
        draw_score_line(x, y_offset, "Penalties", -penalties, 
                       (0.9, 0.2, 0.2), progress)
        y_offset -= line_height
    
    # Combo multiplier
    if score_system['combo_multiplier'] > 1.0:
        draw_score_line(x, y_offset, f"Combo Multiplier (x{score_system['combo_multiplier']:.1f})", 
                       0, (0.8, 0.4, 0.9), progress, is_multiplier=True)
        y_offset -= line_height
    
    # Winning bonuses
    if player_won:
        win_bonus = 1000
        draw_score_line(x, y_offset, "Victory Bonus", win_bonus, 
                       (0.1, 0.9, 0.1), progress)
        y_offset -= line_height
        
        # Perfect game bonus
        if penalties == 0:
            perfect_bonus = 500
            draw_score_line(x, y_offset, "Perfect Game Bonus", perfect_bonus, 
                           (1.0, 0.84, 0.0), progress)
            y_offset -= line_height
    
    # Difficulty multiplier
    draw_score_line(x, y_offset, f"Difficulty Multiplier (x{score_system['difficulty_multiplier']:.1f})", 
                   0, (0.8, 0.8, 0.8), progress, is_multiplier=True)
    
    # Add separator line above buttons
    glLineWidth(3.0)
    glBegin(GL_LINES)
    glColor4f(0.5, 0.5, 0.8, 0.7 * progress)
    glVertex2f(x, y_offset - 40)
    glVertex2f(x + width, y_offset - 40)
    glEnd()

def draw_scoreboard_buttons(x, y, width, progress):
    """Draw action buttons on the scoreboard - PROPERLY POSITIONED BELOW SCORE BREAKDOWN"""
    button_height = 50
    button_spacing = 20
    button_width = width
    
    # Position buttons below score breakdown
    buttons_start_y = y
    
    # Play Again button
    draw_modern_button(x, buttons_start_y, button_width, button_height, "🔄 PLAY AGAIN", 
                      (0.2, 0.7, 0.2), progress)
    
    # Main Menu button
    draw_modern_button(x, buttons_start_y - button_height - button_spacing, button_width, button_height, 
                      "🏠 MAIN MENU", (0.3, 0.3, 0.7), progress)
    
    # Quit button
    draw_modern_button(x, buttons_start_y - 2 * (button_height + button_spacing), button_width, button_height, 
                      "❌ QUIT GAME", (0.7, 0.2, 0.2), progress)

def draw_modern_button(x, y, width, height, text, color, progress):
    """Draw a modern button with hover effect"""
    # Button background with gradient
    glBegin(GL_QUADS)
    glColor4f(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, 0.9 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(color[0], color[1], color[2], 0.9 * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    # Button border
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glColor4f(color[0] * 1.3, color[1] * 1.3, color[2] * 1.3, 1.0 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    # Button text
    glColor4f(1.0, 1.0, 1.0, 1.0 * progress)
    text_width = len(text) * 12
    text_x = x + (width - text_width) // 2
    text_y = y + (height - 20) // 2
    
    # Use larger font for button text
    glRasterPos2f(text_x, text_y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

def draw_animated_score(x, y, score, progress):
    """Draw the animated score display"""
    # Score label
    glColor4f(0.9, 0.9, 1.0, 1.0 * progress)
    draw_text_2d(x - 90, y + 50, "FINAL SCORE", font=GLUT_BITMAP_HELVETICA_18)
    
    # Score value with scale animation - larger font
    scale = 1.0 + (1 - progress) * 0.5  # Start big and scale down
    glColor4f(1.0, 0.9, 0.1, 1.0 * progress)
    score_text = f"{score}"
    text_width = len(score_text) * 30  # Larger text for score
    draw_text_large(x - text_width // 2, y - 15, score_text, progress)
    
    # Score underline
    glLineWidth(4.0)
    glBegin(GL_LINES)
    glColor4f(0.5, 0.5, 1.0, 0.8 * progress)
    glVertex2f(x - 150, y - 35)
    glVertex2f(x + 150, y - 35)
    glEnd()

def draw_text_large(x, y, text, progress):
    """Draw larger text for the final score"""
    glColor4f(1.0, 0.9, 0.1, 1.0 * progress)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(ch))

def draw_score_line(x, y, label, value, color, progress, is_multiplier=False):
    """Draw a single score breakdown line with better spacing"""
    # Label
    glColor4f(0.9, 0.9, 1.0, 1.0 * progress)
    draw_text_2d(x, y, label, font=GLUT_BITMAP_HELVETICA_18)
    
    # Value - aligned to the right with better spacing
    if is_multiplier:
        value_text = "Active"
    else:
        value_text = f"+{value}" if value > 0 else f"{value}" if value < 0 else "0"
    
    glColor4f(color[0], color[1], color[2], 1.0 * progress)
    draw_text_2d(x + 500, y, value_text, font=GLUT_BITMAP_HELVETICA_18)


def handle_scoreboard_click(x, y):
    """Handle clicks on the final scoreboard buttons"""
    if not final_scoreboard['visible']:
        return False
    
    gl_y = 800 - y  # Convert to OpenGL coordinate system
    
    # Scoreboard dimensions - 850×800
    board_width = 850
    board_height = 800
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    # Check if click is within scoreboard bounds
    if not (board_x <= x <= board_x + board_width and 
            board_y <= gl_y <= board_y + board_height):
        return False
    
    # Button positions (updated to match new layout)
    button_width = 500
    button_height = 50
    button_spacing = 20
    button_x = board_x + 175
    
    # Buttons positioned in the layout
    buttons_start_y = board_y + 150
    
    buttons_y = [
        buttons_start_y,
        buttons_start_y - (button_height + button_spacing),
        buttons_start_y - 2 * (button_height + button_spacing)
    ]
    
    # Check button clicks
    for i, button_y in enumerate(buttons_y):
        if (button_x <= x <= button_x + button_width and 
            button_y <= gl_y <= button_y + button_height):
            if i == 0:  # Play Again
                restart_game()
                return True
            elif i == 1:  # Main Menu
                global game_active, menu_visible
                game_active = False
                menu_visible = True  # CHANGED FROM False TO True - THIS IS THE FIX
                # Stop music when returning to main menu
                stop_background_music()
                hide_final_scoreboard()
                print("Returning to main menu...")
                return True
            elif i == 2:  # Quit Game
                # import sys
                # sys.exit()
                glutLeaveMainLoop()
    
    return False

def update_score_system():
    """Update all score system components"""
    if not game_active or game_paused or menu_visible:
        return
    
    # Update various score components
    update_distance_points()
    update_time_bonus()
    # check_accuracy_bonus()
    apply_movement_penalty()
    update_score_popups()
    update_score_animation()
    update_difficulty_multiplier()
    update_score_board()

# ===== IMPROVE DEATH ANIMATION HANDLING =====
def update_death_animation():
    """Update death animation and handle scoreboard transition"""
    global game_active, final_scoreboard
    
    # Only proceed if player is dead but death animation is still playing
    if not player_alive and (player_falling or bullet_active):
        # Check if death animation is complete
        death_animation_complete = (
            not bullet_active and  # Bullet has hit
            player_falling and  # Player is falling
            player_rotation >= 90  # Player has fully fallen
        )
        
        if death_animation_complete and not final_scoreboard['visible']:
            # Death animation complete - NOW show scoreboard
            game_active = False
            stop_background_music()
            game_active = False
            show_final_scoreboard()

# ===== MOVEMENT DETECTION FUNCTION =====
def player_is_moving():
    """Check if player is currently pressing movement keys"""
    return player_is_moving  # We use the existing global variable


def toggle_menu():
    """Toggle menu visibility without automatically pausing"""
    global menu_visible, keys_pressed, start_time, game_timer

    # Only allow opening menu if game is active (not in main menu state)
    if not game_active and not menu_visible:
        return False
    
    menu_visible = not menu_visible
    
    if menu_visible:
        print("Menu opened")
        # Reset keys when opening menu to prevent stuck keys
        keys_pressed['w'] = False
        keys_pressed['a'] = False
        keys_pressed['s'] = False
        keys_pressed['d'] = False
        
        # If we're opening the menu from the main menu state, ensure game is not active
        if not game_active:
            print("Main menu displayed")
    else:
        print("Menu closed")
    
    return True
        

def handle_settings_button_click(x, y):
    """Check if settings button was clicked"""
    btn_x, btn_y, btn_w, btn_h = settings_button_rect
    gl_y = 800 - y  # Convert to OpenGL coordinate system
    
    # Check if click is within button bounds
    if (btn_x <= x <= btn_x + btn_w and 
        btn_y <= gl_y <= btn_y + btn_h):
        toggle_menu()
        return True
    return False

def draw_menu():
    """Draw the semi-transparent menu overlay"""
    if not menu_visible:
        return
    
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Set up orthographic projection for 2D menu rendering
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Disable depth testing for 2D overlay
    glDisable(GL_DEPTH_TEST)
    
    # Enable blending for transparency
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Draw semi-transparent dark overlay
    glColor4f(0.1, 0.1, 0.2, 0.7)  # Dark blue with transparency
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    # Calculate menu position (centered)
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    
    # Draw menu background
    glColor4f(0.2, 0.2, 0.3, 0.9)
    glBegin(GL_QUADS)
    glVertex2f(menu_x, menu_y)
    glVertex2f(menu_x + menu_width, menu_y)
    glVertex2f(menu_x + menu_width, menu_y + menu_height)
    glVertex2f(menu_x, menu_y + menu_height)
    glEnd()
    
    # Draw menu border
    glColor4f(0.1, 0.1, 0.5, 1.0)
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(menu_x, menu_y)
    glVertex2f(menu_x + menu_width, menu_y)
    glVertex2f(menu_x + menu_width, menu_y + menu_height)
    glVertex2f(menu_x, menu_y + menu_height)
    glEnd()
    
    # Draw menu title
    glColor3f(1.0, 1.0, 1.0)
    draw_text_2d(menu_x + menu_width//2 - 80, menu_y + menu_height - 50, "GAME MENU", font=GLUT_BITMAP_HELVETICA_18)
    
    # Calculate button positions
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    # Draw buttons
    draw_button("pause", "Pause Game", button_x, button_start_y)
    draw_button("restart", "🔁 Restart Game", button_x, button_start_y - (button_height + button_spacing))
    # FIX: Remove the conditional text here since it's handled in draw_button
    draw_button("sound", "Sound Toggle", button_x, button_start_y - 2 * (button_height + button_spacing))
    draw_button("score", "🏆 View Final Score", button_x, button_start_y - 3 * (button_height + button_spacing))
    draw_button("quit", "❌ Quit to Main Menu", button_x, button_start_y - 4 * (button_height + button_spacing))
    
    # Draw final score if displayed
    if final_score_displayed:
        glColor3f(1.0, 1.0, 0.0)
        draw_text_2d(menu_x + menu_width//2 - 60, menu_y + 80, f"Final Score: {final_score}")
        draw_text_2d(menu_x + menu_width//2 - 100, menu_y + 50, "Click anywhere to close")
    
    # Restore OpenGL state
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_button(button_id, text, x, y):
    """Draw a menu button with hover effect"""
    hover = buttons[button_id]["hover"]
    
    # Button background with hover effect
    if hover:
        glColor4f(0.3, 0.3, 0.5, 0.9)  # Lighter when hovered
    else:
        glColor4f(0.25, 0.25, 0.4, 0.8)
    
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + button_width, y)
    glVertex2f(x + button_width, y + button_height)
    glVertex2f(x, y + button_height)
    glEnd()
    
    # Button border
    if hover:
        glColor4f(0.5, 0.5, 1.0, 1.0)  # Brighter border when hovered
    else:
        glColor4f(0.4, 0.4, 0.6, 1.0)
    
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + button_width, y)
    glVertex2f(x + button_width, y + button_height)
    glVertex2f(x, y + button_height)
    glEnd()
    
    # Update button text based on current state
    if button_id == "pause":
        button_text = "▶ Resume Game" if game_paused else "⏸️ Pause Game"
    elif button_id == "sound":
        # FIX: Show correct sound state
        button_text = "Sound Off" if sound_enabled else "Sound On"
    elif button_id == "score":
        if final_score_displayed:
            button_text = "🏆 Hide Score"
        else:
            button_text = "🏆 View Score"
    else:
        button_text = text
    
    # Button text
    glColor3f(1.0, 1.0, 1.0)
    text_x = x + (button_width - len(button_text) * 9) // 2
    draw_text_2d(text_x, y + (button_height - 18) // 2, button_text)

def draw_text_2d(x, y, text, font=GLUT_BITMAP_HELVETICA_12):
    """Draw text in 2D screen coordinates"""
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def handle_menu_click(x, y):
    """Handle mouse clicks in the menu"""
    global final_score_displayed, final_score, sound_enabled, game_active, menu_visible, game_paused
    
    if not menu_visible:
        return False
    
    # Convert y coordinate to OpenGL coordinate system
    gl_y = 800 - y
    
    # Calculate menu and button positions
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    # Check if click is within menu bounds
    if not (menu_x <= x <= menu_x + menu_width and menu_y <= gl_y <= menu_y + menu_height):
         # Click outside menu - close menu and final score display
        if final_score_displayed:
            final_score_displayed = False
            play_click_sound()
        else:
            menu_visible = False
        return True
    
    # Handle final score display click
    if final_score_displayed:
        final_score_displayed = False
        play_click_sound()
        return True
    
    # Check button clicks
    buttons_y_positions = [
        button_start_y,
        button_start_y - (button_height + button_spacing),
        button_start_y - 2 * (button_height + button_spacing),
        button_start_y - 3 * (button_height + button_spacing),
        button_start_y - 4 * (button_height + button_spacing)
    ]
    
    button_names = ["pause", "restart", "sound", "score", "quit"]
    
    for i, button_y in enumerate(buttons_y_positions):
        if (button_x <= x <= button_x + button_width and 
            button_y <= gl_y <= button_y + button_height):
            return handle_button_click(button_names[i])
    
    return False

def handle_button_click(button_id):
    """Handle button click actions"""
    global sound_enabled, final_score_displayed, final_score, game_active, menu_visible, game_paused, start_time
    
    play_click_sound()
    
    if button_id == "pause":
        # Toggle pause state
        game_paused = not game_paused
        menu_visible = game_paused  # Keep menu visible only when paused
        
        if game_paused:
            print("Game paused")
            # Pause music when game is paused
            pause_background_music()
            # When pausing, adjust start_time to freeze the timer
            start_time = time.time() - (60.0 - game_timer)
            # Reset keys when pausing
            keys_pressed['w'] = False
            keys_pressed['a'] = False
            keys_pressed['s'] = False
            keys_pressed['d'] = False
        else:
            print("Game resumed")
            # Unpause music when game is resumed
            if sound_enabled:
                unpause_background_music()
            # When resuming, adjust start_time to continue from where we left off
            start_time = time.time() - (60.0 - game_timer)
             # Close menu after pause/resume
        menu_visible = False
            
    elif button_id == "restart":
        # Use the new restart function
        menu_visible = False
        game_paused = False
        restart_game()
        return True
        
    elif button_id == "sound":
        # Use the new sound toggle function
        toggle_sound()
        print(f"Sound {'enabled' if sound_enabled else 'disabled'}")
        # CLOSE MENU after sound toggle
        menu_visible = False
        return True
        
    elif button_id == "score":
        # Show final score
        if not player_alive or player_won:
            final_score = calculate_final_score()
        else:
            final_score = score_system['current_score']
        final_score_displayed = True
        return True
        
    elif button_id == "quit":
        # Return to main menu state
        game_active = False
        menu_visible = False
        game_paused = False
        print("Returning to main menu...")
        return True
    
    # Explicitly return True to indicate the click was handled
    return True

def play_click_sound():
    """Play a click sound"""
    if sound_enabled:
        print("*click*")  # Placeholder for actual sound
    return True

def calculate_current_score():
    """Calculate current score during gameplay"""
    return score_system['current_score']

def update_button_hover(x, y):
    """Update button hover states based on mouse position"""
    if not menu_visible:
        return
    
    # Convert y coordinate to OpenGL coordinate system
    gl_y = 800 - y
    
    # Calculate menu and button positions
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    # Reset all hover states
    for button in buttons.values():
        button["hover"] = False
    
    # Skip hover detection if final score is displayed
    if final_score_displayed:
        return
    
    # Check hover for each button
    buttons_y_positions = [
        button_start_y,
        button_start_y - (button_height + button_spacing),
        button_start_y - 2 * (button_height + button_spacing),
        button_start_y - 3 * (button_height + button_spacing),
        button_start_y - 4 * (button_height + button_spacing)
    ]
    
    button_names = ["pause", "restart", "sound", "score", "quit"]
    
    for i, button_y in enumerate(buttons_y_positions):
        if (button_x <= x <= button_x + button_width and 
            button_y <= gl_y <= button_y + button_height):
            buttons[button_names[i]]["hover"] = True
            break

# ===== UI FUNCTIONS =====
def draw_settings_button():
    """Draw the clickable settings button in top-left corner"""
    x, y, w, h = settings_button_rect
    
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    
    # Draw circular settings button background
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Button background (light gray circle)
    glColor4f(0.8, 0.8, 0.8, 0.9)
    draw_circle(x + w//2, y + h//2, w//2)
    
    # Button border
    glColor4f(0.3, 0.3, 0.3, 1.0)
    glLineWidth(2.0)
    draw_circle_outline(x + w//2, y + h//2, w//2)
    
    # Settings gear icon
    glColor3f(0.2, 0.2, 0.2)
    draw_gear_icon(x + w//2, y + h//2, w//2 - 5)
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_circle(cx, cy, radius, segments=32):
    """Draw a filled circle"""
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        glVertex2f(cx + radius * math.cos(angle), cy + radius * math.sin(angle))
    glEnd()

def draw_circle_outline(cx, cy, radius, segments=32):
    """Draw a circle outline"""
    glBegin(GL_LINE_LOOP)
    for i in range(segments):
        angle = 2.0 * math.pi * i / segments
        glVertex2f(cx + radius * math.cos(angle), cy + radius * math.sin(angle))
    glEnd()

def draw_gear_icon(cx, cy, radius):
    """Draw a simple gear icon"""
    # Draw outer gear teeth
    teeth = 8
    glBegin(GL_LINES)
    for i in range(teeth):
        angle = 2.0 * math.pi * i / teeth
        x1 = cx + radius * 0.7 * math.cos(angle)
        y1 = cy + radius * 0.7 * math.sin(angle)
        x2 = cx + radius * math.cos(angle)
        y2 = cy + radius * math.sin(angle)
        glVertex2f(x1, y1)
        glVertex2f(x2, y2)
    glEnd()
    
    # Draw inner circle
    draw_circle_outline(cx, cy, radius * 0.5)

def draw_score_display():
    """Draw the animated score display on screen in top-right corner"""
    if not game_active or menu_visible:
        return
        
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    
    # Draw score background with animation effect
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Animated background when score updates
    if score_system['score_animation_value'] > 0:
        pulse = abs(math.sin(time.time() * 10)) * score_system['score_animation_value']
        glColor4f(0.2, 0.4, 0.1, 0.7 + pulse * 0.3)  # Pulsing green
    else:
        glColor4f(0.1, 0.1, 0.2, 0.7)
    
    x, y = score_display_pos
    # Adjust the box to be properly positioned in top-right
    box_width = 180
    box_height = 40
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + box_width, y)
    glVertex2f(x + box_width, y - box_height)
    glVertex2f(x, y - box_height)
    glEnd()
    
    # Draw score text with animation
    if score_system['score_animation_value'] > 0:
        scale = 1.0 + score_system['score_animation_value'] * 0.2
        glColor3f(1.0, 1.0, 0.5)  # Yellow during animation
    else:
        scale = 1.0
        glColor3f(1.0, 1.0, 1.0)  # White normally
    
    # Draw main score - adjust text positioning
    draw_text_2d(x + 10, y - 25, f"SCORE: {score_system['current_score']}")
    
    # Draw combo multiplier if active - adjust positioning
    if score_system['combo_multiplier'] > 1.0:
        glColor3f(0.0, 1.0, 1.0)  # Cyan for combo
        draw_text_2d(x + 10, y - 40, f"COMBO: x{score_system['combo_multiplier']:.1f}")
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def handle_settings_button_click(x, y):
    """Check if settings button was clicked"""
    btn_x, btn_y, btn_w, btn_h = settings_button_rect
    gl_y = 800 - y  # Convert to OpenGL coordinate system
    
    # Check if click is within button bounds
    if (btn_x <= x <= btn_x + btn_w and 
        btn_y <= gl_y <= btn_y + btn_h):
        toggle_menu()
        return True
    return False

# MUSIC FUNCTION 
def load_background_music():
    """Load and play background music"""
    global music_loaded, current_music
    
    try:
        music_path = r"C:\study\4th Year\project\music\song3.mp3"
        
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.5)  # Set volume to 50%
            music_loaded = True
            print("Background music loaded successfully!")
        else:
            print(f"Music file not found at: {music_path}")
            
    except Exception as e:
        print(f"Error loading music: {e}")

def play_background_music():
    """Play background music in loop"""
    global music_loaded
    
    if not music_loaded:
        load_background_music()
    
    if music_loaded and sound_enabled:
        pygame.mixer.music.play(-1)  # -1 means loop indefinitely
        print("Background music started")

def stop_background_music():
    """Stop background music"""
    if music_loaded:
        pygame.mixer.music.stop()
        print("Background music stopped")

def pause_background_music():
    """Pause background music"""
    if music_loaded and pygame.mixer.music.get_busy():
        pygame.mixer.music.pause()
        print("Background music paused")

def unpause_background_music():
    """Unpause background music"""
    if music_loaded and sound_enabled:
        pygame.mixer.music.unpause()
        print("Background music unpaused")

def load_sound_effects():
    """Load victory and game over sound effects"""
    global sound_effects_loaded, victory_sound, game_over_sound
    
    try:
        # Update these paths to your actual sound files
        victory_path = r"C:\study\4th Year\project\music\victory_sound.mp3"
        game_over_path = r"C:\study\4th Year\project\music\game_over_sound.mp3"
        
        # Try to load victory sound
        if os.path.exists(victory_path):
            victory_sound = pygame.mixer.Sound(victory_path)
            print("Victory sound loaded successfully!")
        else:
            print(f"Victory sound not found at: {victory_path}")
            victory_sound = None
        
        # Try to load game over sound  
        if os.path.exists(game_over_path):
            game_over_sound = pygame.mixer.Sound(game_over_path)
            print("Game over sound loaded successfully!")
        else:
            print(f"Game over sound not found at: {game_over_path}")
            game_over_sound = None
        
        sound_effects_loaded = True
        
    except Exception as e:
        print(f"Error loading sound effects: {e}")

def play_victory_sound():
    """Play victory sound effect"""
    global victory_sound, sound_enabled
    
    if sound_enabled and victory_sound and sound_effects_loaded:
        try:
            victory_sound.play()
            print("Victory sound played!")
        except Exception as e:
            print(f"Error playing victory sound: {e}")

def play_game_over_sound():
    """Play game over sound effect"""
    global game_over_sound, sound_enabled
    
    if sound_enabled and game_over_sound and sound_effects_loaded:
        try:
            game_over_sound.play()
            print("Game over sound played!")
        except Exception as e:
            print(f"Error playing game over sound: {e}")

def toggle_sound():
    """Toggle all game sounds and music on/off"""
    global sound_enabled
    sound_enabled = not sound_enabled
    
    # Control background music based on sound setting
    if sound_enabled:
        # If sound is enabled and game is active, play/resume music
        if game_active and player_alive and not player_won and not game_paused:
            play_background_music()
        elif game_active and game_paused:
            # If game is paused but sound enabled, just set volume
            pygame.mixer.music.set_volume(0.5)
        # Set volume for sound effects
        if sound_effects_loaded:
            if victory_sound:
                victory_sound.set_volume(1.0)
            if game_over_sound:
                game_over_sound.set_volume(1.0)
    else:
        # If sound is disabled, stop music and mute effects
        stop_background_music()
        # Mute sound effects
        if sound_effects_loaded:
            if victory_sound:
                victory_sound.set_volume(0.0)
            if game_over_sound:
                game_over_sound.set_volume(0.0)
    
    print(f"Sound {'enabled' if sound_enabled else 'disabled'}")
    
def restart_game():
    """Wrapper function to restart the game without closing window"""
    global player_pos, player_alive, player_won, was_moving_during_red
    global is_red_light, last_toggle_time, doll_rotation, is_rotating
    global game_timer, start_time, game_active, countdown_started
    global player_falling, player_rotation, bullet_pos, bullet_active
    global menu_visible, game_paused, final_score_displayed
    global keys_pressed

     # Stop any playing sound effects
    try:
        if victory_sound:
            victory_sound.stop()
        if game_over_sound:
            game_over_sound.stop()
    except:
        pass
    
    # Reset all game state variables
    player_pos = [0, 0, 200]
    player_alive = True
    player_won = False
    was_moving_during_red = False
    player_falling = False
    player_rotation = 0
    bullet_pos = None
    bullet_active = False
    
    # Reset keys pressed
    keys_pressed = {'w': False, 'a': False, 's': False, 'd': False}
    
    # Reset game mechanics
    is_red_light = False
    last_toggle_time = time.time()
    doll_rotation = 180
    is_rotating = False
    
    # Reset timer
    game_timer = 60.0
    start_time = time.time()
    game_active = True
    countdown_started = True
    
    # Reset menu state
    menu_visible = False
    game_paused = False
    final_score_displayed = False
    
    # Reset score system
    initialize_score_system()

    # Restart background music
    play_background_music()
    
    print("Game restarted!")

        # Hide final scoreboard if visible
    hide_final_scoreboard()

def draw_guard(position, mirror=False):
    x, y, z = position
    
    glPushMatrix()
    glTranslatef(x, y, z)
    
    if mirror:
        glScalef(-1, 1, 1)  # Mirror for right side positioning
    
    # Guard's body
    glColor3f(1, 0, 0)  # Bright red
    glPushMatrix()
    glTranslatef(0, 60, 0)
    glScalef(50, 120, 40)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Guard's head
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, 135, 0)
    gluSphere(gluNewQuadric(), 25, 16, 16)
    glPopMatrix()
    
    # Red face mask
    glColor3f(1, 0, 0)  # Red
    glPushMatrix()
    glTranslatef(0, 140, 15)
    glScalef(50, 15, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Guard's arms - black and crossed in front
    glColor3f(0, 0, 0)  # Black
    
    # Left arm
    glPushMatrix()
    glTranslatef(-15, 80, 20)
    glRotatef(30, 0, 0, 1)
    glScalef(10, 40, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Right arm
    glPushMatrix()
    glTranslatef(15, 80, 20)
    glRotatef(-30, 0, 0, 1)
    glScalef(10, 40, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Guard's legs - black
    glColor3f(0, 0, 0)  # Black
    
    # Left leg
    glPushMatrix()
    glTranslatef(-15, 0, 0)
    glScalef(15, 60, 30)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Right leg
    glPushMatrix()
    glTranslatef(15, 0, 0)
    glScalef(15, 60, 30)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def draw_guards():
    # Draw left guard
    draw_guard(GUARD_POSITIONS[0], mirror=False)
    
    # Draw right guard
    draw_guard(GUARD_POSITIONS[1], mirror=True)

def draw_player():
    """Draw the player character using a combination of cubes and spheres"""
    x, y, z = player_pos
    
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Apply death animation rotation if player is dead and falling
    if not player_alive and player_falling:
        glRotatef(player_rotation, 1, 0, 0)  # Rotate around x-axis to fall forward
    
    # First-person mode logic - ONLY skip drawing if in first-person AND alive
    if camera_mode == "first_person" and player_alive:
        # Only draw hands in first-person when alive
        glColor3f(0.8, 0.6, 0.5)  # Skin color for arms
        
        # Left arm/hand (visible at bottom left of screen)
        glPushMatrix()
        glTranslatef(-20, player_height/2 - 30, -10)
        glRotatef(30, 1, 0, 0)  # Angle the arm forward
        glScalef(8, 40, 8)
        glutSolidCube(1.0)
        glPopMatrix()
        
        # Right arm/hand (visible at bottom right of screen)
        glPushMatrix()
        glTranslatef(20, player_height/2 - 30, -10)
        glRotatef(30, 1, 0, 0)  # Angle the arm forward
        glScalef(8, 40, 8)
        glutSolidCube(1.0)
        glPopMatrix()
        
        glPopMatrix()
        return
    
    # Full character rendering for: 
    # 1. Third-person mode when alive
    # 2. Any mode when dead (ensures character is visible during death animation)
    
    # Draw player's body (rectangular prism)
    glColor3f(0.118, 0.537, 0.537)  # Blue color for player's body
    glPushMatrix()
    glTranslatef(0, player_height/2 - 10, 0)  # Move up to place bottom at ground level
    glScalef(player_width, player_height/2, player_depth)  # Scale to player body dimensions
    glutSolidCube(1.0)  # Unit cube scaled to body dimensions
    glPopMatrix()
    
    # Draw player's head (sphere)
    glColor3f(0, 0, 0)  # Black color for head
    glPushMatrix()
    glTranslatef(0, player_height - 15, 0)  # Position on top of body
    gluSphere(gluNewQuadric(), 18, 16, 16)  # Head sphere
    glPopMatrix()
    
    # Draw player's legs
    glColor3f(0.118, 0.537, 0.537)  # Same blue color for legs
    
    # Left leg
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glScalef(8, 30, player_depth)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Right leg
    glPushMatrix()
    glTranslatef(10, 0, 0)
    glScalef(8, 30, player_depth)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Draw player's arms
    glColor3f(0.8, 0.6, 0.5)  # Skin color for arms
    
    # Left arm
    glPushMatrix()
    glTranslatef(-player_width/2 - 8, player_height/2, 0)
    glScalef(7, 35, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Right arm
    glPushMatrix()
    glTranslatef(player_width/2 + 8, player_height/2, 0)
    glScalef(7, 35, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def draw_bullet():
    """Draw the red bullet if it's active"""
    if bullet_active and bullet_pos:
        glPushMatrix()
        glColor3f(1.0, 0.0, 0.0)  # Bright red color
        glTranslatef(bullet_pos[0], bullet_pos[1], bullet_pos[2])
        
        # Create a glowing effect with a larger transparent sphere around the bullet
        glPushMatrix()
        glColor4f(1.0, 0.0, 0.0, 0.3)  # Semi-transparent red
        gluSphere(gluNewQuadric(), bullet_size * 1.5, 16, 16)
        glPopMatrix()
        
        # Solid core of the bullet
        glColor3f(1.0, 0.2, 0.0)
        gluSphere(gluNewQuadric(), bullet_size, 16, 16)
        
        glPopMatrix()

        

def handle_player_movement():
    global player_pos, player_is_moving, was_moving_during_red
    
    # Reset movement state
    player_is_moving = False
    
    if game_paused or menu_visible or not player_alive or player_won:
         # Also reset keys pressed to prevent movement when unpausing
        if game_paused:
            keys_pressed['w'] = False
            keys_pressed['a'] = False  
            keys_pressed['s'] = False
            keys_pressed['d'] = False
        return
    ai_enhanced_movement_detection()
    
    # Apply movement based on currently pressed keys
    moved_this_frame = False
    
    if keys_pressed['w']:
        player_pos[2] -= player_speed * 0.5
        moved_this_frame = True
    if keys_pressed['s']:
        player_pos[2] += player_speed * 0.3
        moved_this_frame = True
    if keys_pressed['a']:
        player_pos[0] -= player_speed * 0.3
        moved_this_frame = True
    if keys_pressed['d']:
        player_pos[0] += player_speed * 0.3
        moved_this_frame = True
    
    # Update movement state
    if moved_this_frame:
        player_is_moving = True
        # If moving during red light, mark for elimination
        if is_red_light and not is_rotating:
            was_moving_during_red = True
    
    # Keep player within path boundaries
    if player_pos[0] < -PATH_WIDTH/2 + player_width/2:
        player_pos[0] = -PATH_WIDTH/2 + player_width/2
    if player_pos[0] > PATH_WIDTH/2 - player_width/2:
        player_pos[0] = PATH_WIDTH/2 - player_width/2
    
    # Prevent moving past start line
    if player_pos[2] > START_LINE_Z:
        player_pos[2] = START_LINE_Z

def handle_player_death():
    """
    Handles the death animation when player is eliminated:
    - Makes the player fall/lie down
    - Creates a red bullet that shoots from doll's eye
    """
    global player_falling, player_rotation, bullet_pos, bullet_active, player_alive, game_active
    
    # If player just died and death animation hasn't started yet
    if not player_alive and not player_falling and not bullet_active:
        player_falling = True
        player_rotation = 0
        
        ai_enhanced_bullet_trajectory()
        bullet_active = True

    # Update falling animation for player
    if player_falling and player_rotation < 90:
        player_rotation += 5  # Rotate 5 degrees per frame until reaching 90 degrees
    
    # Update bullet position if active
    if bullet_active and bullet_pos:
        # Move the bullet in the direction vector
        bullet_pos[0] += bullet_pos[3] * bullet_speed
        bullet_pos[1] += bullet_pos[4] * bullet_speed
        bullet_pos[2] += bullet_pos[5] * bullet_speed
        
        # Check if bullet has reached player
        dist_x = bullet_pos[0] - player_pos[0]
        dist_y = bullet_pos[1] - (player_pos[1] + player_height/2)
        dist_z = bullet_pos[2] - player_pos[2]
        
        distance = math.sqrt(dist_x**2 + dist_y**2 + dist_z**2)
        
        # If bullet reached player or went too far, deactivate it
        if distance < 20 or distance > 2000:
            bullet_active = False

def check_game_conditions():
    """Updated to handle death animation flow"""
    global player_alive, player_won, was_moving_during_red, game_active, player_falling
    
    # Check if player moved during red light
    if was_moving_during_red and is_red_light and not is_rotating and player_alive:
        print("AI DETECTION: Movement pattern identified during red light phase!")
        player_alive = False
        
        print("Game Over! You moved during red light.")
        
    # Check for win condition - FIXED: Show scoreboard when player wins
    elif player_pos[2] <= FINISH_LINE_Z + 50 and player_alive and not player_won:
        player_won = True
        game_active = False  # End the game
        # Stop music when player wins
        stop_background_music()
        show_final_scoreboard()  # Show final scoreboard
        print("You won! You reached the finish line.")
        
    # Reset the movement flag when light turns green
    if not is_red_light:
        was_moving_during_red = False


def draw_text(x, y, text, font= GLUT_BITMAP_HELVETICA_18):
    glColor3f(0.1, 0.1, 0.5)  # Vibrant dark blue for all text
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_traffic_light():
    light_x = -150
    light_y = DOLL_HEIGHT + 100
    light_z = DOLL_POSITION[2] + 50
    
    glColor3f(0.3, 0.3, 0.3) 
    glPushMatrix()
    glTranslatef(light_x, light_y/2, light_z)
    glScalef(10, light_y, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Draw traffic light housing
    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(light_x, light_y + 40, light_z)
    glScalef(30, 80, 20)  # Rectangular box
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Draw red light (top)
    if is_red_light:
        glColor3f(1.0, 0.0, 0.0)  # Bright red
    else:
        glColor3f(0.5, 0.0, 0.0)  # Darker red
    
    glPushMatrix()
    glTranslatef(light_x, light_y + 70, light_z + 10)
    gluSphere(gluNewQuadric(), 12, 16, 16)  # Red sphere
    glPopMatrix()
    
    # Draw green light (bottom)
    if not is_red_light:
        glColor3f(0.0, 1.0, 0.0)  # Bright green
    else:
        glColor3f(0.0, 0.5, 0.0)  # Darker green
    
    glPushMatrix()
    glTranslatef(light_x, light_y + 10, light_z + 10)
    gluSphere(gluNewQuadric(), 12, 16, 16)  # Green sphere
    glPopMatrix()

def draw_doll():
    x, y, z = DOLL_POSITION
    
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(doll_rotation, 0, 1, 0)
    
    # doll's body
    glColor3f(1, 0.318, 0)
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT/2, 0)
    glScalef(DOLL_BODY_WIDTH, DOLL_BODY_HEIGHT, DOLL_BODY_DEPTH)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # doll's head
    glColor3f(0.769, 0.863, 0.863)
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2, 0)
    gluSphere(gluNewQuadric(), DOLL_HEAD_RADIUS, 24, 24)
    glPopMatrix()
    
    # Draw doll's eyes
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2, DOLL_HEAD_RADIUS - 5)
    
    # Left eye
    glColor3f(0, 0, 0)  # Black eyes
    glPushMatrix()
    glTranslatef(-20, 5, 0)
    gluSphere(gluNewQuadric(), 10, 16, 16)
    glPopMatrix()
    
    # Right eye
    glPushMatrix()
    glTranslatef(20, 5, 0)
    gluSphere(gluNewQuadric(), 10, 16, 16)
    glPopMatrix()
    
    glPopMatrix()

    # SIMPLE HUMAN-TYPE HAIR - Clean and natural looking
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS, 0)  # Position at top of head
    
    # Hair color - natural black/brown
    glColor3f(0.2, 0.1, 0.05)  # Dark brown color
    
    # Main hair cap - smooth base layer
    glPushMatrix()
    glTranslatef(0, 10, 0)  # Slightly above head
    glScalef(1.1, 0.3, 1.1)  # Flat, wide shape
    gluSphere(gluNewQuadric(), DOLL_HEAD_RADIUS + 5, 16, 16)
    glPopMatrix()
    
    # Hair sides - covering the sides of the head
    glPushMatrix()
    glTranslatef(0, -DOLL_HEAD_RADIUS/2, 0)
    
    # Left side hair
    glPushMatrix()
    glTranslatef(-DOLL_HEAD_RADIUS - 8, 15, 0)
    glScalef(15, 40, 25)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Right side hair
    glPushMatrix()
    glTranslatef(DOLL_HEAD_RADIUS + 8, 15, 0)
    glScalef(15, 40, 25)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()
    
    # Back hair - flowing down the back
    glPushMatrix()
    glTranslatef(0, -15, -DOLL_HEAD_RADIUS - 10)
    glScalef(DOLL_HEAD_RADIUS * 1.5, 50, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Front bangs - simple straight bangs
    glPushMatrix()
    glTranslatef(0, 5, DOLL_HEAD_RADIUS + 5)
    glScalef(DOLL_HEAD_RADIUS * 1.3, 8, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    # Hair part line (optional - adds detail)
    glColor3f(0.15, 0.08, 0.03)  # Slightly darker for part line
    glPushMatrix()
    glTranslatef(0, 15, DOLL_HEAD_RADIUS + 2)
    glScalef(2, 15, 1)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()
    # END OF SIMPLE HAIR SECTION

    # Draw doll's dress (conical shape below body)
    glColor3f(1, 0.569, 0.075)
    glPushMatrix()
    glTranslatef(0, 0, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), DOLL_BODY_WIDTH * 0.8, DOLL_BODY_WIDTH * 1.2, DOLL_BODY_HEIGHT/2, 24, 8) 
    glPopMatrix()
    
    # Draw doll's arms
    glColor3f(1, 0.906, 0.796)
    
    # Left arm
    glPushMatrix()
    glTranslatef(-DOLL_BODY_WIDTH/2 - 5, DOLL_BODY_HEIGHT - 30, 0)
    glRotatef(25, 0, 0, 1) 
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 15, 12, 60, 16, 8)
    
    # Left hand
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 15, 16, 16)
    glPopMatrix()
    
    # Right arm
    glPushMatrix()
    glTranslatef(DOLL_BODY_WIDTH/2 + 5, DOLL_BODY_HEIGHT - 30, 0)
    glRotatef(-25, 0, 0, 1)
    glRotatef(-90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 15, 12, 60, 16, 8)
    
    # Right hand
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 15, 16, 16)
    glPopMatrix()
    
    # Add a platform for the doll to stand on
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(0, -5, 0)
    glScalef(DOLL_BODY_WIDTH * 2, 10, DOLL_BODY_WIDTH)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def draw_environment():
    # Draw the main path from start to finish with a green gradient
    glBegin(GL_QUADS)
    # Bottom (closer to player) - darker green
    glColor3f(0.13, 0.55, 0.13)
    glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
    # Top (closer to doll) - lighter green
    glColor3f(0.4, 0.85, 0.4)
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()

    # Add subtle semi-transparent stripes for a sporty look
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    stripe_count = 12
    stripe_width = PATH_WIDTH / stripe_count
    for i in range(stripe_count):
        if i % 2 == 0:
            glColor4f(1.0, 1.0, 1.0, 0.07)  # Very subtle white stripe
            x1 = -PATH_WIDTH/2 + i * stripe_width
            x2 = x1 + stripe_width
            glBegin(GL_QUADS)
            glVertex3f(x1, 0.1, START_LINE_Z)
            glVertex3f(x2, 0.1, START_LINE_Z)
            glVertex3f(x2, 0.1, FINISH_LINE_Z)
            glVertex3f(x1, 0.1, FINISH_LINE_Z)
            glEnd()
    glDisable(GL_BLEND)

    # Draw start line (white)
    glBegin(GL_QUADS)
    glColor3f(1.0, 1.0, 1.0)  # White color
    glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
    glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
    glEnd()

    # Finish Line 1st
    glBegin(GL_QUADS)
    x_start = -250
    z_start = -900
    for i in range(25):
        if i % 2 == 0:
            glColor3f(1.0, 1.0, 1.0)  # White
        else:
            glColor3f(0.0, 0.0, 0.0)  # Black
        glVertex3f(x_start, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start + 20)
        glVertex3f(x_start, 5, z_start + 20)
        x_start += 20
    glEnd()

    # Finish Line 2nd
    glBegin(GL_QUADS)
    x_start = -250
    z_start = -880
    for i in range(25):
        if i % 2 == 0:
            glColor3f(0.0, 0.0, 0.0) # Black
        else:
            glColor3f(1.0, 1.0, 1.0) # White
        glVertex3f(x_start, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start + 20)
        glVertex3f(x_start, 5, z_start + 20)
        x_start += 20
    glEnd()

    # Draw boundary walls along the path
    wall_height = 80
    # Left wall
    glBegin(GL_QUADS)
    glColor3f(0.7, 0.3, 0.3)  # Reddish color for walls
    glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, START_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()
    # Right wall
    glBegin(GL_QUADS)
    glColor3f(0.7, 0.3, 0.3)  # Reddish color for walls
    glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()
    # End wall (behind finish line)
    glBegin(GL_QUADS)
    glColor3f(0.7, 0.3, 0.3)  # Reddish color for walls
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()

    # Draw trees on both sides of the path
    for tree_pos in left_tree_positions:
        x, z, tree_type, scale, pine_color = tree_pos
        draw_tree(x, z, tree_type, scale, pine_color)
    for tree_pos in right_tree_positions:
        x, z, tree_type, scale, pine_color = tree_pos
        draw_tree(x, z, tree_type, scale, pine_color)

def update_game_state():
    global is_red_light, last_toggle_time, doll_rotation, is_rotating, red_light_duration, green_light_duration
    
    # Don't update game state if game is over or paused
    if not game_active or game_paused:
        return
    
    current_time = time.time()
    
    # AI-POWERED TIMING SYSTEM
    if is_red_light and current_time - last_toggle_time > red_light_duration:
        # AI decides to switch to green light
        is_red_light = False
        last_toggle_time = current_time
        is_rotating = True
        green_light_duration = ai_calculate_green_light_duration()
        
    elif not is_red_light and current_time - last_toggle_time > green_light_duration:
        # AI decides to switch to red light
        is_red_light = True
        last_toggle_time = current_time
        is_rotating = True
        red_light_duration = ai_calculate_red_light_duration()

def ai_calculate_red_light_duration():
    """AI that adapts red light timing based on player performance"""
    base_duration = random.uniform(1.0, 3.0)
    
    # AI analyzes player skill and adjusts difficulty
    player_progress = (START_LINE_Z - player_pos[2]) / (START_LINE_Z - FINISH_LINE_Z)
    
    # Make it harder as player progresses
    progress_multiplier = 1.0 - (player_progress * 0.5)
    
    # Analyze player reaction time
    if len(ai_system['reaction_time_history']) > 2:
        avg_reaction = sum(ai_system['reaction_time_history'][-3:]) / 3
        # If player reacts quickly, make red lights shorter
        if avg_reaction < 0.5:
            reaction_multiplier = 0.7  # Shorter red lights for fast players
        else:
            reaction_multiplier = 1.2  # Longer red lights for slow players
    else:
        reaction_multiplier = 1.0
    
    # Adaptive difficulty adjustment
    final_duration = base_duration * progress_multiplier * reaction_multiplier * ai_system['adaptive_difficulty']
    
    # Track AI decision making
    ai_system['prediction_accuracy'] = min(1.0, player_progress + 0.3)
    
    return max(0.8, min(5.0, final_duration))  # Keep within bounds

def ai_calculate_green_light_duration():
    """AI that adapts green light timing strategically"""
    base_duration = random.uniform(2.0, 6.0)
    
    player_progress = (START_LINE_Z - player_pos[2]) / (START_LINE_Z - FINISH_LINE_Z)
    
    # Strategic timing: shorter green lights near finish line
    strategic_multiplier = 1.0 - (player_progress * 0.4)
    
    # Psychological factor: occasionally give very short/long green lights
    if random.random() < 0.2:  # 20% chance of psychological play
        psychological_factor = random.choice([0.5, 1.8])  # Very short or very long
    else:
        psychological_factor = 1.0
    
    final_duration = base_duration * strategic_multiplier * psychological_factor * ai_system['adaptive_difficulty']
    
    return max(1.5, min(8.0, final_duration))
    
def ai_analyze_player_behavior():
    """AI that learns from player behavior patterns"""
    global ai_system
    
    if not is_red_light and player_is_moving:
        # Track when player starts moving after green light
        reaction_time = time.time() - last_toggle_time
        ai_system['reaction_time_history'].append(reaction_time)
        
        # Keep only last 10 reactions
        if len(ai_system['reaction_time_history']) > 10:
            ai_system['reaction_time_history'] = ai_system['reaction_time_history'][-10:]
    
    # Calculate player skill level based on performance
    if len(ai_system['reaction_time_history']) >= 3:
        avg_reaction = sum(ai_system['reaction_time_history']) / len(ai_system['reaction_time_history'])
        ai_system['player_skill_level'] = max(0.1, min(1.0, 1.0 - (avg_reaction / 2.0)))
    
    # Adaptive difficulty adjustment
    if ai_system['player_skill_level'] > 0.7:
        ai_system['adaptive_difficulty'] = min(1.5, ai_system['adaptive_difficulty'] + 0.02)  # Harder
    elif ai_system['player_skill_level'] < 0.3:
        ai_system['adaptive_difficulty'] = max(0.5, ai_system['adaptive_difficulty'] - 0.02)  # Easier

def ai_enhanced_movement_detection():
    """AI-powered movement detection with pattern recognition"""
    global was_moving_during_red, ai_system
    
    if is_red_light and not is_rotating and player_is_moving:
        # AI analyzes movement patterns
        movement_intensity = abs(keys_pressed['w']) + abs(keys_pressed['a']) + abs(keys_pressed['s']) + abs(keys_pressed['d'])
        
        # AI learns to detect subtle movements
        if movement_intensity > 0.1:  # Threshold for detection
            was_moving_during_red = True
            
            # AI tracks detection patterns
            detection_pattern = {
                'time': time.time() - last_toggle_time,
                'intensity': movement_intensity,
                'player_position': player_pos.copy()
            }
            ai_system['success_patterns'].append(detection_pattern)
            
            # AI learning: improve detection accuracy
            ai_system['prediction_accuracy'] = min(1.0, ai_system['prediction_accuracy'] + 0.05)

def ai_predict_player_movement():
    """AI that predicts player's next move"""
    if len(ai_system['success_patterns']) >= 2:
        # Analyze previous movement patterns
        recent_patterns = ai_system['success_patterns'][-2:]
        
        # Simple prediction: if player moved at similar times before, they might do it again
        pattern_times = [p['time'] for p in recent_patterns]
        avg_move_time = sum(pattern_times) / len(pattern_times)
        
        current_red_time = time.time() - last_toggle_time
        
        # Predict if player is likely to move soon
        if abs(current_red_time - avg_move_time) < 0.5:
            return True  # High probability of movement
    
    return False

def ai_enhanced_bullet_trajectory():
    """AI that calculates advanced bullet trajectory with prediction"""
    global bullet_pos
    
    if not player_alive and not bullet_active:
        # Calculate base position (from doll's eye)
        eye_x = DOLL_POSITION[0] + 20 * math.sin(math.radians(doll_rotation))
        eye_y = DOLL_POSITION[1] + DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2 + 5
        eye_z = DOLL_POSITION[2] + DOLL_HEAD_RADIUS * math.cos(math.radians(doll_rotation))
        
        # AI PREDICTION: Estimate where player will be when bullet arrives
        target_x, target_y, target_z = player_pos[0], player_pos[1] + player_height/2, player_pos[2]
        
        # Add prediction based on player movement patterns
        if player_is_moving and len(ai_system['success_patterns']) > 0:
            # Predict movement continuation
            last_movement = ai_system['success_patterns'][-1]
            if last_movement['intensity'] > 0.5:
                # Predict player will continue in same direction
                target_x += random.uniform(-20, 20)  # Small random offset
                target_z -= 10  # Predict forward movement
        
        # AI calculates optimal trajectory
        dir_x = target_x - eye_x
        dir_y = target_y - eye_y
        dir_z = target_z - eye_z
        
        # Normalize with AI precision
        length = math.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
        if length > 0:
            dir_x /= length
            dir_y /= length
            dir_z /= length
        
        # AI adds slight random variation based on difficulty
        variation = (1.0 - ai_system['prediction_accuracy']) * 0.1
        dir_x += random.uniform(-variation, variation)
        dir_y += random.uniform(-variation, variation)
        dir_z += random.uniform(-variation, variation)
        
        # Re-normalize
        length = math.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
        if length > 0:
            dir_x /= length
            dir_y /= length
            dir_z /= length
        
        bullet_pos = [eye_x, eye_y, eye_z, dir_x, dir_y, dir_z]
        return True
    
    return False

def update_doll_rotation():
    global doll_rotation, is_rotating
    
    if is_rotating and not game_paused:
        # Determine target rotation based on light state
        if is_red_light:
            target_rotation = 0
        else:
            target_rotation = 180

        # Calculate rotation step based on elapsed time
        elapsed_time = time.time() - last_toggle_time
        rotation_step = rotation_speed * min(elapsed_time, 0.5)  # Cap to prevent large jumps
        
        # Determine current rotation direction
        if abs(target_rotation - doll_rotation) < rotation_step:
            # We've reached (or nearly reached) the target
            doll_rotation = target_rotation
            is_rotating = False
        else:
            # Calculate shortest angular difference
            angle_diff = (target_rotation - doll_rotation) % 360

            if angle_diff <= 180:
                # Rotate clockwise
                doll_rotation = (doll_rotation + rotation_step) % 360
            else:
                # Rotate counter-clockwise
                doll_rotation = (doll_rotation - rotation_step) % 360

def start_game():
    """Initialize/restart the game"""
    global player_pos, player_alive, player_won, was_moving_during_red
    global is_red_light, last_toggle_time, doll_rotation
    global game_timer, start_time, game_active, countdown_started
    global camera_mode, menu_visible, game_paused, final_score_displayed
    global keys_pressed
    
    # Reset player state
    player_pos = [0, 0, 200]  # Back to start position
    player_alive = True
    player_won = False
    was_moving_during_red = False
    
    # Reset keys pressed
    keys_pressed = {'w': False, 'a': False, 's': False, 'd': False}
    
    # Reset game state
    is_red_light = False  # Start with green light
    last_toggle_time = time.time()
    doll_rotation = 180  # Start with doll facing away
    
    # Reset timer
    game_timer = 60.0  # Reset to 60 seconds
    start_time = time.time()  # Record the start time
    game_active = True
    countdown_started = True
    camera_mode = "third_person"
    
    # Reset menu states
    menu_visible = False
    game_paused = False
    final_score_displayed = False
    
    # # Initialize score system
    # initialize_score_system()

    # Start background music
    play_background_music()
    
    print("Game started! You have 60 seconds to reach the finish line.")

def update_timer():
    """Update the game timer"""
    global game_timer, game_active, player_alive, start_time
    
    # Only update timer if game is active AND player is alive AND player hasn't won yet AND not paused
    if (countdown_started and game_active and player_alive and not player_won and not game_paused and not menu_visible):
        elapsed = time.time() - start_time
        game_timer = max(60.0 - elapsed, 0)  # Calculate remaining time
        
        # Check if time is up
        if game_timer <= 0:
            game_active = False
            player_alive = False
            # Stop music when time runs out
            stop_background_music()
            show_final_scoreboard()  # ADD THIS LINE
            print("Time's up! Game over.")

        elif game_paused or menu_visible:
        # When game is paused or menu is open, adjust the start time so timer doesn't count down
        # This compensates for the time spent in pause/menu
            start_time = time.time() - (60.0 - game_timer)



def display_game_status():
    """Display game status messages"""
    # Display PAUSED message if game is paused
    if game_paused:
        glColor3f(1.0, 0.0, 0.0)  # Red color for pause message
        draw_text(400, 650, "GAME PAUSED - CLICK RESUME TO CONTINUE")
    
    # Display timer
    if countdown_started:
        minutes = int(game_timer) // 60
        seconds = int(game_timer) % 60
        glColor3f(0.1, 0.1, 0.5)  # Vibrant dark blue
        draw_text(10, 710, f"TIME LEFT: {minutes:02d}:{seconds:02d}")
    
    # Show appropriate game over message
    if not player_alive and not game_active:
        if game_timer <= 0:
            glColor3f(0.1, 0.1, 0.5)
            draw_text(400, 700, "GAME OVER! TIME'S UP!")
        else:
            glColor3f(0.1, 0.1, 0.5)
            draw_text(400, 700, "GAME OVER! YOU MOVED DURING RED LIGHT!")
    elif player_won:
        glColor3f(0.1, 0.1, 0.5)
        draw_text(400, 700, "YOU WIN! CONGRATULATIONS!")
    elif not player_alive and game_active:
        # Player is in death animation but game is still active to show the animation
        glColor3f(1.0, 0.0, 0.0)  # Red color for dramatic effect
        draw_text(400, 700, "ELIMINATED! BULLET INCOMING!")

def draw_flat_background():
    """Draw a flat blue sky, 2D clouds, and simple background trees/bushes."""
    # Draw sky (flat blue rectangle)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

    # Sky
    glColor3f(0.529, 0.808, 0.922)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()

    # Clouds (simple ellipses)
    def ellipse(cx, cy, rx, ry):
        glBegin(GL_POLYGON)
        for i in range(32):
            theta = 2.0 * math.pi * i / 32
            x = cx + rx * math.cos(theta)
            y = cy + ry * math.sin(theta)
            glVertex2f(x, y)
        glEnd()

    glColor3f(1, 1, 1)
    ellipse(200, 700, 70, 30)
    ellipse(250, 730, 40, 18)
    ellipse(800, 750, 60, 25)
    ellipse(600, 720, 50, 20)
    ellipse(400, 780, 30, 12)


    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_shapes():
    """Draw the various 3D shapes in the scene"""
    draw_flat_background()  # Draw 2D background first
    draw_environment()

    draw_doll()
    draw_player()
    draw_traffic_light()
    draw_bullet()
    draw_guards()
    draw_score_popups()  # Draw score popups on top

def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement and game controls
    """
    global camera_mode, menu_visible, keys_pressed
    
    # Only allow R and F keys if menu not open AND game not paused
    if (key == b'r' or key == b'R') and not menu_visible and not game_paused:
        restart_game()
        return
    
    if (key == b'f' or key == b'F') and not menu_visible and not game_paused:
        camera_mode = "first_person" if camera_mode == "third_person" else "third_person"
        return
    
def keyboardUpListener(key, x, y):
    """Handle key releases"""
    pass

def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for player movement.
    """
    global keys_pressed
    
    # Handle special key presses - ONLY if game is not paused AND menu is not visible
    if game_paused or menu_visible:
        return
    
    # Map arrow keys to movement
    if key == GLUT_KEY_UP:
        keys_pressed['w'] = True
    elif key == GLUT_KEY_DOWN:
        keys_pressed['s'] = True
    elif key == GLUT_KEY_LEFT:
        keys_pressed['a'] = True
    elif key == GLUT_KEY_RIGHT:
        keys_pressed['d'] = True

def specialKeyUpListener(key, x, y):
    """
    Handles special key releases (arrow keys).
    """
    global keys_pressed
    
    # Handle special key releases
    if key == GLUT_KEY_UP:
        keys_pressed['w'] = False
    elif key == GLUT_KEY_DOWN:
        keys_pressed['s'] = False
    elif key == GLUT_KEY_LEFT:
        keys_pressed['a'] = False
    elif key == GLUT_KEY_RIGHT:
        keys_pressed['d'] = False

def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        # First check if final scoreboard was clicked
        if final_scoreboard['visible'] and handle_scoreboard_click(x, y):
            return
        
        # Then check if settings button was clicked
        if handle_settings_button_click(x, y):
            return
        
        # Then check if menu was clicked
        if handle_menu_click(x, y):
            return

def passiveMouseListener(x, y):
    """Handle mouse movement for hover effects"""
    update_button_hover(x, y)

def idle():
    """
    Updated idle function with proper death animation handling
    """
    # Only update game state if not paused
    if not game_paused and not menu_visible:
        update_game_state()
        update_doll_rotation()
        handle_player_movement()
        check_game_conditions()
        update_timer()
        handle_player_death()
        update_score_system()  # Update score system
        
        # Update death animation and check for completion
        update_death_animation()

    # Update final scoreboard animations
    update_final_scoreboard()
    
    # Ensure the screen updates with the latest changes
    glutPostRedisplay()

    ai_analyze_player_behavior()

def showScreen():
    """
    Display function to render the game scene
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    # If we're in main menu mode (game not active but menu visible), show a simple background
    if not game_active and menu_visible:
        draw_main_menu_background()
    else:
        setupCamera()

    # Draw the environment and game elements (only if game is active OR if we need to show final animations)
    if game_active or final_scoreboard['visible'] or (not player_alive and (player_falling or bullet_active)):
        draw_shapes()

    # Display game info text at a fixed screen position
    glColor3f(0.1, 0.1, 0.5)
    draw_text(10, 770, f"Red Light, Green Light Game")
    
    # Only show movement instructions and game status during active gameplay
    if game_active:
        draw_text(10, 740, f"Use Arrow Keys to move (only during green light!)")
        
        # Display current light state
        if is_red_light:
            glColor3f(0.1, 0.1, 0.5)
            draw_text(400, 770, "RED LIGHT - DON'T MOVE!")
        else:
            glColor3f(0.1, 0.1, 0.5)
            draw_text(400, 770, "GREEN LIGHT - RUN!")

        # Display game status messages
        display_game_status()
    
    # Draw the settings button (always visible except during final scoreboard)
    if not final_scoreboard['visible']:
        draw_settings_button()
    
    # Draw the score display (only during gameplay)
    if game_active:
        draw_score_display()
    
    # Draw score board (appears in center during key moments)
    draw_score_board()
    
    # Draw menu on top of everything
    draw_menu()

    # Draw final scoreboard (on top of everything) - THIS IS CRITICAL
    draw_final_scoreboard()
    
    glutSwapBuffers()

def draw_main_menu_background():
    """Draw a simple background when in main menu mode"""
    # Save current projection matrix
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    
    # Draw a gradient background
    glBegin(GL_QUADS)
    glColor3f(0.1, 0.1, 0.3)  # Dark blue
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glColor3f(0.2, 0.2, 0.4)  # Lighter blue
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    # Draw game title
    glColor3f(1.0, 1.0, 1.0)
    draw_text_2d(350, 600, "RED LIGHT, GREEN LIGHT", font=GLUT_BITMAP_TIMES_ROMAN_24)
    draw_text_2d(420, 550, "SQUID GAME", font=GLUT_BITMAP_HELVETICA_18)
    
    # Draw instructions
    glColor3f(0.8, 0.8, 1.0)
    draw_text_2d(350, 450, "Click the gear icon to start playing!")
    draw_text_2d(380, 420, "Or use the menu to configure settings.")
    
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(fovY, 1.25, 0.1, 2000) # 1.25 is the aspect ratio (1000/800)
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    # Position based on camera mode
    if camera_mode == "third_person" and player_alive:
        # Position camera behind player with offset for better view
        cam_x = player_pos[0]
        cam_y = player_pos[1] + 200  # Above player
        cam_z = player_pos[2] + 300  # Behind player
        
        # Look at a point ahead of the player
        look_x = player_pos[0]
        look_y = player_pos[1] + 50  # Slightly above player eye level
        look_z = player_pos[2] - 200  # Look ahead of player
        
        gluLookAt(cam_x, cam_y, cam_z,  # Camera position
                look_x, look_y, look_z,  # Look-at target
                0, 1, 0)  # Up vector
    elif camera_mode == "first_person" and player_alive:
        # First-person view (from player's eyes)
        cam_x = player_pos[0]
        cam_y = player_pos[1] + player_height - 20  # At player's eye level
        cam_z = player_pos[2]  # At player's position
        
        # Look ahead of player
        look_x = player_pos[0]
        look_y = player_pos[1] + player_height - 20  # Maintain eye level
        look_z = player_pos[2] - 100  # Look ahead
        
        gluLookAt(cam_x, cam_y, cam_z,  # Camera position
                look_x, look_y, look_z,  # Look-at target
                0, 1, 0)  # Up vector

    else:
        # If player is dead or won, use customizable camera position
        x, y, z = camera_pos
        gluLookAt(x, y, z,  # Camera position
                0, 0, FINISH_LINE_Z/2 - 200,  # Look-at target
                0, 1, 0)  # Up vector

def initialize_trees():
    """Generate fixed positions for trees on both sides of the path, with stable color for each tree"""
    global left_tree_positions, right_tree_positions
    
    # Only generate trees if the arrays are empty
    if left_tree_positions and right_tree_positions:
        return
    
    # Clear existing positions
    left_tree_positions = []
    right_tree_positions = []
    
    # Space between START_LINE_Z and FINISH_LINE_Z
    path_length = abs(START_LINE_Z - FINISH_LINE_Z)
    
    # Distance between trees (with some randomness)
    distance = path_length / (NUM_TREES * 0.8)
    
    # Generate tree positions for left side
    for i in range(NUM_TREES):
        z_pos = START_LINE_Z - i * distance - random.uniform(0, distance * 0.5)
        if z_pos < FINISH_LINE_Z:
            break
        x_pos = -PATH_WIDTH/2 - random.uniform(50, 150)
        tree_type = random.choice(TREE_TYPES)
        scale = random.uniform(0.8, 1.5)
        # Assign a stable color for pine trees
        if tree_type == "pine":
            pine_color = (
                0.0 + random.uniform(0, 0.08),
                0.4 + random.uniform(-0.05, 0.08),
                0.0
            )
        else:
            pine_color = None
        left_tree_positions.append((x_pos, z_pos, tree_type, scale, pine_color))
    
    # Generate tree positions for right side
    for i in range(NUM_TREES):
        z_pos = START_LINE_Z - i * distance - random.uniform(0, distance * 0.5)
        if z_pos < FINISH_LINE_Z:
            break
        x_pos = PATH_WIDTH/2 + random.uniform(50, 150)
        tree_type = random.choice(TREE_TYPES)
        scale = random.uniform(0.8, 1.5)
        if tree_type == "pine":
            pine_color = (
                0.0 + random.uniform(0, 0.08),
                0.4 + random.uniform(-0.05, 0.08),
                0.0
            )
        else:
            pine_color = None
        right_tree_positions.append((x_pos, z_pos, tree_type, scale, pine_color))

def draw_tree(x, z, tree_type="pine", scale=1.0, pine_color=None):
    """Draw a more appealing tree at the specified position with the given type and scale"""
    trunk_height = TREE_HEIGHT * 0.4 * scale
    trunk_radius = TREE_TRUNK_RADIUS * scale
    crown_radius = TREE_CROWN_RADIUS * scale
    crown_height = TREE_HEIGHT * 0.6 * scale

    glPushMatrix()
    glTranslatef(x, 0, z)

    # Draw trunk with slight color variation
    if tree_type == "pine":
        glColor3f(0.5, 0.27, 0.07)
    elif tree_type == "oak":
        glColor3f(0.4 + random.uniform(-0.05, 0.05), 0.2, 0.0)
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), trunk_radius, trunk_radius * 0.8, trunk_height, 12, 4)
    glPopMatrix()

    # Draw tree crown with more detail and color variation
    if tree_type == "pine":
        # Use the stable color for all branches
        if pine_color is None:
            pine_color = (0.0, 0.4, 0.0)
        for i in range(4):
            glColor3f(*pine_color)
            glPushMatrix()
            glTranslatef(0, trunk_height + i * crown_height * 0.22, 0)
            glRotatef(-90, 1, 0, 0)
            cone_height = crown_height * (1.0 - i * 0.18)
            cone_radius = crown_radius * (1.0 - i * 0.13)
            glutSolidCone(cone_radius, cone_height, 16, 8)
            glPopMatrix()
    elif tree_type == "oak":
        # Irregular oak crown using multiple cones and cylinders for a non-circular look
        for i in range(3):
            glColor3f(0.1 + random.uniform(0, 0.08), 0.5 + random.uniform(-0.05, 0.08), 0.1)
            glPushMatrix()
            glTranslatef(random.uniform(-crown_radius*0.2, crown_radius*0.2), trunk_height + crown_height * 0.7 + random.uniform(-crown_radius*0.1, crown_radius*0.1), random.uniform(-crown_radius*0.2, crown_radius*0.2))
            glRotatef(random.uniform(-30, 30), 0, 1, 0)
            glScalef(1.0 + random.uniform(-0.2, 0.2), 0.7 + random.uniform(-0.1, 0.1), 1.0 + random.uniform(-0.2, 0.2))
            glutSolidCone(crown_radius * random.uniform(0.7, 1.0), crown_height * random.uniform(0.5, 0.8), 10, 6)
            glPopMatrix()
        for i in range(2):
            glColor3f(0.1 + random.uniform(0, 0.08), 0.5 + random.uniform(-0.05, 0.08), 0.1)
            glPushMatrix()
            glTranslatef(random.uniform(-crown_radius*0.2, crown_radius*0.2), trunk_height + crown_height * 0.7 + random.uniform(-crown_radius*0.1, crown_radius*0.1), random.uniform(-crown_radius*0.2, crown_radius*0.2))
            glRotatef(90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), crown_radius * random.uniform(0.2, 0.4), crown_radius * random.uniform(0.1, 0.3), crown_height * random.uniform(0.3, 0.5), 8, 4)
            glPopMatrix()

    glPopMatrix()

def initialize_clouds():
    """Initialize random positions for clouds"""
    global cloud_positions
    cloud_positions = []
    
    for _ in range(NUM_CLOUDS):
        # Random positions in the sky
        x = random.uniform(-SKY_RADIUS, SKY_RADIUS)
        y = random.uniform(300, 800)  # Height range for clouds
        z = random.uniform(FINISH_LINE_Z - 500, START_LINE_Z + 500)
        size = random.uniform(100, 200)  # Random cloud size
        cloud_positions.append((x, y, z, size))

def draw_sky():
    """Draw the sky dome"""
    glPushMatrix()
    
    # Draw sky dome (hemisphere)
    glColor3f(0.529, 0.808, 0.922)  # Sky blue color
    glPushMatrix()
    glRotatef(90, 1, 0, 0)  # Rotate to make hemisphere face up
    glutSolidSphere(SKY_RADIUS, 32, 32)  # Draw hemisphere
    glPopMatrix()
    
    glPopMatrix()

def draw_cloud(x, y, z, size):
    """Draw a single cloud at the specified position"""
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(1.0, 1.0, 1.0)  # White color for clouds
    
    # Draw multiple spheres to create a fluffy cloud
    num_spheres = 5
    for i in range(num_spheres):
        offset_x = random.uniform(-size/3, size/3)
        offset_y = random.uniform(-size/4, size/4)
        offset_z = random.uniform(-size/3, size/3)
        sphere_size = size * random.uniform(0.4, 0.6)
        
        glPushMatrix()
        glTranslatef(offset_x, offset_y, offset_z)
        glutSolidSphere(sphere_size, 16, 16)
        glPopMatrix()
    
    glPopMatrix()

# Main function to set up OpenGL window and loop
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(1000, 800)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"Red Light, Green Light - Squid Game")  # Create the window

    # Enable depth testing for proper 3D rendering
    glEnable(GL_DEPTH_TEST)
    
    # Initialize the start time
    global last_toggle_time
    last_toggle_time = time.time()
    
    # Initialize tree positions (only once when the game first loads)
    initialize_trees()
    initialize_clouds()  # Initialize cloud positions

    # Pre-load background music
    load_background_music()
    load_sound_effects()
    
    # Start the game
    start_game()

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutKeyboardUpFunc(keyboardUpListener)  # Register key up listener
    glutSpecialFunc(specialKeyListener)
    glutSpecialUpFunc(specialKeyUpListener)  # ADD THIS LINE
    glutMouseFunc(mouseListener)
    glutPassiveMotionFunc(passiveMouseListener)  # Added for hover effects
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop

if __name__ == "__main__":
    main()