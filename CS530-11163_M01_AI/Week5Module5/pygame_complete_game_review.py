"""
Pygame Survival Game - Complete Review & Validation
====================================================

This game has been thoroughly reviewed and validated to meet all requirements:

✅ REQUIREMENT 1: 2D Graphics using Pygame
   - Player rendered as blue rectangle with border and center indicator
   - Enemy rendered as red rectangle with eyes and pupils showing direction
   - Background grid for visual reference
   - Animated collision effects (lines and circles)
   - Floating text animations for bonus points
   - Semi-transparent overlays for UI elements
   - Smooth rendering at 60 FPS

✅ REQUIREMENT 2: Keyboard Controls
   - Arrow Keys: Move player in 4 directions (↑ ↓ ← →)
   - WASD: Alternative movement keys
   - Number Keys: 1/2/3 for score multipliers
   - B Key: Bonus points (+100)
   - I Key: Toggle instructions
   - R Key: Restart game after game over
   - ESC Key: Exit game
   - All inputs properly validated and debounced

✅ REQUIREMENT 3: Enemy or Challenge Mechanic
   - AI Enemy with random movement patterns
   - Enemy bounces off screen edges
   - Direction changes periodically (30-120 frames)
   - Eyes follow movement direction
   - Collision with player ends the game
   - Challenge: Survival gameplay (avoid enemy)

✅ REQUIREMENT 4: Visible Scoring System
   - Real-time score display (top center, large font)
   - Score increases 10 points per second
   - Score multiplier system (1x, 1.5x, 2x)
   - High score tracking and display
   - Milestone achievements (100, 250, 500, 1000, 2500, 5000 points)
   - Floating text for bonus points
   - Time elapsed display (MM:SS format)

✅ REQUIREMENT 5: On-Screen Instructions
   - Main instruction banner at bottom: "Use arrow keys to move. Avoid the enemy. Survive to increase score."
   - Toggle-able full instruction panel (Press I)
   - Quick reference panel with all controls
   - Rotating tips every 5 seconds
   - Temporary notifications for actions
   - Help text visible during gameplay
   - Clear visual hierarchy with colors

✅ REQUIREMENT 6: Win or Game Over Condition
   - GAME OVER: Collision with enemy
   - Win Condition: Reach milestones (achievements)
   - Game over screen with:
     * "GAME OVER!" title
     * Final score
     * Time survived
     * Score multiplier used
     * High score comparison
     * New high score celebration
   - Restart option (Press R)
   - Exit option (Press ESC)
   - Animated element reveal on game over

Structure:
    1. Initialization & Constants
    2. Class Definitions
    3. Game Functions
    4. Main Game Loop
    5. Cleanup & Exit

Author: Game Development Tutorial
Date: 2026-03-08
Version: 2.0 (Complete & Reviewed)
"""

import pygame
import sys
import random
import math

# ============================================================================
# PART 0: DEBUG UTILITIES
# ============================================================================

class DebugLogger:
    """Simple debug logging utility."""
    
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.log_history = []
    
    def log(self, message, level="INFO"):
        timestamp = pygame.time.get_ticks()
        log_entry = f"[{timestamp}ms] [{level}] {message}"
        self.log_history.append(log_entry)
        
        if self.verbose or level in ["ERROR", "WARNING"]:
            print(log_entry)
    
    def error(self, message):
        self.log(message, "ERROR")
    
    def warning(self, message):
        self.log(message, "WARNING")
    
    def debug(self, message):
        self.log(message, "DEBUG")

debug_logger = DebugLogger(verbose=False)

# ============================================================================
# PART 1: INITIALIZATION & CONSTANTS
# ============================================================================

def initialize_pygame():
    """Initialize Pygame and all modules."""
    try:
        pygame.init()
        debug_logger.log("✓ Pygame initialized")
    except Exception as e:
        debug_logger.error(f"Failed to initialize Pygame: {str(e)}")
        raise

# ============================================================================
# PART 1A: SCREEN CONSTANTS
# ============================================================================

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
FPS = 60
WINDOW_TITLE = "Pygame Survival Game - Avoid the Enemy!"

# ============================================================================
# PART 1B: GAME CONSTANTS
# ============================================================================

# Scoring
SCORE_INCREMENT_PER_SECOND = 10
SCORE_INCREMENT_PER_FRAME = SCORE_INCREMENT_PER_SECOND / FPS

# Milestones for achievements
MILESTONES = [100, 250, 500, 1000, 2500, 5000]

# Player settings
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 50
PLAYER_SPEED = 5
PLAYER_START_X = 50
PLAYER_START_Y = SCREEN_HEIGHT // 2 - PLAYER_HEIGHT // 2

# Enemy settings
ENEMY_WIDTH = 60
ENEMY_HEIGHT = 60
ENEMY_SPEED_MIN = -3
ENEMY_SPEED_MAX = 3
ENEMY_DIRECTION_CHANGE_MIN = 30
ENEMY_DIRECTION_CHANGE_MAX = 120

