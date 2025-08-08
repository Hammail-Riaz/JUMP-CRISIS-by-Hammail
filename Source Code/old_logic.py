import pygame, os

class Player(pygame.sprite.Sprite):
    """A Player class for a 2D platformer game using Pygame.
    This class handles player movement, animation, collision detection, and physics.
    Attributes:
        width (int): Width of the player sprite
        height (int): Height of the player sprite
        idle_images (list): List of images for idle animation 
        walk_images (list): List of images for walking animation
        jump_images (list): List of images for jumping animation
        jump_sfx (Sound): Sound effect for jumping
        current_frame (int): Current animation frame index
        animation_speed (float): Speed of animation playback
        animation_timer (float): Timer for animation frames
        facing_right (bool): Direction player is facing
        image (Surface): Current displayed sprite
        rect (Rect): Collision rectangle
        image_rect (Rect): Rectangle for sprite rendering
        velocity_x (float): Horizontal velocity
        velocity_y (float): Vertical velocity 
        speed (float): Maximum movement speed
        acceleration (float): Movement acceleration
        deceleration (float): Movement deceleration
        jump_power (float): Initial jump velocity
        gravity (float): Gravity force applied
        terminal_velocity (float): Maximum falling speed
        is_jumping (bool): Whether player is jumping
        ground_contact (bool): Whether player is on ground
        coyote_time (int): Frames allowing jump after leaving platform
        coyote_duration (int): Maximum coyote time frames
    Example usage:
        # Initialize pygame and create screen
        pygame.init()
        screen = pygame.display.set_mode((900, 900))
        # Create player instance
            # Handle input
            # Update and draw
    """
    def __init__(self, x, y, width=40, height=60, idle_images=None, walk_images=None, jump_images=None):
        """Initialize the player sprite.
        Args:
            x (int): Initial x position
            y (int): Initial y position 
            width (int): Width of player sprite
            height (int): Height of player sprite
            idle_images (list): List of images for idle animation
            walk_images (list): List of images for walking animation
            jump_images (list): List of images for jumping animation"""
        super().__init__()
        # Player properties
        self.width = width
        self.height = height

        # Create default red rectangle if no images provided
        default_surface = pygame.Surface([self.width, self.height])
        default_surface.fill((255, 0, 0))
        
        # Store original images
        self.idle_images = [pygame.transform.scale(img, (self.width, self.height)) 
                           for img in (idle_images if idle_images else [default_surface])]
        self.walk_images = [pygame.transform.scale(img, (self.width, self.height)) 
                           for img in (walk_images if walk_images else self.idle_images)]
        self.jump_images = [pygame.transform.scale(img, (self.width, self.height)) 
                           for img in (jump_images if jump_images else self.idle_images)]
        
        self.jump_sfx = pygame.mixer.Sound(os.path.join("assets", "sounds", "jump.wav"))
        
        

        # Animation properties
        self.current_frame = 0
        self.animation_speed = 0.2
        self.animation_timer = 0
        self.facing_right = True
        
        self.image = self.idle_images[0].copy()
        
        # Create collision rect with adjusted size
        self.rect = pygame.Rect(x, y, self.width * 0.6, self.height * 0.8)
        self.image_rect = self.image.get_rect()

        # Movement properties
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 6.5
        self.acceleration = 0.5
        self.deceleration = 0.4
        self.jump_power = -15  # Slightly reduced jump power
        self.gravity = 0.8     # Increased gravity
        self.terminal_velocity = 16
        self.is_jumping = False
        self.ground_contact = False
        self.coyote_time = 0   # Add coyote time for better jump feel
        self.coyote_duration = 6  # Frames of coyote time

    def animate(self, delta_time):
        """Update player animation based on movement state.
        Args:
            delta_time (float): Time since last frame"""
        
        self.animation_timer += delta_time
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            
            if self.is_jumping or self.velocity_y < -1:
                images = self.jump_images
            elif abs(self.velocity_x) > 0.1:
                images = self.walk_images
            else:
                images = self.idle_images
                
            self.current_frame = (self.current_frame + 1) % len(images)
            self.image = images[self.current_frame].copy()
            
            if not self.facing_right:
                self.image = pygame.transform.flip(self.image, True, False)
            
            self.image_rect.size = self.image.get_size()

    def move(self):
        """Apply horizontal movement and handle screen boundaries."""
        self.rect.x += round(self.velocity_x)
        
        if self.rect.left < 0:
            self.rect.left = 0
            self.velocity_x = 0
        if self.rect.right > 900:
            self.rect.right = 900

    def apply_gravity(self):
        """Apply gravity and vertical movement physics."""
        if not self.ground_contact:
            # Smoother gravity application
            if self.velocity_y < 0:
                self.velocity_y += self.gravity * 0.85  # Less gravity while going up
            else:
                self.velocity_y += self.gravity  # Normal gravity while falling
                
        self.velocity_y = min(self.velocity_y, self.terminal_velocity)
        self.rect.y += round(self.velocity_y)
        
        if self.rect.bottom > 900:
            self.rect.bottom = 900
            self.velocity_y = 0
            self.is_jumping = False
            self.ground_contact = True
            self.coyote_time = self.coyote_duration

    def jump(self):
        """Make the player jump if conditions allow."""
        if (not self.is_jumping and self.ground_contact) or self.coyote_time > 0:
            self.jump_sfx.play()
            self.velocity_y = self.jump_power
            self.is_jumping = True
            self.ground_contact = False
            self.coyote_time = 0

    def update(self, delta_time=1/60):
        """Update player state, handle input and physics.
        Args:
            delta_time (float): Time since last frame"""
        keys = pygame.key.get_pressed()
        
        current_acceleration = self.acceleration * delta_time * 60
        current_deceleration = self.deceleration * delta_time * 60
        current_speed = self.speed * delta_time * 60
        
        # Update coyote time
        if not self.ground_contact:
            self.coyote_time = max(0, self.coyote_time - 1)
        
        if keys[pygame.K_LEFT]:
            self.velocity_x = max(self.velocity_x - current_acceleration, -current_speed)
            self.facing_right = False
        elif keys[pygame.K_RIGHT]:
            self.velocity_x = min(self.velocity_x + current_acceleration, current_speed)
            self.facing_right = True
        else:
            if self.velocity_x > 0:
                self.velocity_x = max(0, self.velocity_x - current_deceleration)
            elif self.velocity_x < 0:
                self.velocity_x = min(0, self.velocity_x + current_deceleration)
            
        if keys[pygame.K_SPACE]:
            self.jump()
            
        self.ground_contact = False  # Reset ground contact each frame
        self.move()
        self.apply_gravity()
        self.animate(delta_time)

    def draw(self, screen):
        """Draw the player sprite.
            Args:
            screen (Surface): Pygame surface to draw on"""
        self.image_rect.centerx = self.rect.centerx
        self.image_rect.bottom = self.rect.bottom
        screen.blit(self.image, self.image_rect)

    def debug_draw(self, screen):
        
    
        """Draw collision and sprite rectangles for debugging.
        Args:
            screen (Surface): Pygame surface to draw on
        """
        pygame.draw.rect(screen, (255, 0, 0), self.rect, 2)
        pygame.draw.rect(screen, (0, 0, 255), self.image_rect, 2)

    def is_at_bottom(self):
        """Check if player is at bottom of screen.
            Returns:
                bool: True if at bottom, False otherwise"""
        return self.rect.bottom >= 900
    

