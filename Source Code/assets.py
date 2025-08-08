import pygame
import os

def load_image(*args):
    return pygame.image.load(os.path.join(*args))

def load_assets():
    assets = {
        'idle_frames': [pygame.image.load(os.path.join("assets", "player",'idle',f"{i}.png")).convert_alpha() for i in range(7)],
        
        'run_frames': [pygame.image.load(os.path.join("assets", "player","run",f"{i}.png")).convert_alpha() for i in range(6)],

        'jump_frames': [pygame.image.load(os.path.join("assets", "player",'jump',f"{i}.png")).convert_alpha() for i in range(2)],
        'door': load_image("assets", "platform_steps", "door.png").convert_alpha(),
        'lava': pygame.transform.scale(load_image("assets", "backgrounds", "lava.png"), (900, 100)).convert_alpha(),
        'sfx_bg': pygame.mixer.Sound(os.path.join("assets", "sounds", "bg.mp3")),
        'sfx_jump': pygame.mixer.Sound(os.path.join("assets", "sounds", "jump.wav")),
        'sfx_fall': pygame.mixer.Sound(os.path.join("assets", "sounds", "fall.mp3")),
        'sfx_win': pygame.mixer.Sound(os.path.join("assets", "sounds", "win.mp3")),
        'sfx_teleport': pygame.mixer.Sound(os.path.join("assets", "sounds", "teleport.mp3")),

       
        
        # Backgrounds - Pre-scale them to screen size /here
        'backgrounds': {
            'grassy.png': pygame.transform.scale(load_image("assets", "backgrounds", 'grassy.png'), (900, 900)).convert(),
            'forest.jpg': pygame.transform.scale(load_image("assets", "backgrounds", 'forest.jpg'), (900, 900)).convert(),
            'grassy_moutain.png': pygame.transform.scale(load_image("assets", "backgrounds", 'grassy_moutain.png'), (900, 900)).convert(),
            'desert.jpg': pygame.transform.scale(load_image("assets", "backgrounds", 'desert.jpg'), (900, 900)).convert(),
            'dead_forest.png': pygame.transform.scale(load_image("assets", "backgrounds", 'dead_forest.png'), (900, 900)).convert(),
            'moutains.png': pygame.transform.scale(load_image("assets", "backgrounds", 'moutains.png'), (900, 900)).convert(),
            'city.png': pygame.transform.scale(load_image("assets", "backgrounds", 'city.png'), (900, 900)).convert(),
            'public_place.png': pygame.transform.scale(load_image("assets", "backgrounds", 'public_place.png'), (900, 900)).convert(),
            'green.png': pygame.transform.scale(load_image("assets", "backgrounds", 'green.png'), (900, 900)).convert(),
            'blue.png': pygame.transform.scale(load_image("assets", "backgrounds", 'blue.png'), (900, 900)).convert(),
            'gray.png': pygame.transform.scale(load_image("assets", "backgrounds", 'gray.png'), (900, 900)).convert(),
            'night_forest.png': pygame.transform.scale(load_image("assets", "backgrounds", 'night_forest.png'), (900, 900)).convert(),
            'blue_1.png': pygame.transform.scale(load_image("assets", "backgrounds", 'blue_1.png'), (900, 900)).convert(),
            'sandy.jpg': pygame.transform.scale(load_image("assets", "backgrounds", 'sandy.jpg'), (900, 900)).convert(),
            'sandy_mountain.png': pygame.transform.scale(load_image("assets", "backgrounds", 'sandy_mountain.png'), (900, 900)).convert(),
        },

        # Platform images - These will need to be scaled dynamically based on rect dimensions
        # So, load them unconverted and then scale/convert just once per unique size in World class
        'platform_steps': {
            'grass.png': load_image("assets", "platform_steps", 'grass.png'),
            'portal.png': load_image("assets", "platform_steps", "portal.png"),
            'sand.png': load_image("assets", "platform_steps", 'sand.png'),
            'stone.png': load_image("assets", "platform_steps", 'stone.png'),
            'snow.png': load_image("assets", "platform_steps", 'snow.png'),
            'metal.png': load_image("assets", "platform_steps", 'metal.png'),
            'stonycastle.png': load_image("assets", "platform_steps", 'stonycastle.png'),
            'dirt.png': load_image("assets", "platform_steps", 'dirt.png'),
            'pinky.png': load_image("assets", "platform_steps", 'pinky.png'),
            'choco.png': load_image("assets", "platform_steps", 'choco.png')
        }
    }
    return assets