from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import math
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
    'score_popups': [],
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
    'game_status': ''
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
settings_button_rect = (20, 20, 40, 40)
score_display_pos = (10, 750)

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
NUM_TREES = 20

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

# Enhanced visual effects
light_intensity = 1.0
light_pulse_direction = 1
particle_systems = []
screen_shake = 0.0
shake_intensity = 0.0

GUARD_POSITIONS = [(DOLL_POSITION[0] - 150, 0, DOLL_POSITION[2] + 50),(DOLL_POSITION[0] + 150, 0, DOLL_POSITION[2] + 50)]

# ===== AI FUNCTIONS =====
def ai_analyze_player_behavior():
    """AI that learns from player behavior patterns"""
    global ai_system
    
    if not is_red_light and player_is_moving:
        reaction_time = time.time() - last_toggle_time
        ai_system['reaction_time_history'].append(reaction_time)
        
        if len(ai_system['reaction_time_history']) > 10:
            ai_system['reaction_time_history'] = ai_system['reaction_time_history'][-10:]
    
    if len(ai_system['reaction_time_history']) >= 3:
        avg_reaction = sum(ai_system['reaction_time_history']) / len(ai_system['reaction_time_history'])
        ai_system['player_skill_level'] = max(0.1, min(1.0, 1.0 - (avg_reaction / 2.0)))
    
    if ai_system['player_skill_level'] > 0.7:
        ai_system['adaptive_difficulty'] = min(1.5, ai_system['adaptive_difficulty'] + 0.02)
    elif ai_system['player_skill_level'] < 0.3:
        ai_system['adaptive_difficulty'] = max(0.5, ai_system['adaptive_difficulty'] - 0.02)

def ai_enhanced_movement_detection():
    """AI-powered movement detection with pattern recognition"""
    global was_moving_during_red, ai_system
    
    if is_red_light and not is_rotating and player_is_moving:
        movement_intensity = abs(keys_pressed['w']) + abs(keys_pressed['a']) + abs(keys_pressed['s']) + abs(keys_pressed['d'])
        
        if movement_intensity > 0.1:
            was_moving_during_red = True
            
            detection_pattern = {
                'time': time.time() - last_toggle_time,
                'intensity': movement_intensity,
                'player_position': player_pos.copy()
            }
            ai_system['success_patterns'].append(detection_pattern)
            
            ai_system['prediction_accuracy'] = min(1.0, ai_system['prediction_accuracy'] + 0.05)

def ai_predict_player_movement():
    """AI that predicts player's next move"""
    if len(ai_system['success_patterns']) >= 2:
        recent_patterns = ai_system['success_patterns'][-2:]
        pattern_times = [p['time'] for p in recent_patterns]
        avg_move_time = sum(pattern_times) / len(pattern_times)
        
        current_red_time = time.time() - last_toggle_time
        
        if abs(current_red_time - avg_move_time) < 0.5:
            return True
    
    return False

def ai_enhanced_bullet_trajectory():
    """AI that calculates advanced bullet trajectory with prediction"""
    global bullet_pos
    
    if not player_alive and not bullet_active:
        eye_x = DOLL_POSITION[0] + 20 * math.sin(math.radians(doll_rotation))
        eye_y = DOLL_POSITION[1] + DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2 + 5
        eye_z = DOLL_POSITION[2] + DOLL_HEAD_RADIUS * math.cos(math.radians(doll_rotation))
        
        target_x, target_y, target_z = player_pos[0], player_pos[1] + player_height/2, player_pos[2]
        
        if player_is_moving and len(ai_system['success_patterns']) > 0:
            last_movement = ai_system['success_patterns'][-1]
            if last_movement['intensity'] > 0.5:
                target_x += random.uniform(-20, 20)
                target_z -= 10
        
        dir_x = target_x - eye_x
        dir_y = target_y - eye_y
        dir_z = target_z - eye_z
        
        length = math.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
        if length > 0:
            dir_x /= length
            dir_y /= length
            dir_z /= length
        
        variation = (1.0 - ai_system['prediction_accuracy']) * 0.1
        dir_x += random.uniform(-variation, variation)
        dir_y += random.uniform(-variation, variation)
        dir_z += random.uniform(-variation, variation)
        
        length = math.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
        if length > 0:
            dir_x /= length
            dir_y /= length
            dir_z /= length
        
        bullet_pos = [eye_x, eye_y, eye_z, dir_x, dir_y, dir_z]
        return True
    
    return False

def ai_calculate_red_light_duration():
    """AI that adapts red light timing based on player performance"""
    base_duration = random.uniform(1.0, 3.0)
    
    player_progress = (START_LINE_Z - player_pos[2]) / (START_LINE_Z - FINISH_LINE_Z)
    progress_multiplier = 1.0 - (player_progress * 0.5)
    
    if len(ai_system['reaction_time_history']) > 2:
        avg_reaction = sum(ai_system['reaction_time_history'][-3:]) / 3
        if avg_reaction < 0.5:
            reaction_multiplier = 0.7
        else:
            reaction_multiplier = 1.2
    else:
        reaction_multiplier = 1.0
    
    final_duration = base_duration * progress_multiplier * reaction_multiplier * ai_system['adaptive_difficulty']
    ai_system['prediction_accuracy'] = min(1.0, player_progress + 0.3)
    
    return max(0.8, min(5.0, final_duration))

def ai_calculate_green_light_duration():
    """AI that adapts green light timing strategically"""
    base_duration = random.uniform(2.0, 6.0)
    
    player_progress = (START_LINE_Z - player_pos[2]) / (START_LINE_Z - FINISH_LINE_Z)
    strategic_multiplier = 1.0 - (player_progress * 0.4)
    
    if random.random() < 0.2:
        psychological_factor = random.choice([0.5, 1.8])
    else:
        psychological_factor = 1.0
    
    final_duration = base_duration * strategic_multiplier * psychological_factor * ai_system['adaptive_difficulty']
    
    return max(1.5, min(8.0, final_duration))

# ===== SCORE SYSTEM FUNCTIONS =====
def initialize_score_system():
    """Initialize or reset the score system"""
    global score_system
    score_system = {
        'current_score': -999,
        'base_distance_points': 0,
        'time_bonus': 0,
        # 'accuracy_bonus': 0,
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

def update_distance_points():
    """Update points based on distance traveled during green light"""
    if not is_red_light and player_is_moving and player_alive:
        distance_traveled = abs(player_pos[2] - START_LINE_Z)
        max_distance = abs(FINISH_LINE_Z - START_LINE_Z)
        progress = distance_traveled / max_distance
        
        points = int(progress * 100)
        
        if points > score_system['base_distance_points']:
            point_gain = points - score_system['base_distance_points']
            score_system['base_distance_points'] = points
            score_system['current_score'] += point_gain
            score_system['last_score_update'] = time.time()
            return True
    return False

def update_time_bonus():
    """Update time-based bonus points"""
    if game_active and player_alive and not player_won:
        time_elapsed = time.time() - start_time
        max_time_bonus = 1000
        new_time_bonus = max(0, int(max_time_bonus - (time_elapsed * 10)))
        
        if new_time_bonus > score_system['time_bonus']:
            bonus_gain = new_time_bonus - score_system['time_bonus']
            score_system['time_bonus'] = new_time_bonus
            add_score(bonus_gain, "Time Bonus")
            return True
    return False


def apply_movement_penalty():
    """Apply penalty for moving during red light"""
    global score_system
    
    if was_moving_during_red and is_red_light and not is_rotating:
        score_system['combo_streak'] = 0
        score_system['combo_multiplier'] = 1.0
        
        penalty = 50
        score_system['current_score'] = max(0, score_system['current_score'] - penalty)
        score_system['penalties'] += penalty
        
        create_score_popup(player_pos[0], player_pos[1] + 100, player_pos[2], 
                          f"-{penalty}", 
                          (1, 0, 0))
        return True
    return False

def add_score(points, reason=""):
    """Add points to the current score with animation and popup"""
    global score_system
    
    multiplied_points = int(points * score_system['combo_multiplier'] * score_system['difficulty_multiplier'])
    
    score_system['current_score'] += multiplied_points
    score_system['last_score_update'] = time.time()
    
    if multiplied_points >= 50:
        show_score_board(2.0)
    
    if multiplied_points > 0:
        color = (0, 1, 0)
        if "Combo" in reason:
            color = (0, 1, 1)
        elif "Perfect" in reason:
            color = (1, 1, 0)
            
        create_score_popup(player_pos[0], player_pos[1] + 100, player_pos[2], 
                          f"+{multiplied_points}", 
                          color)
    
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
        'life': 2.0,
        'age': 0.0,
        'velocity_y': 2.0
    }
    
    score_system['score_popups'].append(popup)

