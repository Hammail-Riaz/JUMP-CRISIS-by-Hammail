import pygame
import os, time
from core import Player, World, levels
from assets import load_assets
from core.main_menu import Menu


# Initialize Pygame and its modules
pygame.init()

    

# Set up the display first
WIDTH = 900
HEIGHT = 900
pygame.display.set_icon(pygame.image.load(os.path.join("assets", "icon.png")))
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("JUMP CRISIS - Hammail")

try:
    pygame.mixer.init(44100, -16, 2, 2048)
    pygame.mixer.set_num_channels(8)  # Set number of sound channels
except pygame.error:
    if not pygame.mixer or not pygame.mixer.get_init():
        screen.fill((20, 20, 20))
        font_big = pygame.font.Font(None, 50)
        font_small = pygame.font.Font(None, 40)
        text = font_big.render("No audio device detected!", True, (255, 0, 0))
        text2 = font_small.render("Plug in speakers or headphones for sound", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))
        screen.blit(text2, text2.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        pygame.display.flip()
        
        # Keep updating screen for 3 seconds without freezing
        start_time = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start_time < 3000:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

    
# Set up colors and clock
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
clock = pygame.time.Clock()
FPS = 60

# Load assets after display is initialized
assets = load_assets()

# Font for the level text and for attempts
font = pygame.font.Font(os.path.join("assets", "game_font.ttf"), 30)  # 30 is the font size

# Set initial volumes for all sound effects
assets['sfx_jump'].set_volume(0.3)
assets['sfx_fall'].set_volume(0.3)
assets['sfx_win'].set_volume(0.4)
assets['sfx_teleport'].set_volume(0.3)
assets['sfx_bg'].set_volume(0.2)
player = Player(100, 750,
                idle_images=assets['idle_frames'],
                walk_images=assets['run_frames'],
                jump_images=assets['jump_frames'])  # Create player instance

# Give player access to sound effects
player.jump_sound = assets['sfx_jump']

world = World(assets)  # Create world instance

# Create a variable to track the attempts of a level
attempts = 3

# Create a variable to track current level
current_level = 0

def load_level(level_index):
    """
    Loads and creates a game level with custom platform images for each level.
    Also handles player fall detection and reset.

    Parameters:
    ----------
    level_index : int
        The index of the level to load from levels list

    Returns:
    -------
    bool
        True if level was successfully loaded, False if level_index is out of bounds
    """
    if level_index >= len(levels):
        return False

    level = levels[level_index]
    level_stationary_platform_img = level['stationary_platforms']['img']
    player_pos = level['player_pos']

    
    player.rect.x, player.rect.y = player_pos

    world.create_level(
        level,
        (100, 100), 
        assets['door']
    )

    return True

# Initial level load
load_level(current_level)

def draw_text_with_shadow(screen, text, font, color, x, y, shadow_offset=(5, 5), shadow_color=(0, 0, 0)):
    # Render the shadow
    shadow_surface = font.render(text, True, shadow_color)
    screen.blit(shadow_surface, (x + shadow_offset[0], y + shadow_offset[1]))

    # Render the text
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))



