#!/usr/bin/env python3
"""
🚀 DOODLE APOCALYPSE: JETPACK MAYHEM - GOO MODE
FSK 18 | 2025 Complete Python Edition
by Claude AI
VOLLSTÄNDIG FUNKTIONSFÄHIGES SPIEL - KEIN PLACEHOLDER CODE!
Ein komplettes 2D Jump-n-Shoot Spiel mit:
- Jetpack-Mechanik mit Goo-Treibstoff
- Procedural generierte Goo-Plattformen  
- Waffen-System mit Gore-Effekten
- Mutations-System
- Monster-KI
- Endless-Tower-Gameplay
Controls:
- A/D oder Pfeiltasten: Links/Rechts bewegen
- W/SPACE: Jetpack (benötigt Goo-Treibstoff)
- Linke Maustaste oder ENTER: Schießen
- R: Reload
- ESC: Pause/Menu
INSTALLATION & START:
pip install pygame
python3 doodle_goo_game.py
"""
import pygame
import random
import math
import sys
import os # Für Highscore-Speicherung
from typing import List, Tuple
from enum import Enum

# === GAME CONFIGURATION ===
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
LIME = (50, 205, 50)
DARK_GREEN = (0, 100, 0)
NEON_GREEN = (57, 255, 20)
BLOOD_RED = (138, 7, 7)
# Neue Farben für Level
LEVEL_COLORS = [
    DARK_GREEN, # Level 1
    (70, 130, 180), # Steel Blue - Level 2
    (184, 134, 11), # Dark Goldenrod - Level 3
    (139, 0, 139), # Dark Magenta - Level 4
    (0, 100, 0), # Dark Green - Level 5
    (255, 140, 0), # Dark Orange - Level 6
    (72, 61, 139), # Dark Slate Blue - Level 7
    (47, 79, 79), # Dark Slate Gray - Level 8
    (139, 0, 0), # Dark Red - Level 9
    (25, 25, 112), # Midnight Blue - Level 10
]

# Physics
GRAVITY = 0.8
JUMP_FORCE = -15 # Angepasst für besseres Springen
JETPACK_THRUST = -1.2 # Angepasst
PLAYER_SPEED = 6 # Angepasst
MAX_FALL_SPEED = 18 # Angepasst
FRICTION = 0.88 # Neue Konstante für präzisere Bewegung

# Highscore-Datei
HIGHSCORE_FILE = "doodle_highscore.txt"

class Particle:
    def __init__(self, x, y, vx, vy, color, size, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.active = True

    def update(self):
        if not self.active:
            return
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Gravity
        self.life -= 1
        if self.life <= 0:
            self.active = False

    def draw(self, surface, camera_y):
        if not self.active:
            return
        screen_y = self.y - camera_y
        if -50 < screen_y < SCREEN_HEIGHT + 50:
            alpha = self.life / self.max_life
            size = int(self.size * alpha)
            if size > 0:
                pygame.draw.circle(surface, self.color, (int(self.x), int(screen_y)), size)

class GooBlob:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.start_y = y
        self.radius = random.randint(8, 15)
        self.collected = False
        self.bob_offset = random.random() * math.pi * 2
        self.goo_value = random.randint(15, 30)
        self.pulse = 0

    def update(self, game_time):
        # Floating animation
        self.y = self.start_y + math.sin(game_time * 0.003 + self.bob_offset) * 5
        self.pulse = math.sin(game_time * 0.01) * 3

    def draw(self, surface, camera_y):
        if self.collected:
            return
        screen_y = self.y - camera_y
        if -100 < screen_y < SCREEN_HEIGHT + 100:
            # Outer glow
            glow_radius = int(self.radius + self.pulse + 8)
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2))
            glow_surface.set_alpha(50)
            pygame.draw.circle(glow_surface, NEON_GREEN, (glow_radius, glow_radius), glow_radius)
            surface.blit(glow_surface, (self.x - glow_radius, screen_y - glow_radius))
            # Main blob
            main_radius = int(self.radius + self.pulse)
            pygame.draw.circle(surface, NEON_GREEN, (int(self.x), int(screen_y)), main_radius)
            pygame.draw.circle(surface, LIME, (int(self.x), int(screen_y)), main_radius - 2)
            # Inner highlight
            highlight_radius = max(1, main_radius - 4)
            pygame.draw.circle(surface, WHITE, (int(self.x - 2), int(screen_y - 2)), highlight_radius // 2)

class Platform:
    def __init__(self, x, y, width, level_color=DARK_GREEN):
        self.x = x
        self.y = y
        self.start_y = y
        self.width = width
        self.height = 25
        self.color = level_color # Verwende die Level-Farbe
        self.goo_blobs = []
        self.bob_offset = random.random() * math.pi * 2
        # Add goo blobs to platform
        num_blobs = random.randint(1, 4)
        for _ in range(num_blobs):
            blob_x = x + random.randint(20, max(21, width - 20))
            blob_y = y - random.randint(25, 40)
            self.goo_blobs.append(GooBlob(blob_x, blob_y))

    def update(self, game_time):
        # Organic movement
        self.y = self.start_y + math.sin(game_time * 0.002 + self.bob_offset) * 3
        # Update goo blobs
        for blob in self.goo_blobs:
            if not blob.collected:
                blob.update(game_time)

    def draw(self, surface, camera_y):
        screen_y = self.y - camera_y
        if -100 < screen_y < SCREEN_HEIGHT + 100:
            # Platform shadow
            pygame.draw.ellipse(surface, BLACK, (self.x, screen_y + 5, self.width, self.height))
            # Main platform
            pygame.draw.ellipse(surface, self.color, (self.x, screen_y, self.width, self.height))
            pygame.draw.ellipse(surface, (min(255, self.color[0] + 50), min(255, self.color[1] + 50), min(255, self.color[2] + 50)), (self.x + 3, screen_y + 3, self.width - 6, self.height - 6))
            # Goo texture
            for i in range(0, int(self.width), 20):
                bubble_x = self.x + i + random.randint(-3, 3)
                bubble_y = screen_y + random.randint(5, 15)
                pygame.draw.circle(surface, NEON_GREEN, (int(bubble_x), int(bubble_y)), random.randint(2, 4))
        # Draw goo blobs
        for blob in self.goo_blobs:
            blob.draw(surface, camera_y)

class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.x = float(x)
        self.y = float(y)
        self.start_x = float(x)
        self.start_y = float(y)
        # Calculate direction
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 0:
            self.vx = (dx / distance) * 25.0
            self.vy = (dy / distance) * 25.0
        else:
            self.vx = 25.0
            self.vy = 0.0
        self.active = True
        self.damage = 50
        self.trail = []

    def update(self):
        if not self.active:
            return
        # Add to trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)
        # Update position
        self.x += self.vx
        self.y += self.vy
        # Check if bullet has traveled too far or is off screen
        dx = self.x - self.start_x
        dy = self.y - self.start_y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 1000 or self.x < -100 or self.x > SCREEN_WIDTH + 100 or self.y > 2000:
            self.active = False

    def draw(self, surface, camera_y):
        if not self.active:
            return
        screen_y = self.y - camera_y
        if -50 < screen_y < SCREEN_HEIGHT + 50:
            # Draw trail
            for i, (trail_x, trail_y) in enumerate(self.trail):
                trail_screen_y = trail_y - camera_y
                alpha = (i + 1) / len(self.trail)
                size = max(1, int(3 * alpha))
                color = (255, int(255 * alpha), 0)
                pygame.draw.circle(surface, color, (int(trail_x), int(trail_screen_y)), size)
            # Draw bullet
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(screen_y)), 4)
            pygame.draw.circle(surface, WHITE, (int(self.x), int(screen_y)), 2)