class World:
    """A game world management class for a 2D platformer game.
    This class handles platform creation, collision detection, and win conditions for a 2D platformer.
    It manages the game world's platforms, win points, and background elements.
    Attributes:
        platform_list (list): List of tuples containing (surface, rect) for each platform
        win_point (tuple): (x,y) coordinates of the level's win condition point
        win_point_image (Surface): Optional pygame Surface for the win point sprite
        background (Surface): Optional pygame Surface for the level background (you can use image also)
    Example Usage:
        # In main game loop:
        world = World()
        # Load level data
        level_data  = {
        # level 1
        'background': load_image("assets", "backgrounds", 'grassy.png'),
        'platforms': [

            [100,800 ,140 ,50],
            [300,700 ,50 ,50],
            [400,620 ,50 ,50],
            [500,550 ,50 ,50],
            [650,500 ,150 ,30],
            [400,390 ,100 ,10],
            [0 ,250 ,300 ,30],
            [450,100 ,450, 50 ]

        ],
        'win': (850, 50), 
        'platform_image' : load_image("assets", "platform_steps", 'grass.png'),
        "player_new_pos" : (120, 700)

    }
        # Create level
        platform_img = pygame.image.load('platform.png')
        win_img = pygame.image.load('flag.png') 
        world.create_level(level_data, platform_img, win_img)
        # Game loop
        while running:
            # Update
            world.check_collision(player)
            if world.check_win(player):
                # Handle win condition
                pass
            # Draw
            world.draw(screen)
        Note: This is the basic example template code with regards to this class. it also has capability to use it in custom function or logic to create a complex level or game leveling system or world.
    """

    def __init__(self):
        """Initialize Player instance.
        This method initializes a new Player object with an empty list 
        to store platforms.
        Attributes:
            platform_list (list): A list to store platform objects that the player
                can interact with.
        """

        self.platform_list = []
        
        
    def draw_debug(self, screen):
        """
        Draw debug rectangles around platforms for visual debugging.
        Args:
            screen: The pygame display surface to draw on.
        This method draws yellow rectangles with a width of 2 pixels around each platform 
        in the platform_list to help visualize collision boundaries during development.
        """
        
        for _, rect in self.platform_list:
            pygame.draw.rect(screen, (255, 255, 0), rect, 2)
    
    def setup_parkour(self, platform_image=None, custom_steps=None, platform_dimensions=(150, 20)):
        """
        Sets up the parkour course by creating a list of platforms.
        This method initializes the platforms for the parkour course, either using custom steps provided
        or creating a default course. Each platform can be customized with an image and dimensions.
        Args:
            platform_image (pygame.Surface, optional): Image to be used for platforms. If None, green rectangles are used.
            custom_steps (list, optional): List of platform positions and dimensions. Each step can be:
                - [x, y, width, height]: Full platform specification
                - [x, y]: Position only, using default platform dimensions
                If None, a default course layout is used.
            platform_dimensions (tuple, optional): Default width and height for platforms (width, height).
                Defaults to (150, 20).
        Returns:
            None
        Attributes modified:
            platform_list: List of tuples containing (platform_image, platform_rect) for each platform.
        Example:
            # Create default course
            setup_parkour()
            # Create custom course with specific platform dimensions
            custom_steps = [[100, 500], [300, 400, 200, 30]]
            setup_parkour(platform_image=my_image, custom_steps=custom_steps, platform_dimensions=(100, 20))
        """


        platform_width = platform_dimensions[0]
        platform_height = platform_dimensions[1]
        # base_platform = [350, 800, 200, platform_height]
        # parkour_steps = [base_platform]
        parkour_steps = []
        
        if custom_steps:
            formatted_steps = []
            for step in custom_steps:
                if len(step) >= 4:  # If step contains x, y, width, height
                    formatted_steps.append(step)
                elif len(step) >= 2:  # If step contains only x, y
                    formatted_steps.append([step[0], step[1], platform_width, platform_height])
            parkour_steps.extend(formatted_steps)
        else:
            parkour_steps.extend([
                [200, 700, platform_width, platform_height],
                [550, 600, platform_width, platform_height],
                [150, 500, platform_width, platform_height],
                [500, 400, platform_width, platform_height],
                [250, 300, platform_width, platform_height],
                [600, 200, platform_width, platform_height],
                [300, 100, platform_width, platform_height],
            ])
            
        self.platform_list = []
        for x, y, w, h in parkour_steps:
            rect = pygame.Rect(x, y, w, h)
            if platform_image:
                scaled_image = pygame.transform.scale(platform_image, (w, h))
            else:
                scaled_image = pygame.Surface([w, h])
                scaled_image.fill((0, 255, 0))
            self.platform_list.append((scaled_image, rect))
            
    def check_collision(self, player):
        """
        Checks and handles collisions between the player and all platforms in the game.
        This method detects collisions in both vertical and horizontal directions and
        resolves them by adjusting the player's position and velocity accordingly.
        Args:
            player: The player object that contains rect, velocity, and state properties
                    needed for collision detection and response.
        Returns:
            None
        Notes:
            - Vertical collisions are prioritized over horizontal ones
            - For top collisions (landing), updates player's jumping and ground contact states
            - Bottom collisions occur when player hits platform from below
            - Horizontal collisions prevent player from moving through platforms from sides
            - All collisions reset the respective velocity component (x or y) to 0
        """

        for _, platform in self.platform_list:
            if player.rect.colliderect(platform):
                # Calculate overlap amounts
                bottom_overlap = player.rect.bottom - platform.top
                top_overlap = platform.bottom - player.rect.top
                
                # Vertical collision handling
                if player.velocity_y > 0 and bottom_overlap <= player.velocity_y + 1:
                    # Landing on platform
                    player.rect.bottom = platform.top
                    player.velocity_y = 0
                    player.is_jumping = False
                    player.ground_contact = True
                    return
                
                elif player.velocity_y < 0 and top_overlap <= abs(player.velocity_y):
                    # Hitting platform from below
                    player.rect.top = platform.bottom
                    player.velocity_y = 0
                
                # Horizontal collision handling
                if abs(player.rect.centery - platform.centery) < platform.height // 2:
                    if player.velocity_x > 0 and player.rect.right > platform.left:
                        player.rect.right = platform.left
                        player.velocity_x = 0
                    elif player.velocity_x < 0 and player.rect.left < platform.right:
                        player.rect.left = platform.right
                        player.velocity_x = 0

                        
    def create_level(self, level_data, platform_image=None, win_point_image=None, win_dimensions=(40, 40)):
        """
        Creates a new level based on provided level data.
        This method sets up a game level with platforms and a win point, optionally including background
        and win point images.
        Args:
            level_data (dict): Dictionary containing level configuration with the following keys:
                - 'platforms': List of platform definitions, each either:
                    - dict with 'x', 'y' and optional 'width', 'height' keys
                    - list/tuple of [x, y] or [x, y, width, height]
                - 'win': Coordinates for the win point
                - 'background' (optional): Background image surface
            platform_image (pygame.Surface, optional): Image to use for platforms. Defaults to None.
            win_point_image (pygame.Surface, optional): Image to use for win point. Defaults to None.
            win_dimensions (tuple, optional): Dimensions (width, height) for win point. Defaults to (40, 40).
        Returns:
            bool: True if level was successfully created, False otherwise.
        Note:
            - Platforms default to 150x20 pixels if dimensions not specified
            - Background is scaled to 900x900 pixels
            - If background image loading fails, creates black background
            - If win point image loading fails, sets win_point_image to None
        """

        # Reset level attributes
        self.win_point = None
        self.win_point_image = None
        self.background = None
        
        # Pre-process background
        if level_data and 'background' in level_data:
            try:
                self.background = pygame.transform.scale(
                    level_data['background'], 
                    (900, 900)
                ).convert()
            except Exception:
                self.background = pygame.Surface((900, 900))
                self.background.fill((0, 0, 0))
            
        # Pre-process win point image
        if win_point_image:
            try:
                self.win_point_image = pygame.transform.scale(
                    win_point_image, 
                    win_dimensions
                ).convert_alpha()
            except Exception:
                self.win_point_image = None
        
        # Process level data
        if level_data and 'platforms' in level_data and 'win' in level_data:
            # Convert platform data to standard format
            platforms = []
            for p in level_data['platforms']:
                if isinstance(p, dict):
                    # Extract values with defaults for width/height
                    platform = [
                        p['x'],
                        p['y'],
                        p.get('width', 150),
                        p.get('height', 20)
                    ]
                elif isinstance(p, (list, tuple)):
                    # Handle list format with optional width/height
                    platform = list(p)
                    if len(platform) < 4:
                        platform.extend([150, 20][len(platform)-2:])
                platforms.append(platform)
            
            self.setup_parkour(platform_image, platforms)
            self.win_point = level_data['win']
            return True
            
        return False

    def check_win(self, player):
        """
        Check if the player has reached the win point.
        Args:
            player: The player object containing position information via rect attribute.
        Returns:
            bool: True if player is within 50 pixels of the win point, False otherwise.
                Always returns False if win_point is not set.
        Note:
            Uses squared distance calculation for efficiency (avoiding square root).
            Win condition is triggered when player is within a 50-pixel radius of win point.
        """


        if not self.win_point:
            return False
            
        # Using squared distance to avoid sqrt calculation
        win_x, win_y = self.win_point
        dx = player.rect.centerx - win_x
        dy = player.rect.centery - win_y
        return (dx * dx + dy * dy) < 2500  # 50*50 = 2500

    def draw(self, screen):
        """
        Draw the game level to the screen.
        This method handles the rendering of all level elements including:
        - Background image or color
        - Platforms
        - Win point (goal) with either custom image or default circle
        Args:
            screen: pygame.Surface object representing the game screen to draw on
        Returns:
            None
        Note:
            - If no background image is set, defaults to black background
            - Platforms are drawn using pre-rendered surfaces for efficiency
            - Win point uses custom image if available, otherwise draws gold circle
        """


        # Draw background
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            screen.fill((0, 0, 0))
            
        # Draw platforms efficiently
        for surface, rect in self.platform_list:
            screen.blit(surface, rect)
            
        # Draw win point
        if self.win_point:
            if self.win_point_image:
                img_rect = self.win_point_image.get_rect(center=self.win_point)
                screen.blit(self.win_point_image, img_rect)
            else:
                # Fallback to simple circle
                pygame.draw.circle(screen, (255, 215, 0), self.win_point, 10)