def update_score_popups():
    """Update all active score popups"""
    global score_system
    
    current_time = time.time()
    dt = 0.016
    
    for popup in score_system['score_popups'][:]:
        popup['age'] += dt
        popup['y'] += popup['velocity_y'] * dt
        
        if popup['age'] >= popup['life']:
            score_system['score_popups'].remove(popup)

def draw_score_popups():
    """Draw all active score popups"""
    global score_system
    
    for popup in score_system['score_popups']:
        progress = popup['age'] / popup['life']
        alpha = 1.0 - progress
        
        screen_x = 500 + (popup['x'] * 0.5)
        screen_y = 400 + (popup['y'] * 0.5) - (progress * 100)
        
        glColor4f(popup['color'][0], popup['color'][1], popup['color'][2], alpha)
        draw_text(screen_x - len(popup['text']) * 4, screen_y, popup['text'], 
                 font=GLUT_BITMAP_HELVETICA_18)

def update_score_animation():
    """Update the score display animation"""
    global score_system
    
    if score_system['score_animation_value'] > 0:
        score_system['score_animation_value'] -= 0.1
        if score_system['score_animation_value'] < 0:
            score_system['score_animation_value'] = 0

def calculate_final_score():
    """Calculate the final score with all components"""
    global score_system
    
    base_score = score_system['current_score']
    
    if player_won:
        win_bonus = 1000
        score_system['current_score'] += win_bonus
        
        remaining_time_bonus = int(game_timer * 20)
        score_system['current_score'] += remaining_time_bonus
        
        if score_system['penalties'] == 0:
            perfect_bonus = 500
            score_system['current_score'] += perfect_bonus
            
        # score_system['accuracy_bonus'] = score_system['combo_streak'] * 25
    
    return score_system['current_score']

def update_difficulty_multiplier():
    """Update difficulty multiplier based on game progress"""
    global score_system
    
    if game_active and player_alive:
        distance_traveled = abs(player_pos[2] - START_LINE_Z)
        max_distance = abs(FINISH_LINE_Z - START_LINE_Z)
        progress = distance_traveled / max_distance
        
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
        score_system['score_board_timer'] -= 0.016
        if score_system['score_board_timer'] <= 0:
            score_system['show_score_board'] = False