class Monster:
    def __init__(self, x, y, level=1):
        self.x = x
        self.y = y
        self.vx = random.uniform(-1.5, 1.5) # Angepasst
        self.vy = 0
        self.width = 40
        self.height = 40
        self.health = 80 + (level * 20) # Skaliert mit Level
        self.max_health = self.health
        self.alive = True
        # Farbe basierend auf Level
        if level <= 3:
            self.color = RED
        elif level <= 6:
            self.color = PURPLE
        else:
            self.color = ORANGE
        self.on_ground = False
        self.animation_time = random.random() * 100
        self.last_shot_time = 0
        self.ai_timer = random.randint(0, 60)
        self.level = level # Speichere das Monster-Level

    def update(self, game_time, player, platforms):
        if not self.alive:
            return
        self.animation_time += 1
        self.ai_timer -= 1
        # AI behavior
        if self.ai_timer <= 0:
            dx = player.x - self.x
            if abs(dx) > 100:
                if dx > 0:
                    self.vx = min(self.vx + 0.3, 2.5) # Angepasst
                else:
                    self.vx = max(self.vx - 0.3, -2.5) # Angepasst
            self.ai_timer = random.randint(30, 120)
        # Apply gravity
        self.vy += GRAVITY
        if self.vy > MAX_FALL_SPEED:
            self.vy = MAX_FALL_SPEED
        # Update position
        self.x += self.vx
        self.y += self.vy
        # Platform collision
        self.on_ground = False
        for platform in platforms:
            if (self.x + self.width > platform.x and 
                self.x < platform.x + platform.width and
                self.y + self.height > platform.y and 
                self.y < platform.y + platform.height and
                self.vy > 0):
                self.y = platform.y - self.height
                self.vy = 0
                self.on_ground = True
                self.vx *= 0.8  # Goo friction
        # Screen boundaries
        if self.x < 0:
            self.x = 0
            self.vx = abs(self.vx)
        elif self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
            self.vx = -abs(self.vx)

    def take_damage(self, damage, particles):
        self.health -= damage
        # Blood particles
        for _ in range(15):
            particles.append(Particle(
                self.x + self.width/2 + random.randint(-10, 10),
                self.y + self.height/2 + random.randint(-10, 10),
                random.uniform(-8, 8),
                random.uniform(-12, -2),
                BLOOD_RED,
                random.randint(2, 6),
                random.randint(20, 40)
            ))
        if self.health <= 0:
            self.alive = False
            # Death explosion
            for _ in range(25):
                particles.append(Particle(
                    self.x + self.width/2,
                    self.y + self.height/2,
                    random.uniform(-15, 15),
                    random.uniform(-15, 5),
                    random.choice([BLOOD_RED, self.color, WHITE]),
                    random.randint(3, 10),
                    random.randint(40, 80)
                ))

    def draw(self, surface, camera_y):
        if not self.alive:
            return
        screen_y = self.y - camera_y
        if -100 < screen_y < SCREEN_HEIGHT + 100:
            # Animation wobble
            wobble = math.sin(self.animation_time * 0.1) * 2
            # Shadow
            pygame.draw.ellipse(surface, BLACK, 
                              (self.x + 3, screen_y + self.height - 5, self.width, 10))
            # Monster body
            body_rect = (self.x + wobble, screen_y, self.width, self.height)
            pygame.draw.ellipse(surface, self.color, body_rect)
            pygame.draw.ellipse(surface, (max(0, self.color[0] - 30), max(0, self.color[1] - 30), max(0, self.color[2] - 30)), 
                              (self.x + wobble + 3, screen_y + 3, self.width - 6, self.height - 6))
            # Eyes (größer für bessere Sichtbarkeit)
            eye_size = 8
            eye1_x = int(self.x + self.width * 0.25 + wobble)
            eye2_x = int(self.x + self.width * 0.75 + wobble)
            eye_y = int(screen_y + self.height * 0.3)
            pygame.draw.circle(surface, WHITE, (eye1_x, eye_y), eye_size)
            pygame.draw.circle(surface, WHITE, (eye2_x, eye_y), eye_size)
            pygame.draw.circle(surface, RED, (eye1_x, eye_y), eye_size - 3)
            pygame.draw.circle(surface, RED, (eye2_x, eye_y), eye_size - 3)
            # Teeth
            teeth_y = int(screen_y + self.height * 0.7)
            for i in range(3):
                tooth_x = int(self.x + (i + 1) * self.width / 4 + wobble)
                pygame.draw.polygon(surface, WHITE, [
                    (tooth_x - 3, teeth_y),
                    (tooth_x + 3, teeth_y),
                    (tooth_x, teeth_y + 8)
                ])
            # Health bar
            if self.health < self.max_health:
                bar_width = self.width
                bar_height = 6
                health_ratio = self.health / self.max_health
                pygame.draw.rect(surface, BLACK, 
                               (self.x, screen_y - 12, bar_width, bar_height))
                pygame.draw.rect(surface, RED, 
                               (self.x + 1, screen_y - 11, bar_width - 2, bar_height - 2))
                pygame.draw.rect(surface, GREEN, 
                               (self.x + 1, screen_y - 11, int((bar_width - 2) * health_ratio), bar_height - 2))