"""
How to use level-related World methods in main game loop:

# Load level assets
bg_image = pygame.image.load('background.png')
platform_img = pygame.image.load('platform.png') 
win_img = pygame.image.load('win_point.png')

# Create level data
level_data = {
    'background': bg_image,
    'platforms': [
        [200, 700],  # First platform
        [400, 600],  # Second platform
        [600, 500]   # Third platform
    ],
    'win': (600, 450)  # Win point position, 
    "player_new_pos" : (150, 600)
}

# Create world and load level
world = World()
world.create_level(level_data, platform_img, win_img)

# Game loop
while running:
    # Update game state
    player.update()
    world.check_collision(player)
    
    # Check win condition
    if world.check_win(player):
        print("Level Complete!")
        # Load next level or end game
    
    # Draw everything
    world.draw(screen)
    player.draw(screen)
    pygame.display.flip()
"""
# import pygame, os
# class World:
#     def __init__(self):
#         self.stationay_platforms = []
#         self.portals = []
#         self.moving_platforms = [] # i will work on it later
#         self.teleport_sfx = pygame.mixer.Sound(os.path.join('assets',"sounds", "teleport.mp3"))
        
        
#     def draw_debug(self, screen):
#         for _, rect in self.stationay_platforms:
#             pygame.draw.rect(screen, (255, 255, 0), rect, 2)