def draw_score_board():
    """Draw the score board in the center of the screen"""
    if not score_system['show_score_board']:
        return
    
    progress = min(1.0, score_system['score_board_timer'] / 3.0)
    alpha = 1.0 if progress > 0.1 else progress * 10
    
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
    
    board_width = 500
    board_height = 300
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    glColor4f(0.1, 0.1, 0.3, 0.9 * alpha)
    glBegin(GL_QUADS)
    glVertex2f(board_x, board_y)
    glVertex2f(board_x + board_width, board_y)
    glVertex2f(board_x + board_width, board_y + board_height)
    glVertex2f(board_x, board_y + board_height)
    glEnd()
    
    glColor4f(0.5, 0.5, 1.0, 1.0 * alpha)
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(board_x, board_y)
    glVertex2f(board_x + board_width, board_y)
    glVertex2f(board_x + board_width, board_y + board_height)
    glVertex2f(board_x, board_y + board_height)
    glEnd()
    
    glColor4f(1.0, 1.0, 1.0, 1.0 * alpha)
    draw_text_2d(board_x + board_width//2 - 60, board_y + board_height - 50, 
                "SCORE BOARD", font=GLUT_BITMAP_HELVETICA_18)
    
    glColor4f(1.0, 1.0, 0.0, 1.0 * alpha)
    score_text = f"TOTAL: {score_system['current_score']}"
    draw_text_2d(board_x + board_width//2 - 70, board_y + board_height - 100, 
                score_text, font=GLUT_BITMAP_HELVETICA_18)
    
    y_offset = board_y + board_height - 150
    line_height = 25
    
    glColor4f(0.0, 1.0, 0.0, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Distance: {score_system['base_distance_points']}")
    y_offset -= line_height
    
    glColor4f(0.0, 1.0, 1.0, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Time Bonus: {score_system['time_bonus']}")
    y_offset -= line_height
    
    # glColor4f(1.0, 1.0, 0.0, 1.0 * alpha)
    # draw_text_2d(board_x + 30, y_offset, f"Accuracy: {score_system['accuracy_bonus']}")
    # y_offset -= line_height
    
    if score_system['combo_multiplier'] > 1.0:
        glColor4f(1.0, 0.5, 1.0, 1.0 * alpha)
        draw_text_2d(board_x + 30, y_offset, f"Combo: x{score_system['combo_multiplier']:.1f}")
        y_offset -= line_height
    
    if score_system['penalties'] > 0:
        glColor4f(1.0, 0.0, 0.0, 1.0 * alpha)
        draw_text_2d(board_x + 30, y_offset, f"Penalties: -{score_system['penalties']}")
        y_offset -= line_height
    
    glColor4f(0.8, 0.8, 0.8, 1.0 * alpha)
    draw_text_2d(board_x + 30, y_offset, f"Difficulty: x{score_system['difficulty_multiplier']:.1f}")
    
    if score_system['combo_streak'] > 0:
        bar_width = 200
        bar_height = 15
        bar_x = board_x + (board_width - bar_width) // 2
        bar_y = board_y + 50
        
        glColor4f(0.3, 0.3, 0.3, 0.7 * alpha)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width, bar_y)
        glVertex2f(bar_x + bar_width, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
        combo_progress = min(score_system['combo_streak'] / 10.0, 1.0)
        glColor4f(0.0, 1.0, 1.0, 1.0 * alpha)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width * combo_progress, bar_y)
        glVertex2f(bar_x + bar_width * combo_progress, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
        glColor4f(1.0, 1.0, 1.0, 1.0 * alpha)
        glLineWidth(2.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(bar_x, bar_y)
        glVertex2f(bar_x + bar_width, bar_y)
        glVertex2f(bar_x + bar_width, bar_y + bar_height)
        glVertex2f(bar_x, bar_y + bar_height)
        glEnd()
        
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
    
    final_scoreboard['visible'] = True
    final_scoreboard['animation_progress'] = 0.0
    final_scoreboard['display_timer'] = final_scoreboard['display_duration']
    final_scoreboard['slide_in_direction'] = 1
    final_scoreboard['confetti_active'] = player_won
    final_scoreboard['final_score'] = calculate_final_score()
    final_scoreboard['game_status'] = 'VICTORY !' if player_won else 'GAME OVER'

    if player_won:
        play_victory_sound()
    else:
        play_game_over_sound()
    
    game_active = False
    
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
    
    if final_scoreboard['slide_in_direction'] == 1:
        final_scoreboard['display_timer'] -= 0.016
        if final_scoreboard['display_timer'] <= 0:
            hide_final_scoreboard()
    
    if final_scoreboard['confetti_active']:
        for particle in final_scoreboard['particle_effects']:
            particle['y'] -= particle['speed']
            particle['rotation'] += particle['rotation_speed']
            
            if particle['y'] < -50:
                particle['y'] = random.uniform(800, 1200)
                particle['x'] = random.uniform(0, 1000)

def draw_final_scoreboard():
    """Draw the modern animated final scoreboard"""
    if not final_scoreboard['visible'] or final_scoreboard['animation_progress'] <= 0:
        return
    
    progress = final_scoreboard['animation_progress']
    ease_out = 1 - (1 - progress) ** 2
    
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
    
    glColor4f(0.0, 0.0, 0.0, 0.7 * progress)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    board_width = 850
    board_height = 800
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    animated_y = board_y - (1 - ease_out) * 100
    
    draw_modern_panel(board_x, animated_y, board_width, board_height, progress)
    
    status_color = (0.0, 0.8, 0.2, 1.0) if player_won else (0.9, 0.1, 0.1, 1.0)
    draw_status_banner(board_x, animated_y + board_height - 100, board_width, 100, 
                      final_scoreboard['game_status'], status_color, progress)
    
    draw_animated_score(board_x + board_width//2, animated_y + board_height - 200, 
                       score_system['base_distance_points'], progress)
    
    draw_score_breakdown(board_x + 75, animated_y + board_height - 350, board_width - 150, progress)
    
    draw_scoreboard_buttons(board_x + 175, animated_y + 150, board_width - 350, progress)
    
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
    shadow_offset = 8
    glColor4f(0.0, 0.0, 0.0, 0.4 * progress)
    glBegin(GL_QUADS)
    glVertex2f(x + shadow_offset, y - shadow_offset)
    glVertex2f(x + width + shadow_offset, y - shadow_offset)
    glVertex2f(x + width + shadow_offset, y + height - shadow_offset)
    glVertex2f(x + shadow_offset, y + height - shadow_offset)
    glEnd()
    
    glBegin(GL_QUADS)
    glColor4f(0.12, 0.12, 0.22, 0.95 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(0.08, 0.08, 0.16, 0.95 * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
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
    glBegin(GL_QUADS)
    glColor4f(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, color[3] * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(color[0], color[1], color[2], color[3] * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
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
    glColor4f(0.8, 0.8, 1.0, 1.0 * progress)
    draw_text_2d(x + width//2 - 80, y, "SCORE BREAKDOWN", font=GLUT_BITMAP_HELVETICA_18)
    
    y_offset = y - 45
    line_height = 28
    
    distance_bonus = score_system['base_distance_points']
    time_bonus = score_system['time_bonus'] if not player_won else int(game_timer * 20)
    # accuracy_bonus = score_system['combo_streak'] * 25
    penalties = score_system['penalties']
    
    draw_score_line(x, y_offset, "Distance Traveled", distance_bonus, 
                   (0.2, 0.8, 0.2), progress)
    y_offset -= line_height
    
    draw_score_line(x, y_offset, "Time Bonus", time_bonus, 
                   (0.2, 0.7, 0.8), progress)
    y_offset -= line_height
    
    # draw_score_line(x, y_offset, "Accuracy Bonus", accuracy_bonus, 
    #                (0.9, 0.8, 0.2), progress)
    # y_offset -= line_height
    
    if penalties > 0:
        draw_score_line(x, y_offset, "Penalties", -penalties, 
                       (0.9, 0.2, 0.2), progress)
        y_offset -= line_height
    
    if score_system['combo_multiplier'] > 1.0:
        draw_score_line(x, y_offset, f"Combo Multiplier (x{score_system['combo_multiplier']:.1f})", 
                       0, (0.8, 0.4, 0.9), progress, is_multiplier=True)
        y_offset -= line_height
    
    if player_won:
        win_bonus = 1000
        draw_score_line(x, y_offset, "Victory Bonus", win_bonus, 
                       (0.1, 0.9, 0.1), progress)
        y_offset -= line_height
        
        if penalties == 0:
            perfect_bonus = 500
            draw_score_line(x, y_offset, "Perfect Game Bonus", perfect_bonus, 
                           (1.0, 0.84, 0.0), progress)
            y_offset -= line_height
    
    draw_score_line(x, y_offset, f"Difficulty Multiplier (x{score_system['difficulty_multiplier']:.1f})", 
                   0, (0.8, 0.8, 0.8), progress, is_multiplier=True)
    
    glLineWidth(3.0)
    glBegin(GL_LINES)
    glColor4f(0.5, 0.5, 0.8, 0.7 * progress)
    glVertex2f(x, y_offset - 40)
    glVertex2f(x + width, y_offset - 40)
    glEnd()

def draw_scoreboard_buttons(x, y, width, progress):
    """Draw action buttons on the scoreboard"""
    button_height = 50
    button_spacing = 20
    button_width = width
    
    buttons_start_y = y
    
    draw_modern_button(x, buttons_start_y, button_width, button_height, "🔄 PLAY AGAIN", 
                      (0.2, 0.7, 0.2), progress)
    
    draw_modern_button(x, buttons_start_y - button_height - button_spacing, button_width, button_height, 
                      "🏠 MAIN MENU", (0.3, 0.3, 0.7), progress)
    
    draw_modern_button(x, buttons_start_y - 2 * (button_height + button_spacing), button_width, button_height, 
                      "❌ QUIT GAME", (0.7, 0.2, 0.2), progress)

def draw_modern_button(x, y, width, height, text, color, progress):
    """Draw a modern button with hover effect"""
    glBegin(GL_QUADS)
    glColor4f(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, 0.9 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glColor4f(color[0], color[1], color[2], 0.9 * progress)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glColor4f(color[0] * 1.3, color[1] * 1.3, color[2] * 1.3, 1.0 * progress)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()
    
    glColor4f(1.0, 1.0, 1.0, 1.0 * progress)
    text_width = len(text) * 12
    text_x = x + (width - text_width) // 2
    text_y = y + (height - 20) // 2
    
    glRasterPos2f(text_x, text_y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

def draw_animated_score(x, y, score, progress):
    """Draw the animated score display"""
    glColor4f(0.9, 0.9, 1.0, 1.0 * progress)
    draw_text_2d(x - 90, y + 50, "FINAL SCORE", font=GLUT_BITMAP_HELVETICA_18)
    
    scale = 1.0 + (1 - progress) * 0.5
    glColor4f(1.0, 0.9, 0.1, 1.0 * progress)
    score_text = f"{score}"
    text_width = len(score_text) * 30
    draw_text_large(x - text_width // 2, y - 15, score_text, progress)
    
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
    glColor4f(0.9, 0.9, 1.0, 1.0 * progress)
    draw_text_2d(x, y, label, font=GLUT_BITMAP_HELVETICA_18)
    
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
    
    gl_y = 800 - y
    
    board_width = 850
    board_height = 800
    board_x = (1000 - board_width) // 2
    board_y = (800 - board_height) // 2
    
    if not (board_x <= x <= board_x + board_width and 
            board_y <= gl_y <= board_y + board_height):
        return False
    
    button_width = 500
    button_height = 50
    button_spacing = 20
    button_x = board_x + 175
    
    buttons_start_y = board_y + 150
    
    buttons_y = [
        buttons_start_y,
        buttons_start_y - (button_height + button_spacing),
        buttons_start_y - 2 * (button_height + button_spacing)
    ]
    
    for i, button_y in enumerate(buttons_y):
        if (button_x <= x <= button_x + button_width and 
            button_y <= gl_y <= button_y + button_height):
            if i == 0:
                restart_game()
                return True
            elif i == 1:
                global game_active, menu_visible
                game_active = False
                menu_visible = True
                stop_background_music()
                hide_final_scoreboard()
                print("Returning to main menu...")
                return True
            elif i == 2:
                glutLeaveMainLoop()
    
    return False

def update_score_system():
    """Update all score system components"""
    if not game_active or game_paused or menu_visible:
        return
    
    update_distance_points()
    update_time_bonus()
    # check_accuracy_bonus()
    apply_movement_penalty()
    update_score_popups()
    update_score_animation()
    update_difficulty_multiplier()
    update_score_board()

def update_death_animation():
    """Update death animation and handle scoreboard transition"""
    global game_active, final_scoreboard
    
    if not player_alive and (player_falling or bullet_active):
        death_animation_complete = (
            not bullet_active and
            player_falling and
            player_rotation >= 90
        )
        
        if death_animation_complete and not final_scoreboard['visible']:
            game_active = False
            stop_background_music()
            game_active = False
            show_final_scoreboard()

def toggle_menu():
    """Toggle menu visibility without automatically pausing"""
    global menu_visible, keys_pressed, start_time, game_timer
    
    menu_visible = not menu_visible
    
    if menu_visible:
        print("Menu opened")
        keys_pressed['w'] = False
        keys_pressed['a'] = False
        keys_pressed['s'] = False
        keys_pressed['d'] = False
        
        if not game_active:
            print("Main menu displayed")
    else:
        print("Menu closed")
    
    return True

def handle_settings_button_click(x, y):
    """Check if settings button was clicked"""
    btn_x, btn_y, btn_w, btn_h = settings_button_rect
    gl_y = 800 - y
    
    if (btn_x <= x <= btn_x + btn_w and 
        btn_y <= gl_y <= btn_y + btn_h):
        toggle_menu()
        return True
    return False

def draw_menu():
    """Draw the semi-transparent menu overlay"""
    if not menu_visible:
        return
    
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
    
    glColor4f(0.1, 0.1, 0.2, 0.7)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    
    glColor4f(0.2, 0.2, 0.3, 0.9)
    glBegin(GL_QUADS)
    glVertex2f(menu_x, menu_y)
    glVertex2f(menu_x + menu_width, menu_y)
    glVertex2f(menu_x + menu_width, menu_y + menu_height)
    glVertex2f(menu_x, menu_y + menu_height)
    glEnd()
    
    glColor4f(0.1, 0.1, 0.5, 1.0)
    glLineWidth(3.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(menu_x, menu_y)
    glVertex2f(menu_x + menu_width, menu_y)
    glVertex2f(menu_x + menu_width, menu_y + menu_height)
    glVertex2f(menu_x, menu_y + menu_height)
    glEnd()
    
    glColor3f(1.0, 1.0, 1.0)
    draw_text_2d(menu_x + menu_width//2 - 80, menu_y + menu_height - 50, "GAME MENU", font=GLUT_BITMAP_HELVETICA_18)
    
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    draw_button("pause", "Pause Game", button_x, button_start_y)
    draw_button("restart", "🔁 Restart Game", button_x, button_start_y - (button_height + button_spacing))
    draw_button("sound", "Sound Toggle", button_x, button_start_y - 2 * (button_height + button_spacing))
    draw_button("score", "🏆 View Final Score", button_x, button_start_y - 3 * (button_height + button_spacing))
    draw_button("quit", "❌ Quit to Main Menu", button_x, button_start_y - 4 * (button_height + button_spacing))
    
    if final_score_displayed:
        glColor3f(1.0, 1.0, 0.0)
        draw_text_2d(menu_x + menu_width//2 - 60, menu_y + 80, f"Final Score: {final_score}")
        draw_text_2d(menu_x + menu_width//2 - 100, menu_y + 50, "Click anywhere to close")
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_button(button_id, text, x, y):
    """Draw a menu button with hover effect"""
    hover = buttons[button_id]["hover"]
    
    if hover:
        glColor4f(0.3, 0.3, 0.5, 0.9)
    else:
        glColor4f(0.25, 0.25, 0.4, 0.8)
    
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + button_width, y)
    glVertex2f(x + button_width, y + button_height)
    glVertex2f(x, y + button_height)
    glEnd()
    
    if hover:
        glColor4f(0.5, 0.5, 1.0, 1.0)
    else:
        glColor4f(0.4, 0.4, 0.6, 1.0)
    
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + button_width, y)
    glVertex2f(x + button_width, y + button_height)
    glVertex2f(x, y + button_height)
    glEnd()
    
    if button_id == "pause":
        button_text = "▶ Resume Game" if game_paused else "⏸️ Pause Game"
    elif button_id == "sound":
        button_text = "Sound Off" if sound_enabled else "Sound Off"
    elif button_id == "score":
        if final_score_displayed:
            button_text = "🏆 Hide Score"
        else:
            button_text = "🏆 View Score"
    else:
        button_text = text
    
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
    
    gl_y = 800 - y
    
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    if not (menu_x <= x <= menu_x + menu_width and menu_y <= gl_y <= menu_y + menu_height):
        if final_score_displayed:
            final_score_displayed = False
            play_click_sound()
        else:
            menu_visible = False
        return True
    
    if final_score_displayed:
        final_score_displayed = False
        play_click_sound()
        return True
    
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
        game_paused = not game_paused
        menu_visible = game_paused
        
        if game_paused:
            print("Game paused")
            pause_background_music()
            start_time = time.time() - (60.0 - game_timer)
            keys_pressed['w'] = False
            keys_pressed['a'] = False
            keys_pressed['s'] = False
            keys_pressed['d'] = False
        else:
            print("Game resumed")
            if sound_enabled:
                unpause_background_music()
            start_time = time.time() - (60.0 - game_timer)
        menu_visible = False
            
    elif button_id == "restart":
        menu_visible = False
        game_paused = False
        restart_game()
        return True
        
    elif button_id == "sound":
        toggle_sound()
        print(f"Sound {'enabled' if sound_enabled else 'disabled'}")
        menu_visible = False
        return True
        
    elif button_id == "score":
        if not player_alive or player_won:
            final_score = calculate_final_score()
        else:
            final_score = score_system['current_score']
        final_score_displayed = True
        return True
        
    elif button_id == "quit":
        game_active = False
        menu_visible = False
        game_paused = False
        print("Returning to main menu...")
        return True
    
    return True

def play_click_sound():
    """Play a click sound"""
    if sound_enabled:
        print("*click*")
    return True

def calculate_current_score():
    """Calculate current score during gameplay"""
    return score_system['current_score']

def update_button_hover(x, y):
    """Update button hover states based on mouse position"""
    if not menu_visible:
        return
    
    gl_y = 800 - y
    
    menu_x = (1000 - menu_width) // 2
    menu_y = (800 - menu_height) // 2
    button_start_y = menu_y + menu_height - 120
    button_x = menu_x + (menu_width - button_width) // 2
    
    for button in buttons.values():
        button["hover"] = False
    
    if final_score_displayed:
        return
    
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

def draw_settings_button():
    """Draw the clickable settings button in top-left corner"""
    x, y, w, h = settings_button_rect
    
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
    
    glColor4f(0.8, 0.8, 0.8, 0.9)
    draw_circle(x + w//2, y + h//2, w//2)
    
    glColor4f(0.3, 0.3, 0.3, 1.0)
    glLineWidth(2.0)
    draw_circle_outline(x + w//2, y + h//2, w//2)
    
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
    
    draw_circle_outline(cx, cy, radius * 0.5)

def draw_score_display():
    """Draw the animated score display on screen"""
    if not game_active or menu_visible:
        return
        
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
    
    if score_system['score_animation_value'] > 0:
        pulse = abs(math.sin(time.time() * 10)) * score_system['score_animation_value']
        glColor4f(0.2, 0.4, 0.1, 0.7 + pulse * 0.3)
    else:
        glColor4f(0.1, 0.1, 0.2, 0.7)
    
    x, y = score_display_pos
     # Adjust the box to be properly positioned in top-right
    box_width = 180
    box_height = 40
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + 180, y)
    glVertex2f(x + 180, y - 40)
    glVertex2f(x, y - 40)
    glEnd()
    
    if score_system['score_animation_value'] > 0:
        scale = 1.0 + score_system['score_animation_value'] * 0.2
        glColor3f(1.0, 1.0, 0.5)
    else:
        scale = 1.0
        glColor3f(1.0, 1.0, 1.0)
    
    draw_text_2d(x + 10, y - 20, f"SCORE: {score_system['current_score']}")
    
    if score_system['combo_multiplier'] > 1.0:
        glColor3f(0.0, 1.0, 1.0)
        draw_text_2d(x + 10, y - 35, f"COMBO: x{score_system['combo_multiplier']:.1f}")
    
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def load_background_music():
    """Load and play background music"""
    global music_loaded, current_music
    
    try:
        music_path = r"C:\study\4th Year\project\music\song3.mp3"
        
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.5)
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
        pygame.mixer.music.play(-1)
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
        victory_path = r"C:\study\4th Year\project\music\victory_sound.mp3"
        game_over_path = r"C:\study\4th Year\project\music\game_over_sound.mp3"
        
        if os.path.exists(victory_path):
            victory_sound = pygame.mixer.Sound(victory_path)
            print("Victory sound loaded successfully!")
        else:
            print(f"Victory sound not found at: {victory_path}")
            victory_sound = None
        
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
    
    if sound_enabled:
        if game_active and player_alive and not player_won and not game_paused:
            play_background_music()
        elif game_active and game_paused:
            pygame.mixer.music.set_volume(0.5)
        if sound_effects_loaded:
            if victory_sound:
                victory_sound.set_volume(1.0)
            if game_over_sound:
                game_over_sound.set_volume(1.0)
    else:
        stop_background_music()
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
    global keys_pressed, particle_systems, screen_shake, shake_intensity

    try:
        if victory_sound:
            victory_sound.stop()
        if game_over_sound:
            game_over_sound.stop()
    except:
        pass
    
    player_pos = [0, 0, 200]
    player_alive = True
    player_won = False
    was_moving_during_red = False
    player_falling = False
    player_rotation = 0
    bullet_pos = None
    bullet_active = False
    
    keys_pressed = {'w': False, 'a': False, 's': False, 'd': False}
    
    is_red_light = False
    last_toggle_time = time.time()
    doll_rotation = 180
    is_rotating = False
    
    game_timer = 60.0
    start_time = time.time()
    game_active = True
    countdown_started = True
    
    menu_visible = False
    game_paused = False
    final_score_displayed = False
    
    particle_systems = []
    screen_shake = 0.0
    shake_intensity = 0.0
    
    initialize_score_system()

    play_background_music()
    
    print("Game restarted!")

    hide_final_scoreboard()

class Particle:
    def __init__(self, position, velocity, lifetime, color, size):
        self.position = list(position)
        self.velocity = list(velocity)
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.size = size
        
    def update(self):
        self.lifetime -= 1
        for i in range(3):
            self.position[i] += self.velocity[i]
        self.velocity[1] -= 0.1
        
    def is_alive(self):
        return self.lifetime > 0

def create_bullet_trail(position):
    """Create particle trail for bullet"""
    for _ in range(8):
        velocity = [
            random.uniform(-2, 2),
            random.uniform(-2, 2),
            random.uniform(-2, 2)
        ]
        lifetime = random.randint(10, 20)
        color = (1.0, 0.3, 0.1, 0.8)
        particle_systems.append(Particle(position, velocity, lifetime, color, random.uniform(2, 5)))

def create_blood_splash(position):
    """Create blood splash effect when player is hit"""
    for _ in range(15):
        velocity = [
            random.uniform(-8, 8),
            random.uniform(5, 15),
            random.uniform(-8, 8)
        ]
        lifetime = random.randint(20, 40)
        color = (0.8, 0.1, 0.1, 0.9)
        particle_systems.append(Particle(position, velocity, lifetime, color, random.uniform(3, 8)))

def update_particles():
    """Update all particle systems"""
    global particle_systems
    particle_systems = [p for p in particle_systems if p.is_alive()]
    for particle in particle_systems:
        particle.update()

def draw_particles():
    """Draw all particles"""
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDisable(GL_LIGHTING)
    
    for particle in particle_systems:
        alpha = particle.lifetime / particle.max_lifetime
        glPushMatrix()
        glTranslatef(*particle.position)
        glColor4f(*particle.color[:3], alpha)
        gluSphere(gluNewQuadric(), particle.size, 8, 8)
        glPopMatrix()
    
    glEnable(GL_LIGHTING)
    glDisable(GL_BLEND)

def setup_lighting():
    """Setup modern lighting with multiple light sources"""
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
    
    light0_position = [1.0, 1.0, 0.5, 0.0]
    light0_diffuse = [light_intensity * 0.6, light_intensity * 0.6, light_intensity * 0.8, 1.0]
    light0_ambient = [0.4, 0.4, 0.5, 1.0]
    
    glLightfv(GL_LIGHT0, GL_POSITION, light0_position)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light0_diffuse)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light0_ambient)
    
    light1_position = [0.0, 1.0, 0.5, 0.0]
    light1_diffuse = [0.4, 0.4, 0.5, 1.0]
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)

def update_lighting():
    """Update lighting effects for night mode"""
    global light_intensity, light_pulse_direction
    
    if is_red_light:
        light_intensity += light_pulse_direction * 0.01
        if light_intensity >= 1.1:
            light_pulse_direction = -1
        elif light_intensity <= 0.9:
            light_pulse_direction = 1
    else:
        light_intensity = 1.0

def draw_guard(position, mirror=False):
    x, y, z = position
    
    glPushMatrix()
    glTranslatef(x, y, z)
    
    if mirror:
        glScalef(-1, 1, 1)
    
    glColor3f(0.8, 0.1, 0.1)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.5, 0.5, 0.5, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 50.0)
    
    glPushMatrix()
    glTranslatef(0, 60, 0)
    glScalef(50, 120, 40)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.1, 0.1, 0.1)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])
    glPushMatrix()
    glTranslatef(0, 135, 0)
    gluSphere(gluNewQuadric(), 25, 16, 16)
    glPopMatrix()
    
    glColor3f(0.9, 0.0, 0.0)
    glPushMatrix()
    glTranslatef(0, 140, 15)
    glScalef(50, 15, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.05, 0.05, 0.05)
    
    glPushMatrix()
    glTranslatef(-15, 80, 20)
    glRotatef(30, 0, 0, 1)
    glScalef(10, 40, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(15, 80, 20)
    glRotatef(-30, 0, 0, 1)
    glScalef(10, 40, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.05, 0.05, 0.05)
    
    glPushMatrix()
    glTranslatef(-15, 0, 0)
    glScalef(15, 60, 30)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(15, 0, 0)
    glScalef(15, 60, 30)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def draw_guards():
    draw_guard(GUARD_POSITIONS[0], mirror=False)
    draw_guard(GUARD_POSITIONS[1], mirror=True)

def draw_player():
    """Draw the player character with enhanced materials"""
    x, y, z = player_pos
    
    glPushMatrix()
    
    if screen_shake > 0:
        glTranslatef(
            random.uniform(-screen_shake, screen_shake),
            random.uniform(-screen_shake/2, screen_shake/2),
            0
        )
    
    glTranslatef(x, y, z)
    
    if not player_alive and player_falling:
        glRotatef(player_rotation, 1, 0, 0)
    
    if camera_mode == "first_person" and player_alive:
        glColor3f(0.8, 0.6, 0.5)
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])
        glMaterialf(GL_FRONT, GL_SHININESS, 30.0)
        
        glPushMatrix()
        glTranslatef(-20, player_height/2 - 30, -10)
        glRotatef(30, 1, 0, 0)
        glScalef(8, 40, 8)
        glutSolidCube(1.0)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(20, player_height/2 - 30, -10)
        glRotatef(30, 1, 0, 0)
        glScalef(8, 40, 8)
        glutSolidCube(1.0)
        glPopMatrix()
        
        glPopMatrix()
        return
    
    glColor3f(0.118, 0.537, 0.537)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.5, 0.5, 0.5, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 60.0)
    
    glPushMatrix()
    glTranslatef(0, player_height/2 - 10, 0)
    glScalef(player_width, player_height/2, player_depth)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.1, 0.1, 0.1)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.4, 0.4, 0.4, 1.0])
    glPushMatrix()
    glTranslatef(0, player_height - 15, 0)
    gluSphere(gluNewQuadric(), 18, 16, 16)
    glPopMatrix()
    
    glColor3f(0.118, 0.537, 0.537)
    
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glScalef(8, 30, player_depth)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(10, 0, 0)
    glScalef(8, 30, player_depth)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.8, 0.6, 0.5)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])
    
    glPushMatrix()
    glTranslatef(-player_width/2 - 8, player_height/2, 0)
    glScalef(7, 35, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(player_width/2 + 8, player_height/2, 0)
    glScalef(7, 35, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def draw_bullet():
    """Draw the red bullet with enhanced visual effects"""
    if bullet_active and bullet_pos:
        create_bullet_trail([bullet_pos[0], bullet_pos[1], bullet_pos[2]])
        
        glPushMatrix()
        glTranslatef(bullet_pos[0], bullet_pos[1], bullet_pos[2])
        
        glDisable(GL_LIGHTING)
        
        glPushMatrix()
        glColor4f(1.0, 0.3, 0.1, 0.6)
        gluSphere(gluNewQuadric(), bullet_size * 2.0, 16, 16)
        glPopMatrix()
        
        glPushMatrix()
        glColor4f(1.0, 0.5, 0.2, 0.8)
        gluSphere(gluNewQuadric(), bullet_size * 1.5, 16, 16)
        glPopMatrix()
        
        glColor3f(1.0, 0.8, 0.3)
        gluSphere(gluNewQuadric(), bullet_size, 16, 16)
        
        glEnable(GL_LIGHTING)
        glPopMatrix()

def handle_player_movement():
    global player_pos, player_is_moving, was_moving_during_red
    
    player_is_moving = False
    
    if game_paused or menu_visible or not player_alive or player_won:
        if game_paused:
            keys_pressed['w'] = False
            keys_pressed['a'] = False  
            keys_pressed['s'] = False
            keys_pressed['d'] = False
        return
    
    ai_enhanced_movement_detection()
    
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
    
    if moved_this_frame:
        player_is_moving = True
        if is_red_light and not is_rotating:
            was_moving_during_red = True
    
    if player_pos[0] < -PATH_WIDTH/2 + player_width/2:
        player_pos[0] = -PATH_WIDTH/2 + player_width/2
    if player_pos[0] > PATH_WIDTH/2 - player_width/2:
        player_pos[0] = PATH_WIDTH/2 - player_width/2
    
    if player_pos[2] > START_LINE_Z:
        player_pos[2] = START_LINE_Z

def handle_player_death():
    global player_falling, player_rotation, bullet_pos, bullet_active, player_alive, screen_shake, shake_intensity
    
    if not player_alive and not player_falling and not bullet_active:
        player_falling = True
        player_rotation = 0
        shake_intensity = 5.0
        
        ai_enhanced_bullet_trajectory()
        bullet_active = True
    
    if player_falling and player_rotation < 90:
        player_rotation += 8
    
    if bullet_active and bullet_pos:
        bullet_pos[0] += bullet_pos[3] * bullet_speed
        bullet_pos[1] += bullet_pos[4] * bullet_speed
        bullet_pos[2] += bullet_pos[5] * bullet_speed
        
        dist_x = bullet_pos[0] - player_pos[0]
        dist_y = bullet_pos[1] - (player_pos[1] + player_height/2)
        dist_z = bullet_pos[2] - player_pos[2]
        
        distance = math.sqrt(dist_x**2 + dist_y**2 + dist_z**2)
        
        if distance < 30:
            create_blood_splash([player_pos[0], player_pos[1] + player_height/2, player_pos[2]])
            bullet_active = False
        elif distance > 2000:
            bullet_active = False
    
    if shake_intensity > 0:
        screen_shake = random.uniform(0, shake_intensity)
        shake_intensity -= 0.3
        if shake_intensity <= 0:
            screen_shake = 0.0

def check_game_conditions():
    global player_alive, player_won, was_moving_during_red, game_active, player_falling
    
    if was_moving_during_red and is_red_light and not is_rotating and player_alive:
        player_alive = False
        print("Game Over! You moved during red light.")
        
    elif player_pos[2] <= FINISH_LINE_Z + 50 and player_alive and not player_won:
        player_won = True
        game_active = False
        stop_background_music()
        show_final_scoreboard()
        print("You won! You reached the finish line.")
        
    if not is_red_light:
        was_moving_during_red = False

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=(0.9, 0.9, 1.0)):
    glColor3f(*color)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_traffic_light():
    light_x = -150
    light_y = DOLL_HEIGHT + 100
    light_z = DOLL_POSITION[2] + 50
    
    glColor3f(0.4, 0.4, 0.4)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.5, 0.5, 0.5, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 80.0)
    
    glPushMatrix()
    glTranslatef(light_x, light_y/2, light_z)
    glScalef(10, light_y, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.15, 0.15, 0.15)
    glPushMatrix()
    glTranslatef(light_x, light_y + 40, light_z)
    glScalef(30, 80, 20)
    glutSolidCube(1.0)
    glPopMatrix()
    
    if is_red_light:
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 0.0, 0.0)
        glPushMatrix()
        glTranslatef(light_x, light_y + 70, light_z + 10)
        gluSphere(gluNewQuadric(), 15, 16, 16)
        glPopMatrix()
        glEnable(GL_LIGHTING)
    else:
        glColor3f(0.3, 0.0, 0.0)
    
    glPushMatrix()
    glTranslatef(light_x, light_y + 70, light_z + 10)
    gluSphere(gluNewQuadric(), 12, 16, 16)
    glPopMatrix()
    
    if not is_red_light:
        glDisable(GL_LIGHTING)
        glColor3f(0.0, 1.0, 0.0)
        glPushMatrix()
        glTranslatef(light_x, light_y + 10, light_z + 10)
        gluSphere(gluNewQuadric(), 15, 16, 16)
        glPopMatrix()
        glEnable(GL_LIGHTING)
    else:
        glColor3f(0.0, 0.3, 0.0)
    
    glPushMatrix()
    glTranslatef(light_x, light_y + 10, light_z + 10)
    gluSphere(gluNewQuadric(), 12, 16, 16)
    glPopMatrix()