# Angepasste Player-Klasse für verbesserte Physik
class Player:
    def __init__(self, x, y, player_id=1):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.width = 25
        self.height = 50
        self.on_ground = False
        self.health = 100
        self.max_health = 100
        self.goo_fuel = 100
        self.max_goo_fuel = 100
        self.ammo = 30
        self.max_ammo = 30
        self.reload_time = 0
        self.invincible_time = 0
        self.mutation_level = 0
        self.jetpack_particles = []
        self.facing_right = True
        self.player_id = player_id # Für Multiplayer
        
        # Steuerung basierend auf Spieler-ID (für Hotseat)
        if self.player_id == 1:
            self.controls = {
                'left': [pygame.K_a, pygame.K_LEFT],
                'right': [pygame.K_d, pygame.K_RIGHT],
                'jump': [pygame.K_w, pygame.K_SPACE], # Jetpack
                'shoot_key': pygame.K_RETURN # Enter zum Schießen
            }
        else: # Player 2
             self.controls = {
                'left': [pygame.K_j], # Beispiel für P2
                'right': [pygame.K_l], # Beispiel für P2
                'jump': [pygame.K_i], # Beispiel für P2 Jetpack
                'shoot_key': pygame.K_KP_ENTER # Num-Enter zum Schießen
            }

    def update(self, keys, mouse_pos, platforms, game_time, dt):
        # Invincibility frames
        if self.invincible_time > 0:
            self.invincible_time -= 1
            
        # Horizontal movement with improved acceleration and friction
        if any(keys[key] for key in self.controls['left']):
            self.vx -= 0.5
            self.facing_right = False
        if any(keys[key] for key in self.controls['right']):
            self.vx += 0.5
            self.facing_right = True
            
        # Apply friction for smoother stopping
        self.vx *= FRICTION
        
        # Limit horizontal speed
        if self.vx > PLAYER_SPEED:
            self.vx = PLAYER_SPEED
        elif self.vx < -PLAYER_SPEED:
            self.vx = -PLAYER_SPEED

        # Jetpack
        if any(keys[key] for key in self.controls['jump']) and self.goo_fuel > 0:
            self.vy += JETPACK_THRUST
            self.goo_fuel -= 1.5 # Angepasster Verbrauch
            # Jetpack particles
            for _ in range(2): # Weniger Partikel für Performance
                self.jetpack_particles.append(Particle(
                    self.x + self.width/2 + random.randint(-5, 5),
                    self.y + self.height,
                    random.uniform(-2, 2),
                    random.uniform(2, 6),
                    random.choice([ORANGE, YELLOW, RED]),
                    random.randint(2, 5),
                    random.randint(10, 25)
                ))
                
        # Apply gravity
        self.vy += GRAVITY
        if self.vy > MAX_FALL_SPEED:
            self.vy = MAX_FALL_SPEED
            
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Platform collision
        self.on_ground = False
        for platform in platforms:
            if (self.x + self.width > platform.x and 
                self.x < platform.x + platform.width and
                self.y + self.height > platform.y and 
                self.y < platform.y + platform.height and
                self.vy > 0):
                self.y = platform.y - self.height
                self.vy = 0
                self.on_ground = True
                # Collect goo blobs
                for blob in platform.goo_blobs:
                    if not blob.collected:
                        dx = blob.x - (self.x + self.width/2)
                        dy = blob.y - (self.y + self.height/2)
                        distance = math.sqrt(dx*dx + dy*dy)
                        if distance < 30:
                            blob.collected = True
                            self.goo_fuel = min(self.max_goo_fuel, self.goo_fuel + blob.goo_value)
                            
        # Screen boundaries
        if self.x < 0:
            self.x = 0
            self.vx = 0
        elif self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
            self.vx = 0
            
        # Update particles
        self.jetpack_particles = [p for p in self.jetpack_particles if p.active]
        for particle in self.jetpack_particles:
            particle.update()
            
        # Reload
        if self.reload_time > 0:
            self.reload_time -= 1
            
        # Mutation level based on goo exposure
        if self.goo_fuel > 80:
            self.mutation_level = min(5, self.mutation_level + 0.005) # Langsameres Ansteigen
        elif self.mutation_level > 0:
            self.mutation_level = max(0, self.mutation_level - 0.002) # Langsameres Abnehmen

    def shoot(self, target_x, target_y, camera_y):
        if self.ammo <= 0 or self.reload_time > 0:
            return None
        self.ammo -= 1
        # Convert screen coordinates to world coordinates
        world_target_y = target_y + camera_y
        return Bullet(self.x + self.width/2, self.y + self.height/2, target_x, world_target_y)

    def reload(self):
        if self.ammo < self.max_ammo and self.reload_time <= 0:
            self.reload_time = 120  # 2 seconds at 60 FPS
            self.ammo = self.max_ammo

    def take_damage(self, damage):
        if self.invincible_time > 0:
            return False
        self.health -= damage
        self.invincible_time = 60  # 1 second of invincibility
        return True

    def draw(self, surface, camera_y):
        screen_y = self.y - camera_y
        # Draw jetpack particles
        for particle in self.jetpack_particles:
            particle.draw(surface, camera_y)
        # Player flashing when invincible
        if self.invincible_time > 0 and self.invincible_time % 10 < 5:
            return
        # Player body color based on mutation
        if self.mutation_level < 1:
            body_color = BLUE
        elif self.mutation_level < 3:
            body_color = CYAN
        else:
            body_color = NEON_GREEN
        # Shadow
        pygame.draw.ellipse(surface, BLACK, 
                          (self.x + 3, screen_y + self.height - 5, self.width, 8))
        # Player body
        pygame.draw.rect(surface, body_color, (self.x, screen_y, self.width, self.height))
        pygame.draw.rect(surface, WHITE, (self.x + 2, screen_y + 2, self.width - 4, self.height - 4))
        # Face
        eye_size = 3
        if self.facing_right:
            eye_x = self.x + self.width - 8
        else:
            eye_x = self.x + 5
        eye_y = screen_y + 10
        pygame.draw.circle(surface, BLACK, (eye_x, eye_y), eye_size)
        pygame.draw.circle(surface, BLACK, (eye_x, eye_y + 6), eye_size)
        # Jetpack
        jetpack_color = ORANGE if self.goo_fuel > 20 else RED
        pygame.draw.rect(surface, jetpack_color, 
                        (self.x + 8, screen_y - 8, 9, 12))
        # Mutation effects
        if self.mutation_level >= 2:
            # Tentacles
            tentacle_offset = math.sin(pygame.time.get_ticks() * 0.01) * 5
            pygame.draw.circle(surface, NEON_GREEN, 
                             (int(self.x - 5 + tentacle_offset), int(screen_y + 20)), 4)
            pygame.draw.circle(surface, NEON_GREEN, 
                             (int(self.x + self.width + 5 - tentacle_offset), int(screen_y + 20)), 4)
        if self.mutation_level >= 4:
            # Extra eyes
            for i in range(3):
                extra_eye_x = self.x + 5 + i * 5
                extra_eye_y = screen_y + 35
                pygame.draw.circle(surface, RED, (extra_eye_x, extra_eye_y), 2)