#     def setup_portals(self, portal_image=None, portals=None):


#         all_portals = []
        
#         if portals:
#             for portal in portals:
#                 all_portals.append(portal)
                    
#         self.portals = []
#         for open, close, dim in portals:
#             w, h = dim[0], dim[1]
#             open_portal = pygame.Rect(open[0], open[1], w, h)
#             close_portal = pygame.Rect(close[0], close[1],w, h)
#             if portal_image:
#                 scaled_image = pygame.transform.scale(portal_image, (w, h))
            
#             self.portals.append((scaled_image, [open_portal, close_portal, dim]))
        
#     def check_portal_collisions(self, player):
#         for _, rect in self.portals:
#                 open = rect[0]
#                 close = rect[1]
#                 dim = rect[2]
#                 if player.rect.colliderect(open):
#                     self.teleport_sfx.play()
#                     x,y = close.x, close.y
#                     player.rect.x, player.rect.y = (x + dim[0]) // 1.3 , y + dim[1] // 1.3
                    
#     def setup_stationary_platform(self, platform_image=None, custom_steps=None, platform_dimensions=(150, 20)):
        
#         platform_width = platform_dimensions[0]
#         platform_height = platform_dimensions[1]

#         platform_steps = []
        
#         if custom_steps:
#             formatted_steps = []
#             for step in custom_steps:
#                 if len(step) >= 4:  # If step contains x, y, width, height
#                     formatted_steps.append(step)
                