def draw_doll():
    x, y, z = DOLL_POSITION
    
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(doll_rotation, 0, 1, 0)
    
    glColor3f(0.95, 0.4, 0.1)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.8, 0.8, 0.8, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 100.0)
    
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT/2, 0)
    glScalef(DOLL_BODY_WIDTH, DOLL_BODY_HEIGHT, DOLL_BODY_DEPTH)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.98, 0.92, 0.84)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.9, 0.9, 0.9, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 120.0)
    
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2, 0)
    gluSphere(gluNewQuadric(), DOLL_HEAD_RADIUS, 24, 24)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS, 0)
    
    glColor3f(0.2, 0.1, 0.05)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.1, 0.1, 0.1, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 10.0)
    
    glPushMatrix()
    glTranslatef(0, 10, 0)
    glScalef(1.1, 0.3, 1.1)
    gluSphere(gluNewQuadric(), DOLL_HEAD_RADIUS + 5, 16, 16)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, -DOLL_HEAD_RADIUS/2, 0)
    
    glPushMatrix()
    glTranslatef(-DOLL_HEAD_RADIUS - 8, 15, 0)
    glScalef(15, 40, 25)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(DOLL_HEAD_RADIUS + 8, 15, 0)
    glScalef(15, 40, 25)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, -15, -DOLL_HEAD_RADIUS - 10)
    glScalef(DOLL_HEAD_RADIUS * 1.5, 50, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 5, DOLL_HEAD_RADIUS + 5)
    glScalef(DOLL_HEAD_RADIUS * 1.3, 8, 10)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glColor3f(0.15, 0.08, 0.03)
    glPushMatrix()
    glTranslatef(0, 15, DOLL_HEAD_RADIUS + 2)
    glScalef(2, 15, 1)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, DOLL_BODY_HEIGHT + DOLL_HEAD_RADIUS/2, DOLL_HEAD_RADIUS - 5)
    
    if is_red_light and not is_rotating:
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 0.0, 0.0)
    else:
        glColor3f(0, 0, 0)
    
    glPushMatrix()
    glTranslatef(-20, 5, 0)
    gluSphere(gluNewQuadric(), 10, 16, 16)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(20, 5, 0)
    gluSphere(gluNewQuadric(), 10, 16, 16)
    glPopMatrix()
    
    glEnable(GL_LIGHTING)
    glPopMatrix()

    glColor3f(0.9, 0.3, 0.05)
    glPushMatrix()
    glTranslatef(0, 0, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), DOLL_BODY_WIDTH * 0.8, DOLL_BODY_WIDTH * 1.2, DOLL_BODY_HEIGHT/2, 24, 8) 
    glPopMatrix()
    
    glColor3f(0.98, 0.92, 0.84)
    
    glPushMatrix()
    glTranslatef(-DOLL_BODY_WIDTH/2 - 5, DOLL_BODY_HEIGHT - 30, 0)
    glRotatef(25, 0, 0, 1) 
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 15, 12, 60, 16, 8)
    
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 15, 16, 16)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(DOLL_BODY_WIDTH/2 + 5, DOLL_BODY_HEIGHT - 30, 0)
    glRotatef(-25, 0, 0, 1)
    glRotatef(-90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 15, 12, 60, 16, 8)
    
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 15, 16, 16)
    glPopMatrix()
    
    glColor3f(0.6, 0.6, 0.6)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])
    glPushMatrix()
    glTranslatef(0, -5, 0)
    glScalef(DOLL_BODY_WIDTH * 2, 10, DOLL_BODY_WIDTH)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