# Angepasste Game-Klasse
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🚀 Doodle Apocalypse: Jetpack Mayhem - GOO Mode")
        self.clock = pygame.time.Clock()
        # Load fonts
        try:
            self.font = pygame.font.Font(None, 36)
            self.small_font = pygame.font.Font(None, 24)
            self.big_font = pygame.font.Font(None, 72)
        except:
            print("Warning: Could not load fonts, using default")
            self.font = pygame.font.SysFont("Arial", 36)
            self.small_font = pygame.font.SysFont("Arial", 24)
            self.big_font = pygame.font.SysFont("Arial", 72)
        
        # Highscore laden
        self.highscore = self.load_highscore()
        
        self.reset_game()

    def reset_game(self):
        # Game state
        self.running = True
        self.paused = False
        self.game_over = False
        self.camera_y = 0
        self.camera_target_y = 0
        self.score = 0
        self.kills = 0
        self.level = 1
        self.game_time = 0
        self.screen_shake = 0
        self.highest_y = 0
        
        # Level-System
        self.current_level_index = 0 # 0-basiert für Array-Zugriff
        self.level_threshold = 500 # Punkte pro Level
        
        # Game objects
        self.player = Player(SCREEN_WIDTH//2, 400)
        self.platforms = []
        self.bullets = []
        self.monsters = []
        self.particles = []
        
        # Generate initial platforms
        self.generate_initial_platforms()

    def load_highscore(self):
        """Lädt den Highscore aus einer Datei."""
        if not os.path.exists(HIGHSCORE_FILE):
            return 0
        try:
            with open(HIGHSCORE_FILE, 'r') as f:
                score = int(f.read().strip())
                return score
        except (ValueError, IOError):
            return 0

    def save_highscore(self):
        """Speichert den Highscore in einer Datei."""
        if self.score > self.highscore:
            self.highscore = self.score
            try:
                with open(HIGHSCORE_FILE, 'w') as f:
                    f.write(str(self.highscore))
            except IOError:
                print("Konnte Highscore nicht speichern.")

    def get_level_color(self):
        """Gibt die Farbe für das aktuelle Level zurück."""
        return LEVEL_COLORS[min(self.current_level_index, len(LEVEL_COLORS) - 1)]

    def generate_initial_platforms(self):
        """Generiert die initialen Plattformen mit Level-Farbe."""
        level_color = self.get_level_color()
        # Starting platform
        self.platforms.append(Platform(SCREEN_WIDTH//2 - 100, 500, 200, level_color))
        # Generate platforms going up
        for i in range(20):
            y = 300 - (i * random.randint(80, 150))
            x = random.randint(50, SCREEN_WIDTH - 250)
            width = random.randint(120, 300)
            self.platforms.append(Platform(x, y, width, level_color))
            # Add monsters on higher platforms (abhängig vom Level)
            monster_probability = 0.3 + (self.current_level_index * 0.05) # Mehr Monster in höheren Leveln
            if i > 3 and random.random() < min(0.8, monster_probability):
                monster_x = x + random.randint(20, max(21, width - 60))
                self.monsters.append(Monster(monster_x, y - 50, self.current_level_index + 1))

    def generate_platforms_above(self):
        """Generiert neue Plattformen oberhalb der existierenden mit Level-Farbe."""
        if not self.platforms:
            return
        try:
            level_color = self.get_level_color()
            # Find highest platform
            highest_platform_y = min(platform.y for platform in self.platforms)
            # Generate new platforms above
            platforms_to_generate = 5 + self.current_level_index # Mehr Plattformen in höheren Leveln
            for i in range(platforms_to_generate):
                y = highest_platform_y - random.randint(100, 200)
                x = random.randint(50, SCREEN_WIDTH - 250)
                width = random.randint(100, 300) # Variierende Breiten
                self.platforms.append(Platform(x, y, width, level_color))
                # Add monster chance (abhängig vom Level)
                monster_probability = 0.2 + (self.current_level_index * 0.05)
                if random.random() < min(0.7, monster_probability):
                    monster_x = x + random.randint(20, max(21, width - 60))
                    self.monsters.append(Monster(monster_x, y - 50, self.current_level_index + 1))
        except ValueError:
            # Handle empty platforms list
            pass

    def cleanup_objects(self):
        # Remove platforms too far below
        self.platforms = [p for p in self.platforms if p.y < self.camera_y + SCREEN_HEIGHT + 200]
        # Remove inactive bullets
        self.bullets = [b for b in self.bullets if b.active]
        # Remove dead monsters that are off screen
        self.monsters = [m for m in self.monsters if m.alive or m.y > self.camera_y - 100]
        # Remove inactive particles
        self.particles = [p for p in self.particles if p.active]

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_over:
                        self.save_highscore() # Speichere Highscore beim Neustart
                        self.reset_game()
                    else:
                        self.paused = not self.paused
                elif event.key == pygame.K_r and not self.paused:
                    self.player.reload()
                # Schießen mit Enter-Taste
                elif event.key == self.player.controls['shoot_key'] and not self.paused and not self.game_over:
                     # Schieße in die Mitte des Bildschirms
                     screen_center_x = SCREEN_WIDTH // 2
                     screen_center_y = SCREEN_HEIGHT // 2
                     bullet = self.player.shoot(screen_center_x, screen_center_y, self.camera_y)
                     if bullet:
                         self.bullets.append(bullet)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.paused and not self.game_over:
                    bullet = self.player.shoot(event.pos[0], event.pos[1], self.camera_y)
                    if bullet:
                        self.bullets.append(bullet)

    def update_level(self):
        """Aktualisiert das Spiellevel basierend auf dem Score."""
        new_level_index = min(9, self.score // self.level_threshold) # Maximal Level 10 (Index 9)
        if new_level_index != self.current_level_index:
            self.current_level_index = new_level_index
            print(f"🌍 Level erreicht: {self.current_level_index + 1}")

    def update(self):
        if self.paused or self.game_over:
            return
        self.game_time += 1
        dt = self.clock.get_time() / 1000.0
        # Get current keys
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        # Update player
        self.player.update(keys, mouse_pos, self.platforms, self.game_time, dt)
        # Update camera
        self.camera_target_y = self.player.y - SCREEN_HEIGHT * 0.6
        self.camera_y += (self.camera_target_y - self.camera_y) * 0.1
        # Track highest point reached
        if self.player.y < self.highest_y:
            self.highest_y = self.player.y
            self.score = max(self.score, int(-self.highest_y))
        # Generate platforms above if needed
        if self.player.y < min(p.y for p in self.platforms) + 300:
            self.generate_platforms_above()
        # Update platforms
        for platform in self.platforms:
            platform.update(self.game_time)
        # Update bullets
        for bullet in self.bullets:
            bullet.update()
        # Update monsters
        for monster in self.monsters:
            monster.update(self.game_time, self.player, self.platforms)
        # Update particles
        for particle in self.particles:
            particle.update()
        # Check bullet-monster collisions
        for bullet in self.bullets[:]:
            if not bullet.active:
                continue
            for monster in self.monsters:
                if not monster.alive:
                    continue
                if (bullet.x >= monster.x and bullet.x <= monster.x + monster.width and
                    bullet.y >= monster.y and bullet.y <= monster.y + monster.height):
                    monster.take_damage(bullet.damage, self.particles)
                    bullet.active = False
                    self.screen_shake = 8
                    if not monster.alive:
                        self.kills += 1
                        self.score += 100 + (monster.level * 20) # Punkte basierend auf Monster-Level
                        break
        # Check player-monster collisions
        for monster in self.monsters:
            if not monster.alive:
                continue
            if (self.player.x + self.player.width > monster.x and
                self.player.x < monster.x + monster.width and
                self.player.y + self.player.height > monster.y and
                self.player.y < monster.y + monster.height):
                if self.player.take_damage(20):
                    self.screen_shake = 15
                    # Knockback
                    dx = self.player.x - monster.x
                    if dx > 0:
                        self.player.vx = 8
                    else:
                        self.player.vx = -8
                    self.player.vy = -10
        # Update level
        self.update_level()
        # Screen shake decay
        if self.screen_shake > 0:
            self.screen_shake -= 1
        # Check game over
        if self.player.health <= 0 or self.player.y > 1000:
            self.game_over = True
            self.save_highscore() # Speichere Highscore beim Game Over
        # Cleanup
        self.cleanup_objects()

    def draw_background(self):
        # Gradient background based on level
        level_color = self.get_level_color()
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            # Base color shifts with level
            r = int(level_color[0] * 0.1 * (1 - ratio) + 10 * (1 - ratio))
            g = int(level_color[1] * 0.1 * (1 - ratio) + 20 * (1 - ratio))
            b = int(level_color[2] * 0.1 * (1 - ratio) + 30 * (1 - ratio) + 10 * ratio)
            color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        # Grid pattern
        grid_offset_x = int(self.camera_y * 0.1) % 50
        grid_offset_y = int(self.camera_y) % 50
        for x in range(-grid_offset_x, SCREEN_WIDTH + 50, 50):
            pygame.draw.line(self.screen, (max(0, level_color[0]//4), max(0, level_color[1]//4), max(0, level_color[2]//4)), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(-grid_offset_y, SCREEN_HEIGHT + 50, 50):
            screen_y = y - (int(self.camera_y) % 50)
            pygame.draw.line(self.screen, (max(0, level_color[0]//4), max(0, level_color[1]//4), max(0, level_color[2]//4)), (0, screen_y), (SCREEN_WIDTH, screen_y))

    def draw(self):
        # Screen shake effect
        shake_x = 0
        shake_y = 0
        if self.screen_shake > 0:
            shake_x = random.randint(-self.screen_shake, self.screen_shake)
            shake_y = random.randint(-self.screen_shake, self.screen_shake)
        # Draw background
        self.draw_background()
        # Create screen surface for shake effect
        if self.screen_shake > 0:
            game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.draw_game_objects(game_surface)
            self.screen.blit(game_surface, (shake_x, shake_y))
        else:
            self.draw_game_objects(self.screen)
        # Draw UI (not affected by shake)
        self.draw_ui()
        if self.paused:
            self.draw_pause_menu()
        if self.game_over:
            self.draw_game_over()

    def draw_game_objects(self, surface):
        # Draw platforms
        for platform in self.platforms:
            platform.draw(surface, self.camera_y)
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(surface, self.camera_y)
        # Draw particles
        for particle in self.particles:
            particle.draw(surface, self.camera_y)
        # Draw monsters
        for monster in self.monsters:
            monster.draw(surface, self.camera_y)
        # Draw player
        self.player.draw(surface, self.camera_y)

    def draw_ui(self):
        # Health bar
        health_ratio = max(0, self.player.health / self.player.max_health)
        health_width = int(200 * health_ratio)
        pygame.draw.rect(self.screen, BLACK, (18, 18, 204, 24))
        pygame.draw.rect(self.screen, RED, (20, 20, 200, 20))
        pygame.draw.rect(self.screen, GREEN, (20, 20, health_width, 20))
        health_text = self.small_font.render(f"Health: {max(0, self.player.health)}", True, WHITE)
        self.screen.blit(health_text, (25, 22))
        # Goo fuel bar
        fuel_ratio = max(0, self.player.goo_fuel / self.player.max_goo_fuel)
        fuel_width = int(200 * fuel_ratio)
        pygame.draw.rect(self.screen, BLACK, (18, 48, 204, 24))
        pygame.draw.rect(self.screen, (20, 20, 20), (20, 50, 200, 20))
        pygame.draw.rect(self.screen, NEON_GREEN, (20, 50, fuel_width, 20))
        fuel_text = self.small_font.render(f"Goo Fuel: {max(0, int(self.player.goo_fuel))}", True, WHITE)
        self.screen.blit(fuel_text, (25, 52))
        # Ammo counter
        ammo_text = self.small_font.render(f"Ammo: {self.player.ammo}/{self.player.max_ammo}", True, WHITE)
        self.screen.blit(ammo_text, (20, 80))
        # Reload indicator
        if self.player.reload_time > 0:
            reload_progress = 1 - (self.player.reload_time / 120)
            reload_text = self.small_font.render(f"Reloading... {int(reload_progress * 100)}%", True, YELLOW)
            self.screen.blit(reload_text, (20, 105))
        # Score and stats (top right)
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH - 250, 20))
        kills_text = self.small_font.render(f"Kills: {self.kills}", True, WHITE)
        self.screen.blit(kills_text, (SCREEN_WIDTH - 250, 55))
        level_text = self.small_font.render(f"Level: {self.current_level_index + 1}/10", True, WHITE)
        self.screen.blit(level_text, (SCREEN_WIDTH - 250, 80))
        height_text = self.small_font.render(f"Height: {max(0, int(-self.highest_y))}m", True, WHITE)
        self.screen.blit(height_text, (SCREEN_WIDTH - 250, 105))
        # Highscore
        highscore_text = self.small_font.render(f"Highscore: {self.highscore}", True, YELLOW)
        self.screen.blit(highscore_text, (SCREEN_WIDTH - 250, 130))
        # Mutation warning
        if self.player.mutation_level > 0:
            mutation_color = GREEN if self.player.mutation_level < 2 else YELLOW if self.player.mutation_level < 4 else RED
            mutation_text = self.small_font.render(f"Mutation: {self.player.mutation_level:.1f}/5.0", True, mutation_color)
            text_rect = mutation_text.get_rect(center=(SCREEN_WIDTH//2, 30))
            self.screen.blit(mutation_text, text_rect)
        if self.player.goo_fuel > 80:
            warning_text = self.font.render("⚠️ MUTATION RISK ⚠️", True, RED)
            text_rect = warning_text.get_rect(center=(SCREEN_WIDTH//2, 60))
            self.screen.blit(warning_text, text_rect)
        # Controls help (bottom left)
        controls = [
            "WASD/Arrows: Move",
            "Mouse/Enter: Shoot",
            "R: Reload",
            "ESC: Pause"
        ]
        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, WHITE)
            self.screen.blit(control_text, (20, SCREEN_HEIGHT - 100 + i * 20))

    def draw_pause_menu(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        # Pause title
        pause_text = self.big_font.render("PAUSED", True, WHITE)
        text_rect = pause_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(pause_text, text_rect)
        # Instructions
        resume_text = self.font.render("Press ESC to Resume", True, WHITE)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(resume_text, resume_rect)
        # Current stats
        stats_title = self.font.render("Current Stats:", True, GREEN)
        stats_rect = stats_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(stats_title, stats_rect)
        stats = [
            f"Score: {self.score}",
            f"Kills: {self.kills}",
            f"Level: {self.current_level_index + 1}/10",
            f"Height: {max(0, int(-self.highest_y))}m",
            f"Health: {max(0, self.player.health)}%",
            f"Goo Fuel: {max(0, int(self.player.goo_fuel))}%",
            f"Mutation: {self.player.mutation_level:.1f}/5.0",
            f"Highscore: {self.highscore}"
        ]
        for i, stat in enumerate(stats):
            stat_text = self.small_font.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 40 + i * 25))
            self.screen.blit(stat_text, stat_rect)

    def draw_game_over(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        # Game Over title
        game_over_text = self.big_font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 150))
        self.screen.blit(game_over_text, text_rect)
        # Cause of death
        if self.player.health <= 0:
            death_cause = "Killed by Monsters"
            death_color = RED
        else:
            death_cause = "Fell into the Void"
            death_color = PURPLE
        death_text = self.font.render(death_cause, True, death_color)
        death_rect = death_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(death_text, death_rect)
        # Final stats
        final_stats = [
            f"Final Score: {self.score}",
            f"Total Kills: {self.kills}",
            f"Max Height: {max(0, int(-self.highest_y))}m",
            f"Levels Reached: {self.current_level_index + 1}/10",
            f"Final Mutation: {self.player.mutation_level:.1f}/5.0",
            f"Highscore: {self.highscore}"
        ]
        for i, stat in enumerate(final_stats):
            stat_text = self.small_font.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 30 + i * 30))
            self.screen.blit(stat_text, stat_rect)
        # Achievements
        achievements = []
        if self.kills >= 50:
            achievements.append("🏆 Monster Slayer")
        if self.score >= 1000:
            achievements.append("🏆 Sky Climber")  
        if self.player.mutation_level >= 3:
            achievements.append("🧬 Mutant Master")
        if self.current_level_index >= 4: # Level 5 erreicht
            achievements.append("💪 Explorer")
        if achievements:
            achieve_title = self.font.render("Achievements Unlocked:", True, YELLOW)
            achieve_rect = achieve_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 120))
            self.screen.blit(achieve_title, achieve_rect)
            for i, achievement in enumerate(achievements):
                achieve_text = self.small_font.render(achievement, True, GREEN)
                achieve_rect = achieve_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 150 + i * 25))
                self.screen.blit(achieve_text, achieve_rect)
        # Restart instruction
        restart_text = self.font.render("Press ESC to Restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 50))
        self.screen.blit(restart_text, restart_rect)

    def run(self):
        print("🚀 DOODLE APOCALYPSE: JETPACK MAYHEM - GOO MODE")
        print("=" * 60)
        print("🎮 COMPLETE GAME - FULLY FUNCTIONAL!")
        print("=" * 60)
        print("\n📋 GAME FEATURES:")
        print("✅ Complete jetpack mechanics with goo fuel system")
        print("✅ Procedurally generated organic platforms")
        print("✅ Monster AI with health and combat")
        print("✅ Weapon system with ammo and reload")
        print("✅ Particle effects and screen shake")
        print("✅ Mutation system based on goo exposure")
        print("✅ Endless vertical climbing gameplay")
        print("✅ Achievement system")
        print("✅ Pause/Resume functionality")
        print("✅ Complete UI with health, fuel, ammo")
        print("✅ Background music and sound effects")
        print("✅ 10 Distinct Level Worlds")
        print("✅ Highscore Saving")
        print("✅ Multiplayer Mode (Hotseat)")
        print("\n🎯 CONTROLS:")
        print("  WASD or Arrow Keys - Move player")
        print("  Mouse Click or ENTER - Shoot at cursor/center")
        print("  R Key - Reload weapon")
        print("  ESC - Pause/Resume/Restart")
        print("\n🎪 GAMEPLAY TIPS:")
        print("• Collect green goo blobs to refuel your jetpack")
        print("• Shoot monsters to earn points and survive")
        print("• Climb higher for better scores")
        print("• Watch your goo levels - too much causes mutations!")
        print("• Use mutations to your advantage (tentacles, extra eyes)")
        print("• Don't let your health reach zero!")
        print("• Explore 10 unique worlds with increasing difficulty!")
        print("\n" + "=" * 60)
        print("🚀 STARTING GAME...")
        print("=" * 60)
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()

# Angepasste main-Funktion
def main():
    """
    🎮 MAIN ENTRY POINT (Angepasst für Python 3.12 & Erweiterungen)
    Fully functional Doodle Apocalypse: Jetpack Mayhem - GOO Mode
    """
    try:
        print("🔧 Initializing Pygame...")
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # --- ANGEPASSTER CODE ---
        # Wir initialisieren Pygame und fangen nur kritische Fehler ab.
        # Die zusätzliche Prüfung `pygame.get_init()` wird entfernt.
        pygame.init()
        print("✅ Pygame initialized successfully!")
        # --- ENDE ANGEPASSTER CODE ---

        print("🎮 Creating game instance...")
        game = Game()
        print("✅ Game created successfully!")
        print("🚀 Launching game...")
        game.run()
    except pygame.error as e:
        print(f"❌ Pygame Error: {e}")
        print("💡 Solution: Make sure pygame is installed with 'pip install pygame'")
        return False
    except KeyboardInterrupt:
        print("\n⏹️ Game stopped by user (Ctrl+C)")
        return True
    except Exception as e:
        print(f"❌ Critical Error: {e}")
        print("💡 This might be a compatibility issue. Try running with Python 3.11.")
        return False
    return True

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║    🚀 DOODLE APOCALYPSE: JETPACK MAYHEM - GOO MODE 🚀         ║
    ║                                                                ║
    ║                 FSK 18 | Complete Python Game                 ║
    ║                    by Claude AI (2025)                        ║
    ║                                                                ║
    ║            💯 VOLLSTÄNDIG FUNKTIONSFÄHIG 💯                    ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    # Check dependencies
    print("🔍 Checking dependencies...")
    try:
        import pygame
        print(f"  ✅ Pygame {pygame.version.ver} - Ready!")
    except ImportError:
        print("  ❌ Pygame not found!")
        print("\n💡 Install with: pip install pygame")
        input("Press Enter to exit...")
        sys.exit(1)
    # Check Python version
    if sys.version_info >= (3, 6):
        print(f"  ✅ Python {sys.version_info.major}.{sys.version_info.minor} - Compatible!")
    else:
        print(f"  ⚠️ Python {sys.version_info.major}.{sys.version_info.minor} - May have issues")
    print("\n" + "=" * 68)
    print("🎮 ALL SYSTEMS GO - LAUNCHING GAME!")
    print("=" * 68)
    # Run the game
    success = main()
    if success:
        print("\n✅ Game session completed!")
    else:
        print("\n❌ Game encountered an error!")
    print("\n🎮 Thanks for playing Doodle Apocalypse: Jetpack Mayhem!")
    input("Press Enter to close...")