import pygame
import sys
import os
from core.main_menu import Menu
from compiled import main, credits_of_game, help_about_game , screen, WIDTH, HEIGHT

if not os.path.exists("WARNING.txt"):
    with open("WARNING.txt", "w") as f:
        f.write("""( IMPORTANT GAME WARNING )

This game's files are required for it to run properly.

- Do NOT delete, move, or rename any files in the game folder.
- Do NOT change or remove the 'assets' folder, images, or sounds.
- Do NOT edit the game's Python files unless you know exactly what you're doing.
- Any modification may cause the game to stop working or corrupt save data.

If you encounter issues, Redownload the game from GitHub.

""")
    

pygame.init()
# Create menu
menu = Menu(screen, WIDTH, HEIGHT, os.path.join("assets", "backgrounds", "menu_bg.png"))

# === Define Menus ===
menu.define_menu("main", "Jump Crisis", {
    "start": ("Start Game", 250),
    "level_select": ("Choose Level", 350),
    "help": ("Help", 450),
    "credits": ("Credits", 550),
    "exit": ("Exit", 650),
})
level_buttons = {"back": ("Back", (430, 800))}
# Create 20 level buttons in a 5x5 grid
for level in range(1, 21):
    row = (level - 1) // 5
    col = (level - 1) % 5
    x = 200 + (col * 130)  # Horizontal spacing of 100 pixels
    y = 250 + (row * 130)   # Vertical spacing of 100 pixels
    level_buttons[str(level)] = (str(level), (x, y))

menu.define_menu("level_select", "Select Level", level_buttons)

while True:
    selected_option = menu.run_menu("main")

    if selected_option == "start":
        main()  # Will return to this loop if user presses X

    # Replace the current credits option handling with:
    elif selected_option == "credits":
        credits_of_game(menu)
        selected_option = menu.run_menu("main")  # Return to main menu after credits

    elif selected_option == "exit":
        pygame.quit()
        sys.exit()
    elif selected_option.isdigit():  # Handles level "1" to "25"
        main(start_level=int(selected_option))
        
    elif selected_option == 'help':
        help_about_game(menu)
        
    elif selected_option == "back":
        continue  # Go back to main menu