# def draw_environment():
#     glBegin(GL_QUADS)
#     glColor3f(0.13, 0.55, 0.13)
#     glMaterialfv(GL_FRONT, GL_SPECULAR, [0.1, 0.1, 0.1, 1.0])
#     glMaterialf(GL_FRONT, GL_SHININESS, 10.0)
#     glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
#     glColor3f(0.4, 0.85, 0.4)
#     glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glEnd()

#     glEnable(GL_BLEND)
#     glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
#     stripe_count = 12
#     stripe_width = PATH_WIDTH / stripe_count
#     for i in range(stripe_count):
#         if i % 2 == 0:
#             glColor4f(1.0, 1.0, 1.0, 0.07)
#             x1 = -PATH_WIDTH/2 + i * stripe_width
#             x2 = x1 + stripe_width
#             glBegin(GL_QUADS)
#             glVertex3f(x1, 0.1, START_LINE_Z)
#             glVertex3f(x2, 0.1, START_LINE_Z)
#             glVertex3f(x2, 0.1, FINISH_LINE_Z)
#             glVertex3f(x1, 0.1, FINISH_LINE_Z)
#             glEnd()
#     glDisable(GL_BLEND)

#     glBegin(GL_QUADS)
#     glColor3f(1.0, 1.0, 1.0)
#     glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
#     glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
#     glEnd()

