import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (100, 150, 255)
DARK_BLUE = (50, 100, 200)
BROWN = (139, 69, 19)
YELLOW = (255, 215, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
RED = (200, 0, 0)
GREEN = (0, 200, 0)

# Game states
EXPLORING = "exploring"
FOUND_KEY = "found_key"
AT_HOUSE = "at_house"
INSIDE_HOUSE = "inside_house"
GAME_WON = "game_won"

class Snowflake:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-SCREEN_HEIGHT, 0)
        self.speed = random.randint(2, 5)
        self.size = random.randint(2, 4)
        self.drift = random.uniform(-0.5, 0.5)

    def update(self):
        self.y += self.speed
        self.x += self.drift

        if self.y > SCREEN_HEIGHT:
            self.y = random.randint(-20, 0)
            self.x = random.randint(0, SCREEN_WIDTH)

        if self.x < 0 or self.x > SCREEN_WIDTH:
            self.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, screen):
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.speed = 3
        self.has_key = False
        self.clues_found = []
        self.tasks_completed = []

    def move(self, keys):
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.x += self.speed
        if keys[pygame.K_UP]:
            self.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.y += self.speed

        # Keep player on screen
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))

    def draw(self, screen):
        # Draw simple person shape
        # Body
        pygame.draw.rect(screen, BLUE, (self.x, self.y + 10, self.width, self.height - 10))
        # Head
        pygame.draw.circle(screen, DARK_BLUE, (self.x + self.width // 2, self.y + 8), 8)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class GameObject:
    def __init__(self, x, y, width, height, color, obj_type):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.obj_type = obj_type
        self.found = False

    def draw(self, screen):
        if not self.found:
            if self.obj_type == "key":
                # Draw key shape
                pygame.draw.circle(screen, YELLOW, (self.x, self.y), 8)
                pygame.draw.rect(screen, YELLOW, (self.x, self.y, 15, 5))
            elif self.obj_type == "house":
                # Draw house
                pygame.draw.rect(screen, BROWN, (self.x, self.y + 30, self.width, self.height - 30))
                # Roof
                points = [(self.x, self.y + 30), (self.x + self.width // 2, self.y), (self.x + self.width, self.y + 30)]
                pygame.draw.polygon(screen, RED, points)
                # Door
                pygame.draw.rect(screen, DARK_GRAY, (self.x + self.width // 2 - 15, self.y + self.height - 30, 30, 30))
            elif self.obj_type == "clue":
                # Draw clue as a small glowing object
                pygame.draw.circle(screen, GREEN, (self.x, self.y), 6)
                pygame.draw.circle(screen, WHITE, (self.x, self.y), 3)

    def get_rect(self):
        if self.obj_type == "key":
            return pygame.Rect(self.x - 10, self.y - 10, 25, 20)
        elif self.obj_type == "clue":
            return pygame.Rect(self.x - 10, self.y - 10, 20, 20)
        else:
            return pygame.Rect(self.x, self.y, self.width, self.height)

    def check_collision(self, player_rect):
        return self.get_rect().colliderect(player_rect)

class Task:
    def __init__(self, name, description, x, y):
        self.name = name
        self.description = description
        self.x = x
        self.y = y
        self.completed = False
        self.width = 20
        self.height = 20

    def draw(self, screen):
        if not self.completed:
            # Draw task marker
            pygame.draw.rect(screen, YELLOW, (self.x - 10, self.y - 10, self.width, self.height))
            pygame.draw.rect(screen, BLACK, (self.x - 10, self.y - 10, self.width, self.height), 2)

    def get_rect(self):
        return pygame.Rect(self.x - 10, self.y - 10, self.width, self.height)

    def check_collision(self, player_rect):
        return self.get_rect().colliderect(player_rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snow Storm Adventure")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = EXPLORING

        # Create snowflakes
        self.snowflakes = [Snowflake() for _ in range(150)]

        # Create player
        self.player = Player(100, 100)

        # Create game objects
        self.house = GameObject(600, 400, 100, 80, BROWN, "house")
        self.key = GameObject(350, 200, 20, 20, YELLOW, "key")

        # Create clues
        self.clues = [
            GameObject(200, 350, 10, 10, GREEN, "clue"),
            GameObject(450, 150, 10, 10, GREEN, "clue"),
            GameObject(550, 300, 10, 10, GREEN, "clue")
        ]

        # Create tasks inside house
        self.tasks = [
            Task("firewood", "Gather firewood", 650, 450),
            Task("blanket", "Find blanket", 620, 470),
            Task("food", "Find food supplies", 680, 470)
        ]

        self.font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 36)
        self.message = "Find the key to enter the house!"
        self.message_timer = 0

    def show_message(self, msg, duration=180):
        self.message = msg
        self.message_timer = duration

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    if self.state == GAME_WON:
                        self.__init__()  # Restart game

    def update(self):
        keys = pygame.key.get_pressed()
        self.player.move(keys)

        # Update snowflakes
        for snowflake in self.snowflakes:
            snowflake.update()

        player_rect = self.player.get_rect()

        # Check for key pickup
        if not self.player.has_key and self.key.check_collision(player_rect):
            self.player.has_key = True
            self.key.found = True
            self.state = FOUND_KEY
            self.show_message("You found the key! Now find the house!")

        # Check for clue pickup
        for clue in self.clues:
            if not clue.found and clue.check_collision(player_rect):
                clue.found = True
                self.player.clues_found.append(clue)
                clue_messages = [
                    "Clue: The house is to the east!",
                    "Clue: Look for smoke from the chimney!",
                    "Clue: The house has a red roof!"
                ]
                self.show_message(clue_messages[len(self.player.clues_found) - 1])

        # Check for house collision
        if self.house.check_collision(player_rect):
            if self.player.has_key:
                if self.state != INSIDE_HOUSE:
                    self.state = INSIDE_HOUSE
                    self.show_message("You're inside! Complete tasks to win!")
            else:
                self.state = AT_HOUSE
                self.show_message("The door is locked! Find the key!")

        # Check tasks if inside house
        if self.state == INSIDE_HOUSE:
            for task in self.tasks:
                if not task.completed and task.check_collision(player_rect):
                    task.completed = True
                    self.player.tasks_completed.append(task)
                    self.show_message(f"Task completed: {task.description}!")

            # Check win condition
            if len(self.player.tasks_completed) == len(self.tasks):
                self.state = GAME_WON
                self.show_message("You survived the storm! Press SPACE to play again!")

        # Update message timer
        if self.message_timer > 0:
            self.message_timer -= 1

    def draw(self):
        # Draw background (gray for storm)
        self.screen.fill(GRAY)

        # Draw snowflakes
        for snowflake in self.snowflakes:
            snowflake.draw(self.screen)

        # Draw game objects
        if self.state != INSIDE_HOUSE:
            self.key.draw(self.screen)
            for clue in self.clues:
                clue.draw(self.screen)

        self.house.draw(self.screen)

        # Draw tasks if inside house
        if self.state == INSIDE_HOUSE:
            for task in self.tasks:
                task.draw(self.screen)
            # Draw interior background
            pygame.draw.rect(self.screen, (150, 100, 50), (self.house.x + 10, self.house.y + 40,
                                                           self.house.width - 20, self.house.height - 50))

        # Draw player
        self.player.draw(self.screen)

        # Draw HUD
        self.draw_hud()

        pygame.display.flip()

    def draw_hud(self):
        # Draw status box
        pygame.draw.rect(self.screen, BLACK, (10, 10, 300, 120))
        pygame.draw.rect(self.screen, WHITE, (10, 10, 300, 120), 2)

        # Draw status text
        status_texts = [
            f"Key: {'Found!' if self.player.has_key else 'Not found'}",
            f"Clues: {len(self.player.clues_found)}/3",
            f"Tasks: {len(self.player.tasks_completed)}/{len(self.tasks)}",
        ]

        for i, text in enumerate(status_texts):
            text_surface = self.font.render(text, True, WHITE)
            self.screen.blit(text_surface, (20, 20 + i * 30))

        # Draw message if active
        if self.message_timer > 0:
            msg_surface = self.font.render(self.message, True, YELLOW)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
            # Draw background for message
            bg_rect = msg_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            pygame.draw.rect(self.screen, YELLOW, bg_rect, 2)
            self.screen.blit(msg_surface, msg_rect)

        # Draw win message
        if self.state == GAME_WON:
            win_text = "VICTORY!"
            win_surface = self.large_font.render(win_text, True, GREEN)
            win_rect = win_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            bg_rect = win_rect.inflate(40, 20)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            pygame.draw.rect(self.screen, GREEN, bg_rect, 3)
            self.screen.blit(win_surface, win_rect)

        # Draw controls hint
        controls_text = "Arrow Keys: Move | ESC: Quit"
        controls_surface = self.font.render(controls_text, True, WHITE)
        self.screen.blit(controls_surface, (SCREEN_WIDTH - 250, SCREEN_HEIGHT - 30))

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
