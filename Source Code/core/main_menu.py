import pygame
import sys
import os

class Menu:
    def __init__(self, screen, screen_width, screen_height, background_image=None):
        self.screen = screen
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Load background image if provided
        self.background = None
        if background_image:
            try:
                self.background = pygame.image.load(background_image)
                self.background = pygame.transform.scale(self.background, (screen_width, screen_height))
            except pygame.error:
                print(f"Could not load background image: {background_image}")

        # Colors
        self.colors = {
            "white": (255, 255, 255),
            "black": (0, 0, 0),
            "gray": (150, 150, 150),
            "hover": (169, 169, 169),
        }

        # Fonts
        pygame.font.init()
        self.title_font = pygame.font.Font(os.path.join("assets", "game_font.ttf"), 82)
        self.button_font = pygame.font.Font(None, 40)
        self.heading_font = pygame.font.Font(None, 60)

        # Menu storage
        self.menus = {}
        self.menu_stack = []

    def draw_background(self):
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(self.colors["black"])

    def draw_text_with_shadow(self, text, font, color, center, shadow_offset=(5, 5), shadow_color=(0, 0, 0)):
        shadow_surface = font.render(text, True, shadow_color)
        shadow_rect = shadow_surface.get_rect(center=(center[0] + shadow_offset[0], center[1] + shadow_offset[1]))
        self.screen.blit(shadow_surface, shadow_rect)

        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=center)
        self.screen.blit(text_surface, text_rect)

    def draw_text(self, text, font, color, center):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=center)
        self.screen.blit(surface, rect)
        return rect

    def create_buttons(self, button_data):
        buttons = []
        for key, data in button_data.items():
            if isinstance(data[1], (int, float)):
                text, y_pos = data
                x_pos = self.screen_width // 2
            else:
                text, (x_pos, y_pos) = data

            text_surf = self.button_font.render(text, True, self.colors["white"])
            text_rect = text_surf.get_rect(center=(x_pos, y_pos))
            padding = 20
            button_rect = pygame.Rect(0, 0, text_rect.width + padding * 2, text_rect.height + padding)
            button_rect.center = (x_pos, y_pos)
            buttons.append((key, text, button_rect))
        return buttons

    def draw_buttons(self, button_list):
        mouse_pos = pygame.mouse.get_pos()
        for key, text, rect in button_list:
            if rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, self.colors["hover"], rect)
                pygame.draw.rect(self.screen, self.colors["white"], rect, 2)
            else:
                pygame.draw.rect(self.screen, (0, 0, 0, 0), rect)
                pygame.draw.rect(self.screen, self.colors["gray"], rect, 2)
            self.draw_text(text, self.button_font, self.colors["white"], rect.center)

    def exit_game(self):
        pygame.quit()
        sys.exit()

    def define_menu(self, menu_name, title, button_data):
        """Define a menu by name with a title and button data."""
        self.menus[menu_name] = {
            "title": title,
            "button_data": button_data
        }

    def run_menu(self, menu_name):
        clock = pygame.time.Clock()
        self.menu_stack.append(menu_name)

        while self.menu_stack:
            current_menu = self.menu_stack[-1]
            menu = self.menus[current_menu]
            title = menu["title"]
            button_data = menu["button_data"]

            self.draw_background()
            self.draw_text_with_shadow(title, self.title_font, self.colors["white"], (self.screen_width // 2, 100))
            button_list = self.create_buttons(button_data)
            self.draw_buttons(button_list)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.exit_game()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    for key, text, rect in button_list:
                        if rect.collidepoint(mouse_pos):
                            if key == "exit":
                                self.exit_game()
                            elif key == "back":
                                self.menu_stack.pop()
                            elif key in self.menus:
                                self.menu_stack.append(key)
                            else:
                                return key

            clock.tick(60)





if __name__ == "__main__":
    
    import pygame
    import os
    import sys

    # Paste your Menu class definition here (the updated one with submenu support)


    # === Main Game Setup ===
    def main():
        pygame.init()
        screen_width, screen_height = 800, 600
        screen = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("Game Menu")

        # Initialize Menu
        menu = Menu(screen, screen_width, screen_height, background_image=os.path.join("assets", "backgrounds", "menu_bg.png"))

        # === Define Menus ===
        menu.define_menu("main", "Main Menu", {
            "start": ("Start Game", 200),
            "level_select": ("Choose Level", 280),
            "exit": ("Exit", 360),
        })

        menu.define_menu("level_select", "Select Level", {
            "level1": ("Level 1", 200),
            "level2": ("Level 2", 280),
            "back": ("Back", 360)
        })

        # === Run the Menu ===
        selected_option = menu.run_menu("main")

        # === Respond to Selection ===
        print(f"You selected: {selected_option}")
        if selected_option == "start":
            run_game()  # Replace this with your actual game loop
        elif selected_option == "level1":
            print("Level 1 loading...")
        elif selected_option == "level2":
            print("Level 2 loading...")

    def run_game():
        # Your main game logic goes here
        print("Game started!")
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            pygame.display.get_surface().fill((30, 30, 30))
            pygame.display.flip()

        pygame.quit()

    if __name__ == "__main__":
        main()