#     glBegin(GL_QUADS)
#     x_start = -250
#     z_start = -900
#     for i in range(25):
#         if i % 2 == 0:
#             glColor3f(1.0, 1.0, 1.0)
#         else:
#             glColor3f(0.0, 0.0, 0.0)
#         glVertex3f(x_start, 5, z_start)
#         glVertex3f(x_start + 20, 5, z_start)
#         glVertex3f(x_start + 20, 5, z_start + 20)
#         glVertex3f(x_start, 5, z_start + 20)
#         x_start += 20
#     glEnd()

#     glBegin(GL_QUADS)
#     x_start = -250
#     z_start = -880
#     for i in range(25):
#         if i % 2 == 0:
#             glColor3f(0.0, 0.0, 0.0)
#         else:
#             glColor3f(1.0, 1.0, 1.0)
#         glVertex3f(x_start, 5, z_start)
#         glVertex3f(x_start + 20, 5, z_start)
#         glVertex3f(x_start + 20, 5, z_start + 20)
#         glVertex3f(x_start, 5, z_start + 20)
#         x_start += 20
#     glEnd()

#     wall_height = 80
#     glBegin(GL_QUADS)
#     glColor3f(0.6, 0.2, 0.2)
#     glMaterialfv(GL_FRONT, GL_SPECULAR, [0.2, 0.2, 0.2, 1.0])
#     glMaterialf(GL_FRONT, GL_SHININESS, 30.0)
#     glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
#     glVertex3f(-PATH_WIDTH/2, wall_height, START_LINE_Z)
#     glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
#     glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glEnd()
    
#     glBegin(GL_QUADS)
#     glColor3f(0.6, 0.2, 0.2)
#     glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, wall_height, START_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glEnd()
    
#     glBegin(GL_QUADS)
#     glColor3f(0.6, 0.2, 0.2)
#     glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
#     glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
#     glEnd()

#     for tree_pos in left_tree_positions:
#         x, z, tree_type, scale, pine_color = tree_pos
#         draw_tree(x, z, tree_type, scale, pine_color)
#     for tree_pos in right_tree_positions:
#         x, z, tree_type, scale, pine_color = tree_pos
#         draw_tree(x, z, tree_type, scale, pine_color)