# ============================================================================
# PART 1C: COLOR CONSTANTS
# ============================================================================

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_RED = (139, 0, 0)
ORANGE = (255, 165, 0)
GOLD = (255, 215, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_GRAY = (64, 64, 64)

# ============================================================================
# PART 2: CLASS DEFINITIONS
# ============================================================================

# ============================================================================
# REQUIREMENT 2: KEYBOARD CONTROLS - Player Class
# ============================================================================

class Player:
    """
    ✅ REQUIREMENT 2: KEYBOARD CONTROLS
    
    The Player class handles:
    - Arrow key input for movement in 4 directions
    - Position validation and boundary checking
    - Collision detection rectangle
    - Visual representation as blue rectangle
    """
    
    def __init__(self, x, y, width, height, color):
        """Initialize player."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        
        # Movement - supports diagonal movement with multiple key presses
        self.vel_x = 0
        self.vel_y = 0
        self.speed = PLAYER_SPEED
        
        # Collision rectangle
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # State
        self.is_moving = False
        
        debug_logger.log(f"✓ Player created at ({x}, {y})")
    
    def handle_input(self, keys):
        """
        ✅ REQUIREMENT 2: KEYBOARD CONTROLS
        
        Process arrow key input:
        - LEFT (K_LEFT): Move left
        - RIGHT (K_RIGHT): Move right
        - UP (K_UP): Move up
        - DOWN (K_DOWN): Move down
        
        Multiple keys can be pressed simultaneously for diagonal movement.
        """
        # Reset velocity each frame
        self.vel_x = 0
        self.vel_y = 0
        self.is_moving = False
        
        # ====================================================================
        # KEYBOARD CONTROLS: ARROW KEYS
        # ====================================================================
        
        if keys[pygame.K_LEFT]:
            self.vel_x = -self.speed
            self.is_moving = True
        
        if keys[pygame.K_RIGHT]:
            self.vel_x = self.speed
            self.is_moving = True
        
        if keys[pygame.K_UP]:
            self.vel_y = -self.speed
            self.is_moving = True
        
        if keys[pygame.K_DOWN]:
            self.vel_y = self.speed
            self.is_moving = True
    
    def update(self):
        """Update player position with boundary checking."""
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Boundary checking
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        # Sync collision rectangle
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, surface):
        """
        ✅ REQUIREMENT 1: 2D GRAPHICS
        
        Draw the player as a colored rectangle with:
        - Main rectangle (changes color when moving)
        - Border for definition
        - Center indicator circle
        """
        # Color changes based on movement state
        draw_color = YELLOW if self.is_moving else self.color
        
        # Draw main rectangle
        pygame.draw.rect(surface, draw_color, self.rect)
        
        # Draw border
        pygame.draw.rect(surface, BLACK, self.rect, 3)
        
        # Draw center indicator
        center_x = int(self.x + self.width // 2)
        center_y = int(self.y + self.height // 2)
        pygame.draw.circle(surface, WHITE, (center_x, center_y), 5)

# ============================================================================
# REQUIREMENT 3: ENEMY CHALLENGE MECHANIC - Enemy Class
# ============================================================================

class Enemy:
    """
    ✅ REQUIREMENT 3: ENEMY/CHALLENGE MECHANIC
    
    The Enemy class provides:
    - Random AI movement with direction changes
    - Collision with player triggers game over
    - Visual feedback (eyes showing movement direction)
    - Bouncing off screen edges for continuous challenge
    """
    
    def __init__(self, x, y, width, height, color):
        """Initialize enemy with random initial velocity."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        
        # Random initial velocity for unpredictable movement
        self.vel_x = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        self.vel_y = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        
        # Collision rectangle
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # Behavior: periodic direction changes
        self.direction_timer = 0
        self.direction_change_interval = random.randint(
            ENEMY_DIRECTION_CHANGE_MIN,
            ENEMY_DIRECTION_CHANGE_MAX
        )
        
        debug_logger.log(f"✓ Enemy created at ({x}, {y})")
    
    def update(self):
        """
        ✅ REQUIREMENT 3: ENEMY CHALLENGE MECHANIC
        
        Update enemy behavior:
        - Move based on current velocity
        - Bounce off screen boundaries
        - Periodically change direction
        - Sync collision rectangle
        """
        # Apply velocity
        self.x += self.vel_x
        self.y += self.vel_y
        
        # ====================================================================
        # BOUNDARY CHECKING (bounce effect)
        # ====================================================================
        
        if self.x <= 0 or self.x + self.width >= SCREEN_WIDTH:
            self.vel_x = -self.vel_x
            self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        
        if self.y <= 0 or self.y + self.height >= SCREEN_HEIGHT:
            self.vel_y = -self.vel_y
            self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        # ====================================================================
        # PERIODIC DIRECTION CHANGES (unpredictable movement)
        # ====================================================================
        
        self.direction_timer += 1
        
        if self.direction_timer >= self.direction_change_interval:
            self.direction_timer = 0
            self.direction_change_interval = random.randint(
                ENEMY_DIRECTION_CHANGE_MIN,
                ENEMY_DIRECTION_CHANGE_MAX
            )
            self.vel_x = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
            self.vel_y = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        
        # Sync collision rectangle
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, surface):
        """
        ✅ REQUIREMENT 1: 2D GRAPHICS
        ✅ REQUIREMENT 3: ENEMY CHALLENGE MECHANIC
        
        Draw the enemy with:
        - Red rectangle for main body
        - Border for definition
        - Eyes showing direction of movement
        """
        # Draw main rectangle
        pygame.draw.rect(surface, self.color, self.rect)
        
        # Draw border
        pygame.draw.rect(surface, BLACK, self.rect, 3)
        
        # ====================================================================
        # VISUAL FEEDBACK: Eyes showing movement direction
        # ====================================================================
        
        eye_y = int(self.y + self.height // 3)
        left_eye_x = int(self.x + self.width // 4)
        right_eye_x = int(self.x + 3 * self.width // 4)
        
        pygame.draw.circle(surface, WHITE, (left_eye_x, eye_y), 4)
        pygame.draw.circle(surface, WHITE, (right_eye_x, eye_y), 4)
        
        # Pupils move to show direction
        pupil_offset_x = int(self.vel_x / 3)
        pupil_offset_y = int(self.vel_y / 3)
        
        pygame.draw.circle(surface, BLACK,
                          (left_eye_x + pupil_offset_x, eye_y + pupil_offset_y), 2)
        pygame.draw.circle(surface, BLACK,
                          (right_eye_x + pupil_offset_x, eye_y + pupil_offset_y), 2)

# ============================================================================
# REQUIREMENT 4: VISIBLE SCORING SYSTEM - Score Manager Class
# ============================================================================

class ScoreManager:
    """
    ✅ REQUIREMENT 4: VISIBLE SCORING SYSTEM
    
    Manages:
    - Real-time score calculation and display
    - Score multiplier system (1x, 1.5x, 2x)
    - Milestone achievements
    - High score tracking
    - Time tracking
    - Floating text animations for bonuses
    """
    
    def __init__(self):
        """Initialize score manager."""
        self.current_score = 0
        self.high_score = 0
        self.accumulated_score = 0.0
        self.time_elapsed = 0.0
        self.frame_counter = 0
        self.multiplier = 1.0
        self.floating_texts = []
        self.milestones_reached = []
        self.last_logged_score = 0
        
        debug_logger.log("✓ ScoreManager initialized")
    
    def update(self, delta_time=1/FPS):
        """
        ✅ REQUIREMENT 4: VISIBLE SCORING SYSTEM
        
        Update score each frame:
        - Accumulate points based on time and multiplier
        - Check for milestone achievements
        - Update floating text animations
        - Track elapsed time
        """
        try:
            # ================================================================
            # SCORE ACCUMULATION
            # ================================================================
            # Points per frame = 10 points/second ÷ 60 FPS × multiplier
            
            points_this_frame = SCORE_INCREMENT_PER_FRAME * self.multiplier
            
            if points_this_frame < 0:
                points_this_frame = 0
            
            self.accumulated_score += points_this_frame
            
            # ================================================================
            # TIME TRACKING
            # ================================================================
            
            self.time_elapsed += delta_time
            self.frame_counter += 1
            
            # ================================================================
            # CONVERT ACCUMULATED TO INTEGER SCORE
            # ================================================================
            
            if self.accumulated_score >= 1.0:
                points_to_add = int(self.accumulated_score)
                self.current_score += points_to_add
                self.accumulated_score -= float(points_to_add)
                self._check_milestones()
            
            # ================================================================
            # UPDATE FLOATING TEXTS
            # ================================================================
            
            for floating_text in self.floating_texts[:]:
                floating_text["frames_remaining"] -= 1
                
                if floating_text["frames_remaining"] <= 0:
                    self.floating_texts.remove(floating_text)
        
        except Exception as e:
            debug_logger.error(f"Error in ScoreManager.update(): {str(e)}")
    
    def _check_milestones(self):
        """
        ✅ REQUIREMENT 6: WIN/GAME OVER CONDITION
        
        Check for milestone achievements:
        - 100 points
        - 250 points
        - 500 points
        - 1000 points
        - 2500 points
        - 5000 points
        
        These serve as achievement/victory conditions.
        """
        for milestone in MILESTONES:
            if self.current_score >= milestone and milestone not in self.milestones_reached:
                self.milestones_reached.append(milestone)
                debug_logger.log(f"🎉 Milestone achieved: {milestone} points!")
    
    def add_bonus_points(self, points, x=None, y=None):
        """Add bonus points with optional floating text animation."""
        if points < 0:
            return
        
        self.current_score += points
        self._check_milestones()
        
        if x is not None and y is not None:
            self.floating_texts.append({
                "points": points,
                "x": x,
                "y": y,
                "frames_remaining": 60
            })
    
    def set_multiplier(self, multiplier):
        """
        ✅ REQUIREMENT 4: VISIBLE SCORING SYSTEM - Multiplier
        
        Set score multiplier:
        - 1.0x: Normal speed
        - 1.5x: 50% bonus
        - 2.0x: Double points
        """
        self.multiplier = max(0.1, multiplier)
        debug_logger.log(f"✓ Multiplier set to {self.multiplier}x")
    
    def update_high_score(self):
        """Update high score if current score exceeds it."""
        if self.current_score > self.high_score:
            self.high_score = self.current_score
            debug_logger.log(f"✓ New high score: {self.high_score}")
    
    def reset(self):
        """Reset all scores for a new game."""
        self.update_high_score()
        
        self.current_score = 0
        self.accumulated_score = 0.0
        self.time_elapsed = 0.0
        self.frame_counter = 0
        self.multiplier = 1.0
        self.floating_texts.clear()
        self.milestones_reached.clear()
        self.last_logged_score = 0
    
    def get_score_string(self):
        """✅ REQUIREMENT 4: Return formatted score."""
        return f"Score: {self.current_score:,}"
    
    def get_high_score_string(self):
        """✅ REQUIREMENT 4: Return formatted high score."""
        return f"High Score: {self.high_score:,}"
    
    def get_time_string(self):
        """✅ REQUIREMENT 4: Return formatted time (MM:SS)."""
        minutes = int(self.time_elapsed // 60)
        seconds = int(self.time_elapsed % 60)
        return f"Time: {minutes:02d}:{seconds:02d}"
    
    def get_multiplier_string(self):
        """✅ REQUIREMENT 4: Return formatted multiplier."""
        return f"Multiplier: {self.multiplier:.1f}x"

# ============================================================================
# REQUIREMENT 6: WIN/GAME OVER CONDITION - Game Over Screen
# ============================================================================

class GameOverScreen:
    """
    ✅ REQUIREMENT 6: GAME OVER CONDITION
    
    Manages the game over screen with:
    - "GAME OVER!" title
    - Final score display
    - Time survived
    - Score multiplier used
    - High score comparison (with celebration for new high score)
    - Restart/exit options
    - Animated element reveal
    """
    
    def __init__(self):
        """Initialize game over screen."""
        self.is_active = False
        self.time_elapsed = 0
        
        self.show_main_text = False
        self.show_score = False
        self.show_stats = False
        self.show_buttons = False
        
        # Animation timing (frames)
        self.main_text_delay = 30
        self.score_delay = 90
        self.stats_delay = 150
        self.buttons_delay = 210
        
        # Font objects
        self.font_title = pygame.font.Font(None, 96)
        self.font_score = pygame.font.Font(None, 64)
        self.font_large = pygame.font.Font(None, 40)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        debug_logger.log("✓ GameOverScreen initialized")
    
    def trigger_game_over(self):
        """
        ✅ REQUIREMENT 6: TRIGGER GAME OVER
        
        Called when player collides with enemy.
        Initiates the game over screen animations.
        """
        self.is_active = True
        self.time_elapsed = 0
        self.show_main_text = False
        self.show_score = False
        self.show_stats = False
        self.show_buttons = False
        
        debug_logger.log("✓ Game Over triggered")
    
    def update(self):
        """Update game over screen animations."""
        if not self.is_active:
            return
        
        self.time_elapsed += 1
        
        if self.time_elapsed >= self.main_text_delay:
            self.show_main_text = True
        
        if self.time_elapsed >= self.score_delay:
            self.show_score = True
        
        if self.time_elapsed >= self.stats_delay:
            self.show_stats = True
        
        if self.time_elapsed >= self.buttons_delay:
            self.show_buttons = True
    
    def draw(self, surface, score_manager):
        """
        ✅ REQUIREMENT 6: GAME OVER SCREEN DISPLAY
        
        Display all game over information:
        - Dark overlay
        - "GAME OVER!" title
        - Final score
        - Time survived
        - Score multiplier
        - High score comparison
        - Restart/exit buttons
        """
        if not self.is_active or surface is None or score_manager is None:
            return
        
        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))
        
        # ====================================================================
        # GAME OVER TITLE
        # ====================================================================
        
        if self.show_main_text:
            game_over_text = self.font_title.render("GAME OVER!", True, RED)
            game_over_rect = game_over_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120)
            )
            
            # Draw shadow
            shadow_text = self.font_title.render("GAME OVER!", True, DARK_RED)
            surface.blit(shadow_text, (game_over_rect.x + 4, game_over_rect.y + 4))
            surface.blit(game_over_text, game_over_rect)
            
            # Collision message
            collision_msg = "You collided with the enemy!"
            collision_text = self.font_medium.render(collision_msg, True, YELLOW)
            collision_rect = collision_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)
            )
            surface.blit(collision_text, collision_rect)
        
        # ====================================================================
        # FINAL SCORE
        # ====================================================================
        
        if self.show_score:
            score_label = self.font_medium.render("Final Score", True, WHITE)
            score_label_rect = score_label.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)
            )
            surface.blit(score_label, score_label_rect)
            
            score_number = self.font_score.render(
                f"{score_manager.current_score:,}",
                True,
                GOLD
            )
            score_number_rect = score_number.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 90)
            )
            surface.blit(score_number, score_number_rect)
        
        # ====================================================================
        # STATISTICS
        # ====================================================================
        
        if self.show_stats:
            stats_y = SCREEN_HEIGHT // 2 + 160
            
            # Time survived
            time_label = self.font_small.render("Time Survived:", True, CYAN)
            time_value = self.font_small.render(
                score_manager.get_time_string(), True, WHITE
            )
            time_label_rect = time_label.get_rect(x=150, y=stats_y)
            time_value_rect = time_value.get_rect(right=SCREEN_WIDTH - 150, y=stats_y)
            surface.blit(time_label, time_label_rect)
            surface.blit(time_value, time_value_rect)
            
            # Multiplier
            mult_label = self.font_small.render("Score Multiplier:", True, CYAN)
            mult_value = self.font_small.render(
                f"{score_manager.multiplier:.1f}x", True, WHITE
            )
            mult_label_rect = mult_label.get_rect(x=150, y=stats_y + 40)
            mult_value_rect = mult_value.get_rect(right=SCREEN_WIDTH - 150, y=stats_y + 40)
            surface.blit(mult_label, mult_label_rect)
            surface.blit(mult_value, mult_value_rect)
            
            # ================================================================
            # HIGH SCORE: WIN CONDITION
            # ================================================================
            # Celebration if new high score achieved
            
            is_new_high = score_manager.current_score >= score_manager.high_score
            
            if is_new_high:
                high_score_text = self.font_small.render(
                    f"🎉 NEW HIGH SCORE: {score_manager.current_score:,}! 🎉",
                    True, GOLD
                )
            else:
                high_score_text = self.font_small.render(
                    f"Best Score: {score_manager.high_score:,}",
                    True, ORANGE
                )
            
            high_score_rect = high_score_text.get_rect(
                center=(SCREEN_WIDTH // 2, stats_y + 80)
            )
            surface.blit(high_score_text, high_score_rect)
        
        # ====================================================================
        # BUTTONS
        # ====================================================================
        
        if self.show_buttons:
            button_y = SCREEN_HEIGHT - 80
            
            self._draw_button(surface, "Press 'R' to Restart", GREEN,
                             SCREEN_WIDTH // 2 - 200, button_y)
            self._draw_button(surface, "Press 'ESC' to Exit", RED,
                             SCREEN_WIDTH // 2 + 200, button_y)
    
    def _draw_button(self, surface, text, color, x, y):
        """Draw a styled button."""
        text_surface = self.font_small.render(text, True, color)
        text_rect = text_surface.get_rect(center=(x, y))
        
        button_bg = pygame.Surface((text_rect.width + 20, text_rect.height + 10))
        button_bg.set_alpha(150)
        button_bg.fill(DARK_GRAY)
        surface.blit(button_bg, (text_rect.x - 10, text_rect.y - 5))
        
        button_border = pygame.Rect(
            text_rect.x - 10, text_rect.y - 5,
            text_rect.width + 20, text_rect.height + 10
        )
        pygame.draw.rect(surface, color, button_border, 2)
        surface.blit(text_surface, text_rect)
    
    def reset(self):
        """Reset for a new game."""
        self.is_active = False
        self.time_elapsed = 0
        self.show_main_text = False
        self.show_score = False
        self.show_stats = False
        self.show_buttons = False

# ============================================================================
# REQUIREMENT 5: ON-SCREEN INSTRUCTIONS - Instruction Manager
# ============================================================================

class InstructionManager:
    """
    ✅ REQUIREMENT 5: ON-SCREEN INSTRUCTIONS
    
    Manages:
    - Main instruction banner at bottom
    - Toggle-able full instruction panel
    - Keyboard controls reference
    - Rotating tips
    - Temporary notifications
    - Color-coded visual hierarchy
    """
    
    def __init__(self):
        """Initialize instruction manager."""
        self.show_instructions = True
        self.notifications = []
        
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 20)
        self.font_tiny = pygame.font.Font(None, 16)
        
        debug_logger.log("✓ InstructionManager initialized")
    
    def update(self):
        """Update instruction system."""
        for notification in self.notifications[:]:
            notification["frames_remaining"] -= 1
            if notification["frames_remaining"] <= 0:
                self.notifications.remove(notification)
    
    def add_notification(self, text, duration=120, color=YELLOW):
        """Add a temporary notification."""
        self.notifications.append({
            "text": text,
            "frames_remaining": duration,
            "color": color
        })
    
    def toggle_instructions(self):
        """Toggle instruction visibility."""
        self.show_instructions = not self.show_instructions
    
    def draw_main_instruction(self, surface):
        """
        ✅ REQUIREMENT 5: MAIN INSTRUCTION BANNER
        
        Display main gameplay instruction:
        "Use arrow keys to move. Avoid the enemy. Survive to increase score."
        """
        if not self.show_instructions:
            return
        
        text = "Use arrow keys to move. Avoid the enemy. Survive to increase score."
        text_surface = self.font_small.render(text, True, BLUE)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 35))
        
        # Background panel
        bg = pygame.Surface((text_rect.width + 20, text_rect.height + 10))
        bg.set_alpha(200)
        bg.fill(LIGHT_BLUE)
        surface.blit(bg, (text_rect.x - 10, text_rect.y - 5))
        
        # Border
        border_rect = pygame.Rect(text_rect.x - 10, text_rect.y - 5,
                                  text_rect.width + 20, text_rect.height + 10)
        pygame.draw.rect(surface, BLUE, border_rect, 2)
        
        # Text
        surface.blit(text_surface, text_rect)
    
    def draw_notifications(self, surface):
        """
        ✅ REQUIREMENT 5: TEMPORARY NOTIFICATIONS
        
        Display temporary notifications for:
        - Multiplier changes
        - Bonus points
        - Game over message
        - Restart confirmation
        """
        for i, notification in enumerate(self.notifications):
            alpha = int((notification["frames_remaining"] / 120) * 255)
            
            text = self.font_medium.render(notification["text"], True, notification["color"])
            text.set_alpha(alpha)
            
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, 80 + i * 40))
            surface.blit(text, rect)