#             platform_steps.extend(formatted_steps)
        
#         self.stationay_platforms = []
#         for x, y, w, h in platform_steps:
#             rect = pygame.Rect(x, y, w, h)
#             if platform_image:
#                 scaled_image = pygame.transform.scale(platform_image, (w, h))
#             elif x < 11 or y < 11:
#                 scaled_image = pygame.Surface([w, h])
#                 scaled_image.fill((0, 255, 0))
#             self.stationay_platforms.append((scaled_image, rect))
            
#     def check_stationary_platform_collisions(self, player):
#         for _, platform in self.stationay_platforms:

#             if player.rect.colliderect(platform):
#                 # Calculate overlap amounts
#                 bottom_overlap = player.rect.bottom - platform.top
#                 top_overlap = platform.bottom - player.rect.top
                
#                 # Vertical collision handling
#                 if player.velocity_y > 0 and bottom_overlap <= player.velocity_y + 1:
#                     # Landing on platform
#                     player.rect.bottom = platform.top
#                     player.velocity_y = 0
#                     player.is_jumping = False
#                     player.ground_contact = True
#                     return
                
#                 elif player.velocity_y < 0 and top_overlap <= abs(player.velocity_y):
#                     # Hitting platform from below
#                     player.rect.top = platform.bottom
#                     player.velocity_y = 0
                