def draw_environment():
    # Bright green grass with gradient
    glBegin(GL_QUADS)
    glColor3f(0.3, 0.9, 0.3)  # Very bright green
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])  # Brighter specular
    glMaterialf(GL_FRONT, GL_SHININESS, 50.0)  # Higher shininess
    glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
    glColor3f(0.5, 1.0, 0.5)  # Even brighter green at finish
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()

    # Brighter lane stripes
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    stripe_count = 12
    stripe_width = PATH_WIDTH / stripe_count
    for i in range(stripe_count):
        if i % 2 == 0:
            glColor4f(1.0, 1.0, 1.0, 0.15)  # More opaque stripes
            x1 = -PATH_WIDTH/2 + i * stripe_width
            x2 = x1 + stripe_width
            glBegin(GL_QUADS)
            glVertex3f(x1, 0.1, START_LINE_Z)
            glVertex3f(x2, 0.1, START_LINE_Z)
            glVertex3f(x2, 0.1, FINISH_LINE_Z)
            glVertex3f(x1, 0.1, FINISH_LINE_Z)
            glEnd()
    glDisable(GL_BLEND)

    # Bright white start line
    glBegin(GL_QUADS)
    glColor3f(1.0, 1.0, 1.0)
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.8, 0.8, 0.8, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 100.0)
    glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
    glVertex3f(-PATH_WIDTH/2, 0.1, START_LINE_Z - 10)
    glEnd()

    # Bright finish line pattern - higher contrast
    glBegin(GL_QUADS)
    x_start = -250
    z_start = -900
    for i in range(25):
        if i % 2 == 0:
            glColor3f(1.0, 1.0, 1.0)  # Pure white
        else:
            glColor3f(0.9, 0.1, 0.1)  # Bright red instead of black
        glVertex3f(x_start, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start + 20)
        glVertex3f(x_start, 5, z_start + 20)
        x_start += 20
    glEnd()

    glBegin(GL_QUADS)
    x_start = -250
    z_start = -880
    for i in range(25):
        if i % 2 == 0:
            glColor3f(0.9, 0.1, 0.1)  # Bright red
        else:
            glColor3f(1.0, 1.0, 1.0)  # Pure white
        glVertex3f(x_start, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start)
        glVertex3f(x_start + 20, 5, z_start + 20)
        glVertex3f(x_start, 5, z_start + 20)
        x_start += 20
    glEnd()

    # Bright red walls with better lighting
    wall_height = 80
    glBegin(GL_QUADS)
    glColor3f(0.9, 0.3, 0.3)  # Bright red walls
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.5, 0.5, 0.5, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 80.0)
    glVertex3f(-PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, START_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()
    
    glBegin(GL_QUADS)
    glColor3f(0.9, 0.3, 0.3)  # Bright red walls
    glVertex3f(PATH_WIDTH/2, 0, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, START_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()
    
    glBegin(GL_QUADS)
    glColor3f(0.9, 0.3, 0.3)  # Bright red walls
    glVertex3f(-PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glVertex3f(-PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, wall_height, FINISH_LINE_Z)
    glVertex3f(PATH_WIDTH/2, 0, FINISH_LINE_Z)
    glEnd()

    # Draw trees with brighter colors
    for tree_pos in left_tree_positions:
        x, z, tree_type, scale, pine_color = tree_pos
        draw_tree(x, z, tree_type, scale, pine_color)
    for tree_pos in right_tree_positions:
        x, z, tree_type, scale, pine_color = tree_pos
        draw_tree(x, z, tree_type, scale, pine_color)

def update_game_state():
    global is_red_light, last_toggle_time, doll_rotation, is_rotating, red_light_duration, green_light_duration
    
    if not game_active or game_paused:
        return
    
    current_time = time.time()
    
    if is_red_light and current_time - last_toggle_time > red_light_duration:
        is_red_light = False
        last_toggle_time = current_time
        is_rotating = True
        green_light_duration = ai_calculate_green_light_duration()
        
    elif not is_red_light and current_time - last_toggle_time > green_light_duration:
        is_red_light = True
        last_toggle_time = current_time
        is_rotating = True
        red_light_duration = ai_calculate_red_light_duration()

def update_doll_rotation():
    global doll_rotation, is_rotating
    
    if is_rotating and not game_paused:
        if is_red_light:
            target_rotation = 0
        else:
            target_rotation = 180

        elapsed_time = time.time() - last_toggle_time
        rotation_step = rotation_speed * min(elapsed_time, 0.5)
        
        if abs(target_rotation - doll_rotation) < rotation_step:
            doll_rotation = target_rotation
            is_rotating = False
        else:
            angle_diff = (target_rotation - doll_rotation) % 360

            if angle_diff <= 180:
                doll_rotation = (doll_rotation + rotation_step) % 360
            else:
                doll_rotation = (doll_rotation - rotation_step) % 360

def start_game():
    global player_pos, player_alive, player_won, was_moving_during_red
    global is_red_light, last_toggle_time, doll_rotation
    global game_timer, start_time, game_active, countdown_started
    global camera_mode, menu_visible, game_paused, final_score_displayed
    global keys_pressed, particle_systems, screen_shake, shake_intensity
    
    player_pos = [0, 0, 200]
    player_alive = True
    player_won = False
    was_moving_during_red = False
    
    keys_pressed = {'w': False, 'a': False, 's': False, 'd': False}
    
    is_red_light = False
    last_toggle_time = time.time()
    doll_rotation = 180
    
    game_timer = 60.0
    start_time = time.time()
    game_active = True
    countdown_started = True
    camera_mode = "third_person"
    
    menu_visible = False
    game_paused = False
    final_score_displayed = False
    
    particle_systems = []
    screen_shake = 0.0
    shake_intensity = 0.0
    
    initialize_score_system()

    play_background_music()
    
    print("Game started! You have 60 seconds to reach the finish line.")

def update_timer():
    global game_timer, game_active, player_alive, start_time
    
    if (countdown_started and game_active and player_alive and not player_won and not game_paused and not menu_visible):
        elapsed = time.time() - start_time
        game_timer = max(60.0 - elapsed, 0)
        
        if game_timer <= 0:
            game_active = False
            player_alive = False
            stop_background_music()
            show_final_scoreboard()
            print("Time's up! Game over.")

        elif game_paused or menu_visible:
            start_time = time.time() - (60.0 - game_timer)

def display_game_status():
    if game_paused:
        draw_text(400, 650, "GAME PAUSED - CLICK RESUME TO CONTINUE", color=(1.0, 0.3, 0.3))
    
    if countdown_started:
        minutes = int(game_timer) // 60
        seconds = int(game_timer) % 60
        
        if game_timer < 10:
            color = (1.0, 0.3, 0.3)
        elif game_timer < 30:
            color = (1.0, 0.8, 0.3)
        else:
            color = (0.3, 0.8, 1.0)
            
        draw_text(10, 710, f"TIME LEFT: {minutes:02d}:{seconds:02d}", color=color)
    
    if not player_alive and not game_active:
        if game_timer <= 0:
            draw_text(400, 700, "GAME OVER! TIME'S UP!", color=(1.0, 0.2, 0.2))
        else:
            draw_text(400, 700, "GAME OVER! YOU MOVED DURING RED LIGHT!", color=(1.0, 0.2, 0.2))
    elif player_won:
        draw_text(400, 700, "YOU WIN! CONGRATULATIONS!", color=(0.2, 1.0, 0.2))
    elif not player_alive and game_active:
        draw_text(400, 700, "ELIMINATED! BULLET INCOMING!", color=(1.0, 0.0, 0.0))

def draw_modern_background():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)

    glBegin(GL_QUADS)
    glColor3f(0.2, 0.25, 0.4)
    glVertex2f(0, 800)
    glVertex2f(1000, 800)
    glColor3f(0.1, 0.15, 0.25)
    glVertex2f(1000, 0)
    glVertex2f(0, 0)
    glEnd()

    glColor3f(1.0, 1.0, 1.0)
    glPointSize(1.5)
    glBegin(GL_POINTS)
    for _ in range(100):
        x = random.uniform(0, 1000)
        y = random.uniform(0, 800)
        glVertex2f(x, y)
    glEnd()

    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_shapes():
    draw_modern_background()
    draw_environment()
    draw_doll()
    draw_player()
    draw_traffic_light()
    draw_bullet()
    draw_guards()
    draw_particles()
    draw_score_popups()

def keyboardListener(key, x, y):
    global camera_mode, menu_visible, keys_pressed
    
    if (key == b'r' or key == b'R') and not menu_visible and not game_paused:
        restart_game()
        return
    
    if (key == b'f' or key == b'F') and not menu_visible and not game_paused:
        camera_mode = "first_person" if camera_mode == "third_person" else "third_person"
        return
    
    if game_paused or menu_visible :
        return
    
    if key == b'w' or key == b'W':
        keys_pressed['w'] = True
    elif key == b's' or key == b'S':
        keys_pressed['s'] = True
    elif key == b'a' or key == b'A':
        keys_pressed['a'] = True
    elif key == b'd' or key == b'D':
        keys_pressed['d'] = True

def keyboardUpListener(key, x, y):
    global keys_pressed
    
    if key == b'w' or key == b'W':
        keys_pressed['w'] = False
    elif key == b's' or key == b'S':
        keys_pressed['s'] = False
    elif key == b'a' or key == b'A':
        keys_pressed['a'] = False
    elif key == b'd' or key == b'D':
        keys_pressed['d'] = False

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

# Update the score display position and function:
score_display_pos = (770, 760)  # Position for score display in top-right corner


def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if final_scoreboard['visible'] and handle_scoreboard_click(x, y):
            return
        
        if handle_settings_button_click(x, y):
            return
        
        if handle_menu_click(x, y):
            return

def passiveMouseListener(x, y):
    update_button_hover(x, y)

def idle():
    if not game_paused and not menu_visible:
        update_game_state()
        update_doll_rotation()
        handle_player_movement()
        check_game_conditions()
        update_timer()
        handle_player_death()
        update_score_system()
        update_particles()
        update_lighting()
        update_death_animation()

    update_final_scoreboard()
    ai_analyze_player_behavior()
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    if not game_active and menu_visible:
        draw_main_menu_background()
    else:
        setup_lighting()
        setupCamera()

    if game_active or final_scoreboard['visible'] or (not player_alive and (player_falling or bullet_active)):
        draw_shapes()

    draw_text(10, 770, f"Red Light, Green Light Game - NIGHT MODE")
    
    if game_active:
        draw_text(10, 740, f"Use Arrow Keyys to move (only during green light!)")
        
        if is_red_light:
            draw_text(400, 770, "RED LIGHT - DON'T MOVE!", color=(1.0, 0.3, 0.3))
        else:
            draw_text(400, 770, "GREEN LIGHT - RUN!", color=(0.3, 1.0, 0.3))

        display_game_status()
    
    if not final_scoreboard['visible']:
        draw_settings_button()
    
    if game_active:
        draw_score_display()
    
    draw_score_board()
    draw_menu()
    draw_final_scoreboard()
    
    glutSwapBuffers()

def draw_main_menu_background():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    
    glBegin(GL_QUADS)
    glColor3f(0.1, 0.1, 0.3)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glColor3f(0.2, 0.2, 0.4)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    
    glColor3f(1.0, 1.0, 1.0)
    draw_text_2d(350, 600, "RED LIGHT, GREEN LIGHT", font=GLUT_BITMAP_TIMES_ROMAN_24)
    draw_text_2d(420, 550, "NIGHT MODE", font=GLUT_BITMAP_HELVETICA_18)
    
    glColor3f(0.8, 0.8, 1.0)
    draw_text_2d(350, 450, "Click the gear icon to start playing!")
    draw_text_2d(380, 420, "Or use the menu to configure settings.")
    
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if camera_mode == "third_person" and player_alive:
        cam_x = player_pos[0]
        cam_y = player_pos[1] + 200
        cam_z = player_pos[2] + 300
        
        look_x = player_pos[0]
        look_y = player_pos[1] + 50
        look_z = player_pos[2] - 200
        
        gluLookAt(cam_x, cam_y, cam_z,
                look_x, look_y, look_z,
                0, 1, 0)
    elif camera_mode == "first_person" and player_alive:
        cam_x = player_pos[0]
        cam_y = player_pos[1] + player_height - 20
        cam_z = player_pos[2]
        
        look_x = player_pos[0]
        look_y = player_pos[1] + player_height - 20
        look_z = player_pos[2] - 100
        
        gluLookAt(cam_x, cam_y, cam_z,
                look_x, look_y, look_z,
                0, 1, 0)

    else:
        x, y, z = camera_pos
        gluLookAt(x, y, z,
                0, 0, FINISH_LINE_Z/2 - 200,
                0, 1, 0)

def initialize_trees():
    global left_tree_positions, right_tree_positions
    
    if left_tree_positions and right_tree_positions:
        return
    
    left_tree_positions = []
    right_tree_positions = []
    
    path_length = abs(START_LINE_Z - FINISH_LINE_Z)
    distance = path_length / (NUM_TREES * 0.8)
    
    for i in range(NUM_TREES):
        z_pos = START_LINE_Z - i * distance - random.uniform(0, distance * 0.5)
        if z_pos < FINISH_LINE_Z:
            break
        x_pos = -PATH_WIDTH/2 - random.uniform(50, 150)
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
        left_tree_positions.append((x_pos, z_pos, tree_type, scale, pine_color))
    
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

# def draw_tree(x, z, tree_type="pine", scale=1.0, pine_color=None):
#     trunk_height = TREE_HEIGHT * 0.4 * scale
#     trunk_radius = TREE_TRUNK_RADIUS * scale
#     crown_radius = TREE_CROWN_RADIUS * scale
#     crown_height = TREE_HEIGHT * 0.6 * scale

#     glPushMatrix()
#     glTranslatef(x, 0, z)

#     if tree_type == "pine":
#         glColor3f(0.4, 0.2, 0.1)
#     glMaterialfv(GL_FRONT, GL_SPECULAR, [0.2, 0.2, 0.1, 1.0])
#     glMaterialf(GL_FRONT, GL_SHININESS, 20.0)
    
#     glPushMatrix()
#     glRotatef(-90, 1, 0, 0)
#     gluCylinder(gluNewQuadric(), trunk_radius, trunk_radius * 0.8, trunk_height, 12, 4)
#     glPopMatrix()

#     if tree_type == "pine":
#         if pine_color is None:
#             pine_color = (0.0, 0.4, 0.0)
        
#         glMaterialfv(GL_FRONT, GL_SPECULAR, [0.1, 0.2, 0.1, 1.0])
#         glMaterialf(GL_FRONT, GL_SHININESS, 40.0)
        
#         for i in range(4):
#             glColor3f(*pine_color)
#             glPushMatrix()
#             glTranslatef(0, trunk_height + i * crown_height * 0.22, 0)
#             glRotatef(-90, 1, 0, 0)
#             cone_height = crown_height * (1.0 - i * 0.18)
#             cone_radius = crown_radius * (1.0 - i * 0.13)
#             glutSolidCone(cone_radius, cone_height, 16, 8)
#             glPopMatrix()

#     glPopMatrix()


def draw_tree(x, z, tree_type="pine", scale=1.0, pine_color=None):
    trunk_height = TREE_HEIGHT * 0.4 * scale
    trunk_radius = TREE_TRUNK_RADIUS * scale
    crown_radius = TREE_CROWN_RADIUS * scale
    crown_height = TREE_HEIGHT * 0.6 * scale

    glPushMatrix()
    glTranslatef(x, 0, z)

    if tree_type == "pine":
        glColor3f(0.7, 0.5, 0.3)  # Bright brown trunk
    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.4, 0.4, 0.2, 1.0])  # Brighter specular
    glMaterialf(GL_FRONT, GL_SHININESS, 40.0)  # Higher shininess
    
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), trunk_radius, trunk_radius * 0.8, trunk_height, 12, 4)
    glPopMatrix()

    if tree_type == "pine":
        if pine_color is None:
            pine_color = (0.2, 0.8, 0.2)  # Bright green foliage
        
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.5, 0.3, 1.0])
        glMaterialf(GL_FRONT, GL_SHININESS, 60.0)
        
        for i in range(4):
            glColor3f(*pine_color)
            glPushMatrix()
            glTranslatef(0, trunk_height + i * crown_height * 0.22, 0)
            glRotatef(-90, 1, 0, 0)
            cone_height = crown_height * (1.0 - i * 0.18)
            cone_radius = crown_radius * (1.0 - i * 0.13)
            glutSolidCone(cone_radius, cone_height, 16, 8)
            glPopMatrix()

    glPopMatrix()

    