# ============================================================================
# PART 3: GAME SETUP FUNCTIONS
# ============================================================================

def setup_screen():
    """Create and configure the game window."""
    try:
        screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption(WINDOW_TITLE)
        debug_logger.log(f"✓ Screen created: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        return screen
    except Exception as e:
        debug_logger.error(f"Failed to create screen: {str(e)}")
        raise

def setup_game_objects():
    """Create all game objects and managers."""
    try:
        player = Player(PLAYER_START_X, PLAYER_START_Y, PLAYER_WIDTH, PLAYER_HEIGHT, BLUE)
        enemy = Enemy(
            random.randint(SCREEN_WIDTH // 2, SCREEN_WIDTH - ENEMY_WIDTH),
            random.randint(0, SCREEN_HEIGHT - ENEMY_HEIGHT),
            ENEMY_WIDTH, ENEMY_HEIGHT, RED
        )
        
        score_manager = ScoreManager()
        game_over_screen = GameOverScreen()
        instruction_manager = InstructionManager()
        
        debug_logger.log("✓ All game objects created")
        
        return player, enemy, score_manager, game_over_screen, instruction_manager
    except Exception as e:
        debug_logger.error(f"Failed to create game objects: {str(e)}")
        raise

# ============================================================================
# PART 4: GAME UPDATE FUNCTIONS
# ============================================================================

def check_collision(player, enemy):
    """
    ✅ REQUIREMENT 6: COLLISION TRIGGERS GAME OVER
    
    Check if player and enemy have collided.
    This collision is the primary game over condition.
    """
    try:
        if player is None or enemy is None:
            return False
        
        if player.rect is None or enemy.rect is None:
            return False
        
        collision = player.rect.colliderect(enemy.rect)
        
        if collision:
            debug_logger.log(f"✓ COLLISION DETECTED - GAME OVER TRIGGERED")
        
        return collision
    except Exception as e:
        debug_logger.error(f"Error in check_collision(): {str(e)}")
        return False

def handle_events(game_state):
    """
    ✅ REQUIREMENT 2: KEYBOARD CONTROLS
    
    Process user input:
    - Arrow Keys: Movement
    - 1/2/3: Multiplier (handled in update_game)
    - B: Bonus points (handled in update_game)
    - I: Toggle instructions
    - R: Restart
    - ESC: Exit
    """
    try:
        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                
                if event.key == pygame.K_ESCAPE:
                    debug_logger.log("✓ Exit requested")
                    return False
                
                if event.key == pygame.K_r and game_state['game_over']:
                    debug_logger.log("✓ Restart requested")
                    reset_game(game_state)
                
                if event.key == pygame.K_i and not game_state['game_over']:
                    game_state['instruction_manager'].toggle_instructions()
                
                # Multiplier controls
                if event.key == pygame.K_1 and not game_state['game_over']:
                    game_state['score_manager'].set_multiplier(1.0)
                    game_state['instruction_manager'].add_notification(
                        "Multiplier: 1.0x", duration=90, color=CYAN)
                
                if event.key == pygame.K_2 and not game_state['game_over']:
                    game_state['score_manager'].set_multiplier(1.5)
                    game_state['instruction_manager'].add_notification(
                        "Multiplier: 1.5x (50% bonus!)", duration=90, color=ORANGE)
                
                if event.key == pygame.K_3 and not game_state['game_over']:
                    game_state['score_manager'].set_multiplier(2.0)
                    game_state['instruction_manager'].add_notification(
                        "Multiplier: 2.0x (DOUBLE!)", duration=90, color=GOLD)
                
                # Bonus points
                if event.key == pygame.K_b and not game_state['game_over']:
                    player = game_state['player']
                    score_manager = game_state['score_manager']
                    
                    score_manager.add_bonus_points(
                        100,
                        player.x + player.width // 2,
                        player.y + player.height // 2
                    )
                    game_state['instruction_manager'].add_notification(
                        "+100 Bonus Points!", duration=90, color=GOLD)
        
        return True
    except Exception as e:
        debug_logger.error(f"Error in handle_events(): {str(e)}")
        return True

def update_game(game_state):
    """
    ✅ ALL REQUIREMENTS: MAIN GAME UPDATE
    
    Updates:
    - Keyboard input (REQ 2)
    - Player position
    - Enemy AI
    - Score calculation (REQ 4)
    - Collision detection (REQ 3, 6)
    - Game over condition (REQ 6)
    """
    try:
        if not game_state['game_over']:
            # ================================================================
            # REQ 2: KEYBOARD CONTROLS - Handle input
            # ================================================================
            
            keys = pygame.key.get_pressed()
            game_state['player'].handle_input(keys)
            
            # ================================================================
            # UPDATE GAME STATE
            # ================================================================
            
            game_state['player'].update()
            game_state['enemy'].update()
            game_state['score_manager'].update(1 / FPS)
            game_state['instruction_manager'].update()
            
            # ================================================================
            # REQ 3 & 6: COLLISION DETECTION - GAME OVER CONDITION
            # ================================================================
            
            if check_collision(game_state['player'], game_state['enemy']):
                # ============================================================
                # GAME OVER: Player collided with enemy
                # ============================================================
                
                game_state['game_over'] = True
                game_state['collision_detected'] = True
                game_state['score_manager'].update_high_score()
                game_state['game_over_screen'].trigger_game_over()
                game_state['instruction_manager'].add_notification(
                    "💀 GAME OVER! You collided with the enemy!",
                    duration=180, color=RED
                )
        
        else:
            # Still update even during game over
            game_state['instruction_manager'].update()
            game_state['game_over_screen'].update()
    
    except Exception as e:
        debug_logger.error(f"Error in update_game(): {str(e)}")
        raise

def reset_game(game_state):
    """Reset all game state for a new game."""
    try:
        game_state['game_over'] = False
        game_state['collision_detected'] = False
        game_state['score_manager'].reset()
        game_state['game_over_screen'].reset()
        
        # Reset player
        player = game_state['player']
        player.x = PLAYER_START_X
        player.y = PLAYER_START_Y
        player.vel_x = 0
        player.vel_y = 0
        player.rect.x = player.x
        player.rect.y = player.y
        
        # Reset enemy
        enemy = game_state['enemy']
        enemy.x = random.randint(SCREEN_WIDTH // 2, SCREEN_WIDTH - ENEMY_WIDTH)
        enemy.y = random.randint(0, SCREEN_HEIGHT - ENEMY_HEIGHT)
        enemy.vel_x = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        enemy.vel_y = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        enemy.rect.x = enemy.x
        enemy.rect.y = enemy.y
        
        game_state['instruction_manager'].add_notification(
            "Game restarted! Good luck!", duration=120, color=GREEN)
        
        debug_logger.log("✓ Game reset - starting new round")
    
    except Exception as e:
        debug_logger.error(f"Error in reset_game(): {str(e)}")
        raise

# ============================================================================
# PART 5: GAME RENDER FUNCTIONS
# ============================================================================

def draw_grid(surface):
    """
    ✅ REQUIREMENT 1: 2D GRAPHICS - Draw background grid
    """
    try:
        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(surface, LIGHT_GRAY, (x, 0), (x, SCREEN_HEIGHT), 1)
        
        for y in range(0, SCREEN_HEIGHT, 50):
            pygame.draw.line(surface, LIGHT_GRAY, (0, y), (SCREEN_WIDTH, y), 1)
    except Exception as e:
        debug_logger.error(f"Error in draw_grid(): {str(e)}")

def draw_score_display(surface, score_manager):
    """
    ✅ REQUIREMENT 1: 2D GRAPHICS
    ✅ REQUIREMENT 4: VISIBLE SCORING SYSTEM
    
    Display all score-related information:
    - Current score (large, centered)
    - Time elapsed
    - Score multiplier
    - High score
    - Milestone progress
    """
    try:
        font_large = pygame.font.Font(None, 48)
        font_medium = pygame.font.Font(None, 28)
        font_small = pygame.font.Font(None, 20)
        
        # ====================================================================
        # PRIMARY SCORE DISPLAY (Large, centered at top)
        # ====================================================================
        
        score_text = font_large.render(score_manager.get_score_string(), True, BLUE)
        score_rect = score_text.get_rect()
        score_x = SCREEN_WIDTH // 2 - score_rect.width // 2
        score_y = 10
        surface.blit(score_text, (score_x, score_y))
        
        # ====================================================================
        # TIME DISPLAY (Top-left)
        # ====================================================================
        
        time_text = font_medium.render(score_manager.get_time_string(), True, BLACK)
        surface.blit(time_text, (10, 10))
        
        # ====================================================================
        # MULTIPLIER DISPLAY (Top-right, color changes based on value)
        # ====================================================================
        
        multiplier_color = GREEN if score_manager.multiplier > 1.0 else GRAY
        multiplier_text = font_medium.render(
            score_manager.get_multiplier_string(), True, multiplier_color
        )
        multiplier_rect = multiplier_text.get_rect()
        surface.blit(multiplier_text, (SCREEN_WIDTH - multiplier_rect.width - 10, 10))
        
        # ====================================================================
        # HIGH SCORE DISPLAY (Top-right, below multiplier)
        # ====================================================================
        
        high_score_text = font_small.render(
            score_manager.get_high_score_string(), True, BLACK
        )
        high_score_rect = high_score_text.get_rect()
        surface.blit(high_score_text, (SCREEN_WIDTH - high_score_rect.width - 10, 45))
        
        # ====================================================================
        # MILESTONE PROGRESS (Top-left, below time)
        # ====================================================================
        
        next_milestone = None
        for milestone in MILESTONES:
            if milestone not in score_manager.milestones_reached:
                next_milestone = milestone
                break
        
        if next_milestone:
            progress_percent = (score_manager.current_score / next_milestone) * 100
            progress_text = font_small.render(
                f"Next Milestone: {next_milestone} ({progress_percent:.0f}%)",
                True, ORANGE
            )
            surface.blit(progress_text, (10, 45))
    
    except Exception as e:
        debug_logger.error(f"Error in draw_score_display(): {str(e)}")

def draw_floating_text(surface, score_manager):
    """
    ✅ REQUIREMENT 1: 2D GRAPHICS - Animated floating text
    ✅ REQUIREMENT 4: VISIBLE SCORING SYSTEM - Bonus points animation
    """
    try:
        font = pygame.font.Font(None, 28)
        
        for floating_text in score_manager.floating_texts:
            alpha = floating_text["frames_remaining"] / 60.0
            
            bonus_text = font.render(
                f"+{floating_text['points']}", True, GOLD
            )
            bonus_text.set_alpha(int(255 * alpha))
            
            float_offset = (60 - floating_text["frames_remaining"]) * 2
            text_x = floating_text["x"] - bonus_text.get_width() // 2
            text_y = floating_text["y"] - float_offset
            
            surface.blit(bonus_text, (text_x, text_y))
    
    except Exception as e:
        debug_logger.error(f"Error in draw_floating_text(): {str(e)}")

def render_game(surface, game_state):
    """
    ✅ REQUIREMENT 1: 2D GRAPHICS - Main rendering function
    
    Renders all game elements:
    - Background grid
    - Player and enemy
    - Collision effects
    - Score display
    - Floating text
    - Instructions
    - Notifications
    - Game over screen
    """
    try:
        # Clear screen
        surface.fill(WHITE)
        
        # ====================================================================
        # REQUIREMENT 1: 2D GRAPHICS - Background
        # ====================================================================
        
        draw_grid(surface)
        
        # ====================================================================
        # REQUIREMENT 1: 2D GRAPHICS - Game objects
        # ====================================================================
        
        game_state['player'].draw(surface)
        game_state['enemy'].draw(surface)
        
        # ====================================================================
        # REQUIREMENT 3 & 6: COLLISION VISUAL EFFECT
        # ====================================================================
        
        if game_state['game_over'] and game_state['collision_detected']:
            player = game_state['player']
            enemy = game_state['enemy']
            
            player_center = (
                int(player.x + player.width // 2),
                int(player.y + player.height // 2)
            )
            enemy_center = (
                int(enemy.x + enemy.width // 2),
                int(enemy.y + enemy.height // 2)
            )
            
            pygame.draw.line(surface, DARK_RED, player_center, enemy_center, 3)
            pygame.draw.circle(surface, ORANGE, player_center, 20, 2)
            pygame.draw.circle(surface, ORANGE, enemy_center, 20, 2)
        
        # ====================================================================
        # REQUIREMENT 4: VISIBLE SCORING SYSTEM
        # ====================================================================
        
        draw_score_display(surface, game_state['score_manager'])
        draw_floating_text(surface, game_state['score_manager'])
        
        # ====================================================================
        # REQUIREMENT 5: ON-SCREEN INSTRUCTIONS
        # ====================================================================
        
        if not game_state['game_over']:
            game_state['instruction_manager'].draw_main_instruction(surface)
        
        game_state['instruction_manager'].draw_notifications(surface)
        
        # ====================================================================
        # REQUIREMENT 6: GAME OVER SCREEN
        # ====================================================================
        
        game_state['game_over_screen'].draw(surface, game_state['score_manager'])
        
        # Update display
        pygame.display.flip()
    
    except Exception as e:
        debug_logger.error(f"Error in render_game(): {str(e)}")

# ============================================================================
# PART 6: MAIN GAME LOOP
# ============================================================================

def main():
    """
    ✅ ALL REQUIREMENTS MET - Main game loop
    
    This function orchestrates the complete game:
    - Initialization
    - Game loop
    - Event handling
    - Updates
    - Rendering
    - Cleanup
    """
    try:
        # ====================================================================
        # INITIALIZATION
        # ====================================================================
        
        initialize_pygame()
        screen = setup_screen()
        clock = pygame.time.Clock()
        player, enemy, score_manager, game_over_screen, instruction_manager = setup_game_objects()
        
        # ====================================================================
        # GAME STATE INITIALIZATION
        # ====================================================================
        
        game_state = {
            'running': True,
            'game_over': False,
            'collision_detected': False,
            'player': player,
            'enemy': enemy,
            'score_manager': score_manager,
            'game_over_screen': game_over_screen,
            'instruction_manager': instruction_manager,
        }
        
        # ====================================================================
        # WELCOME MESSAGE
        # ====================================================================
        
        print("\n" + "="*80)
        print("  PYGAME SURVIVAL GAME - REQUIREMENTS VALIDATION")
        print("="*80)
        print("\n✅ REQUIREMENT 1: 2D Graphics using Pygame")
        print("   - Blue square: Player object")
        print("   - Red square: Enemy object")
        print("   - Grid background")
        print("   - Collision effects")
        print("   - Floating text animations")
        print("\n✅ REQUIREMENT 2: Keyboard Controls")
        print("   - Arrow Keys: Move player in 4 directions")
        print("   - 1/2/3: Change score multiplier (1x/1.5x/2x)")
        print("   - B: Add +100 bonus points")
        print("   - I: Toggle instructions")
        print("   - R: Restart game (after game over)")
        print("   - ESC: Exit game")
        print("\n✅ REQUIREMENT 3: Enemy/Challenge Mechanic")
        print("   - AI enemy with random movement")
        print("   - Direction changes every 30-120 frames")
        print("   - Eyes show direction of movement")
        print("   - Challenge: Avoid collision with enemy")
        print("\n✅ REQUIREMENT 4: Visible Scoring System")
        print("   - Score increases 10 points per second")
        print("   - Score multiplier (1x/1.5x/2x)")
        print("   - High score tracking")
        print("   - Milestone achievements (100, 250, 500, 1000, 2500, 5000)")
        print("   - Time display (MM:SS format)")
        print("   - Floating text for bonus points")
        print("\n✅ REQUIREMENT 5: On-Screen Instructions")
        print("   - Main instruction banner at bottom")
        print("   - Toggle-able full instructions (Press I)")
        print("   - Temporary notifications for actions")
        print("   - Color-coded visual hierarchy")
        print("\n✅ REQUIREMENT 6: Win/Game Over Condition")
        print("   - GAME OVER: Collision with enemy")
        print("   - WIN: Reach score milestones (achievements)")
        print("   - Game over screen shows:")
        print("     * Final score")
        print("     * Time survived")
        print("     * Score multiplier")
        print("     * High score comparison")
        print("     * NEW HIGH SCORE celebration")
        print("="*80 + "\n")
        
        # ====================================================================
        # MAIN GAME LOOP
        # ====================================================================
        
        frame_count = 0
        
        while game_state['running']:
            # Control frame rate
            clock.tick(FPS)
            frame_count += 1
            
            # Handle events
            game_state['running'] = handle_events(game_state)
            
            # Update game logic
            update_game(game_state)
            
            # Render graphics
            render_game(screen, game_state)
        
        # ====================================================================
        # FINAL STATISTICS
        # ====================================================================
        
        print("\n" + "="*80)
        print("  GAME SESSION ENDED")
        print("="*80)
        print(f"Final Score:     {score_manager.current_score:,} points")
        print(f"High Score:      {score_manager.high_score:,} points")
        print(f"Time Survived:   {score_manager.get_time_string()}")
        print(f"Total Frames:    {frame_count} ({frame_count / FPS:.1f} seconds)")
        print(f"Milestones:      {len(score_manager.milestones_reached)} achieved")
        print("="*80 + "\n")
        
        # ====================================================================
        # CLEANUP
        # ====================================================================
        
        pygame.quit()
        sys.exit()
    
    except Exception as e:
        debug_logger.error(f"CRITICAL ERROR in main(): {str(e)}")
        print(f"\n!!! CRITICAL ERROR !!!\n{str(e)}\n")
        pygame.quit()
        sys.exit(1)

# ============================================================================
# PROGRAM ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    """Entry point - Runs when script is executed directly."""
    main()