# Game loop
def main(start_level=0):
    global current_level, attempts, font
    current_level = start_level - 1 if 1 <= start_level <= len(levels) else 0

    if not load_level(current_level):
        
        current_level = 0
        load_level(current_level)
    
    if not pygame.mixer.get_busy():
        assets['sfx_bg'].play(-1) 
    assets['sfx_bg'].set_volume(0.2)
    
    running = True
    last_time = pygame.time.get_ticks()

    # Timer variables
    transitioning = False
    transition_start_time = 0
    TRANSITION_DELAY = 500  # milliseconds

    while running:
        current_time = pygame.time.get_ticks()
        dt = (current_time - last_time) / 1000.0
        last_time = current_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Skip updates if we're in the middle of transitioning
        if transitioning:
            if current_time - transition_start_time >= TRANSITION_DELAY:
                current_level += 1
                if not load_level(current_level):
                    running = False
                transitioning = False
            else:
                # Still waiting — skip logic updates but keep drawing
                screen.fill(BLACK)
                world.draw(screen)
                player.draw(screen)
            
                # Game loop order
                player.update(delta_time=min(dt, 0.016))        # Update player position/velocity
                world.check_stationary_platform_collisions(player)


                world.check_portal_collisions(player)
                screen.blit(assets['lava'], (0, 830))
                draw_text_with_shadow(screen, f"Level: {current_level + 1}", font, (255, 255, 255), 5, 5)
                draw_text_with_shadow(screen,f"Attempts : {attempts} / 3", font, (255, 255, 255), 200, 5)

                pygame.display.flip()
                clock.tick(FPS)
                continue

        
        
        player.update(delta_time=min(dt, 0.016))
        
        world.check_stationary_platform_collisions(player)
        world.check_portal_collisions(player)


        # Handle falling
        if player.is_at_bottom():
            assets['sfx_fall'].set_volume(0.3)  # Lower volume for fall sound
            assets['sfx_fall'].play()
            player.rect.x, player.rect.y = levels[current_level]["player_pos"]
            
            attempts -= 1  # Increment attempts on fall
            if attempts <= 0:  # If player has fallen 3 times, reset level  
                current_level = current_level - 1 if current_level > 0 else 0
                load_level(current_level)
                attempts = 3  # Reset attempts after level reset
                
                

        # Handle win condition
        if world.check_win(player) and not transitioning:
            assets['sfx_win'].set_volume(0.4)  # Set appropriate volume for win sound
            assets['sfx_win'].play()
            transitioning = True
            transition_start_time = current_time
            attempts = 3  # Reset attempts on level completion

        screen.fill(BLACK)
        world.draw(screen)
        player.draw(screen)
        screen.blit(assets['lava'], (0, 830))
        

        
        draw_text_with_shadow(screen, f"Level: {current_level + 1}", font, (255, 255, 255), 5, 5)
        draw_text_with_shadow(screen,f"Attempts : {attempts} / 3", font, (255, 255, 255), 200, 5)

        

        
        pygame.display.flip()
        clock.tick(FPS)

    assets['sfx_bg'].stop()
    return

def credits_of_game(menu):
    clock = pygame.time.Clock()
    
    # Button data with "Back" centered at bottom
    credits_items = {
        "back": ("Back", (menu.screen_width // 2, 700))
    }

    buttons = menu.create_buttons(credits_items)

    while True:
        menu.draw_background()

        # Title
        menu.draw_text_with_shadow("CREDITS", menu.title_font, menu.colors["white"], (menu.screen_width // 2, 100))

        # Credit lines
        menu.draw_text_with_shadow("Graphics: Hammail", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 250), shadow_offset = (2, 2))
        menu.draw_text_with_shadow("Coding: Hammail", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 320), shadow_offset = (2, 2))
        menu.draw_text_with_shadow("Sounds: Hammail", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 390), shadow_offset = (2, 2))
        menu.draw_text_with_shadow("Documentation: Hammail", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 460), shadow_offset = (2, 2))

        # Draw back button
        menu.draw_buttons(buttons)

        pygame.display.flip()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                menu.exit_game()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for key, text, rect in buttons:
                    if rect.collidepoint((mx, my)):
                        if key == "back":
                            return  # Exit and go back to main menu

        clock.tick(60)
        
def help_about_game(menu):
    clock = pygame.time.Clock()
    
    # Button data with "Back" centered at bottom
    credits_items = {
        "back": ("Back", (menu.screen_width // 2, 700))
    }

    buttons = menu.create_buttons(credits_items)

    while True:
        menu.draw_background()

        # Title
        menu.draw_text_with_shadow("HELP", menu.title_font, menu.colors["white"], (menu.screen_width // 2, 100))

        # Credit lines
        menu.draw_text_with_shadow("- Controls: ", menu.heading_font, menu.colors["white"], (menu.screen_width // 2, 200), shadow_offset = (5, 5))
        menu.draw_text_with_shadow("1) Right and Left Arrow key for the movement. ", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 270), shadow_offset = (3, 3))
        menu.draw_text_with_shadow("2) Space bar for the jump.", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 340), shadow_offset = (3,3))
        menu.draw_text_with_shadow("- Goal: ", menu.heading_font, menu.colors["white"], (menu.screen_width // 2, 410), shadow_offset = (5, 5))
        menu.draw_text_with_shadow("1) Jump carefully through the platform.", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 480), shadow_offset = (3,3))
        menu.draw_text_with_shadow("2) Avoid falling in lava.", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 550), shadow_offset = (3,3))
        menu.draw_text_with_shadow("3) Aim to Reach next level door.", menu.button_font, menu.colors["white"], (menu.screen_width // 2, 620), shadow_offset = (3, 3))

        # Draw back button
        menu.draw_buttons(buttons)

        pygame.display.flip()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                menu.exit_game()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for key, text, rect in buttons:
                    if rect.collidepoint((mx, my)):
                        if key == "back":
                            return  # Exit and go back to main menu

        clock.tick(60)

if __name__ == "__main__":
    main()