def initialize_clouds():
    global cloud_positions
    cloud_positions = []
    
    for _ in range(NUM_CLOUDS):
        x = random.uniform(-SKY_RADIUS, SKY_RADIUS)
        y = random.uniform(300, 800)
        z = random.uniform(FINISH_LINE_Z - 500, START_LINE_Z + 500)
        size = random.uniform(100, 200)
        cloud_positions.append((x, y, z, size))

def draw_sky():
    glPushMatrix()
    
    glColor3f(0.529, 0.808, 0.922)
    glPushMatrix()
    glRotatef(90, 1, 0, 0)
    glutSolidSphere(SKY_RADIUS, 32, 32)
    glPopMatrix()
    
    glPopMatrix()

def draw_cloud(x, y, z, size):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(1.0, 1.0, 1.0)
    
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

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Red Light, Green Light - Night Mode")

    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)
    glEnable(GL_NORMALIZE)
    
    global last_toggle_time
    last_toggle_time = time.time()
    
    initialize_trees()
    initialize_clouds()

    load_background_music()
    load_sound_effects()
    
    start_game()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutKeyboardUpFunc(keyboardUpListener)
    glutSpecialFunc(specialKeyListener)
    glutSpecialUpFunc(specialKeyUpListener) 
    glutMouseFunc(mouseListener)
    glutPassiveMotionFunc(passiveMouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()