#                 # Horizontal collision handling
#                 if abs(player.rect.centery - platform.centery) < platform.height // 2:
#                     if player.velocity_x > 0 and player.rect.right > platform.left:
#                         player.rect.right = platform.left
#                         player.velocity_x = 0
#                     elif player.velocity_x < 0 and player.rect.left < platform.right:
#                         player.rect.left = platform.right
#                         player.velocity_x = 0

                        
#     def create_level(self, level_data, win_dimensions,win_point_image=None):

#         # Reset level attributes
#         self.win_point = None
#         self.win_point_image = None
#         self.level_bg = None
        
#         # Pre-process background
#         if level_data and 'game_bg' in level_data:
#             self.level_bg = pygame.transform.scale(
#                 level_data['game_bg'], 
#                 (900, 900)
#             ).convert()
            
#         # Pre-process win point image
#         if win_point_image:
#             self.win_point_image = pygame.transform.scale(
#                 win_point_image, 
#                 win_dimensions
#             ).convert_alpha()
            
#         # Process level data
#         if level_data:
#             self.win_point = level_data['win']

#             if 'stationary_platforms' in level_data and 'win' in level_data:
#                 # Convert platform data to standard format
#                 platforms = []
#                 for x,y,w,h in level_data['stationary_platforms']['pos']:        
#                     platform = [x,y,w,h]
#                     platforms.append(platform)
                
#                 self.setup_stationary_platform(level_data['stationary_platforms']['img'], platforms)
            
#             if 'portals' in level_data:
#                 portals = level_data['portals']['pos']
#                 self.setup_portals(level_data['portals']['img'], portals)
    
#             return True
#         return False

#     def check_win(self, player):
#         """
#         Check if the player has reached the win point.
#         Args:
#             player: The player object containing position information via rect attribute.
#         Returns:
#             bool: True if player is within 50 pixels of the win point, False otherwise.
#                 Always returns False if win_point is not set.
#         Note:
#             Uses squared distance calculation for efficiency (avoiding square root).
#             Win condition is triggered when player is within a 50-pixel radius of win point.
#         """


#         if not self.win_point:
#             return False
            
#         # Using squared distance to avoid sqrt calculation
#         win_x, win_y = self.win_point
#         dx = player.rect.centerx - win_x
#         dy = player.rect.centery - win_y
#         return (dx * dx + dy * dy) < 2500  # 50*50 = 2500

#     def draw(self, screen):
#         # Draw background
#         if self.level_bg:
#             screen.blit(self.level_bg, (0, 0))
            
#         # Draw platforms efficiently
#         for surface, rect in self.stationay_platforms:
#             screen.blit(surface, rect)

#         # Draw portal
#         for surface, rect in self.portals:
#             screen.blit(surface, rect[0])
#             screen.blit(surface,rect[1])
            
#         # Draw win point
#         if self.win_point:
#             if self.win_point_image:
#                 img_rect = self.win_point_image.get_rect(center=self.win_point)
#                 screen.blit(self.win_point_image, img_rect)