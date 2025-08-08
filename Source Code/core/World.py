import pygame
import os

class World:
    def __init__(self, loaded_assets):
        self.stationary_platforms = []
        self.portals = []
        self.moving_platforms = []
        self.loaded_assets = loaded_assets
        self.level_bg = None
        self.win_point = None
        self.win_point_image = None

    def draw_debug(self, screen):
        for _, rect in self.stationary_platforms:
            pygame.draw.rect(screen, (255, 255, 0), rect, 2)

    def setup_portals(self, portals=None):
        self.portals = []
        if not portals:
            return

        portal_image = self.loaded_assets.get('platform_steps', {}).get('portal.png')
        if not portal_image:
            print("Warning: Portal image not found in assets")
            return


        
        
        portal_cache = {}

        for portal_data in portals:
            try:
                open_pos, close_pos, dimensions = portal_data

                if not all(isinstance(pos, (tuple, list)) and len(pos) >= 2 for pos in [open_pos, close_pos]):
                    print(f"Warning: Invalid portal positions: {open_pos}, {close_pos}")
                    continue

                if not isinstance(dimensions, (tuple, list)) or len(dimensions) < 2:
                    print(f"Warning: Invalid portal dimensions: {dimensions}")
                    continue

                w, h = dimensions
                open_portal = pygame.Rect(open_pos[0], open_pos[1], w, h)
                close_portal = pygame.Rect(close_pos[0], close_pos[1], w, h)
         
        

                key = (w, h)
                if key not in portal_cache:
                    portal_cache[key] = pygame.transform.scale(portal_image, (w, h)).convert_alpha()
                scaled_image = portal_cache[key]

                self.portals.append((scaled_image, [open_portal, close_portal, dimensions]))

            except Exception as e:
                print(f"Error setting up portal: {e}")

    def check_portal_collisions(self, player):

        for _, rects in self.portals:
            open_rect, close_rect, dim = rects

            if player.rect.colliderect(open_rect):

                self.loaded_assets['sfx_teleport'].play()
                player.rect.centerx = close_rect.x + (dim[0] // 2)
                player.rect.centery = close_rect.y + (dim[1] // 2)
                return  


    def setup_stationary_platform(self, platform_image=None, custom_steps=None):
        self.stationary_platforms = []
        if not custom_steps:
            return

        for x, y, w, h in custom_steps:
            rect = pygame.Rect(x, y, w, h)
            if w < 15 or h < 15:
                surface = pygame.Surface([w, h])
                surface.fill((0, 0, 0))  # Black for small platforms
            elif platform_image:
                surface = pygame.transform.scale(platform_image, (w, h)).convert_alpha()
            else:
                surface = pygame.Surface([w, h])
                surface.fill((0, 255, 0))  # Default green fallback
            self.stationary_platforms.append((surface, rect))



    def check_stationary_platform_collisions(self, player):
        player.ground_contact = False
        for _, platform_rect in self.stationary_platforms:
            if not player.rect.colliderect(platform_rect):
                continue

            if player.velocity_y >= 0 and player.rect.bottom <= platform_rect.top + player.velocity_y + 1:
                player.rect.bottom = platform_rect.top
                player.velocity_y = 0
                player.is_jumping = False
                player.ground_contact = True
                return

            elif player.velocity_y < 0 and player.rect.top >= platform_rect.bottom - abs(player.velocity_y) - 1:
                player.rect.top = platform_rect.bottom
                player.velocity_y = 0

            elif player.velocity_x > 0 and player.rect.right > platform_rect.left and player.rect.left < platform_rect.left:
                player.rect.right = platform_rect.left
                player.velocity_x = 0

            elif player.velocity_x < 0 and player.rect.left < platform_rect.right and player.rect.right > platform_rect.right:
                player.rect.left = platform_rect.right
                player.velocity_x = 0
   





    def create_level(self, level_data, win_dimensions, win_point_image=None):
        self.stationary_platforms = []
        self.portals = []
        self.moving_platforms = []
        self.win_point = None
        self.win_point_image = None
        self.level_bg = None

        if level_data and 'game_bg' in level_data:
            bg_name = level_data['game_bg']
            self.level_bg = self.loaded_assets.get('backgrounds', {}).get(bg_name)
            if not self.level_bg:
                print(f"Warning: Background '{bg_name}' not found in loaded assets")

        if win_point_image:
            self.win_point_image = pygame.transform.scale(win_point_image, win_dimensions).convert_alpha()

        if level_data:
            self.win_point = level_data.get('win')

            if 'stationary_platforms' in level_data and self.win_point:
                platforms = [list(p) for p in level_data['stationary_platforms']['pos']]
                platform_img_name = level_data['stationary_platforms']['img']
                platform_img = self.loaded_assets['platform_steps'].get(platform_img_name)
                self.setup_stationary_platform(platform_img, platforms)

            if 'portals' in level_data:
                self.setup_portals(level_data['portals']['pos'])


            return True
        

        return False

    def check_win(self, player):
        if not self.win_point:
            return False

        dx = player.rect.centerx - self.win_point[0]
        dy = player.rect.centery - self.win_point[1]
        if abs(dx) > 50 or abs(dy) > 50:
            return False
        return dx * dx + dy * dy < 2500


    def draw(self, screen): 
        if self.level_bg:
            screen.blit(self.level_bg, (0, 0))

        view_rect = screen.get_rect()
        for surface, rect in self.stationary_platforms:
            if view_rect.colliderect(rect):
                screen.blit(surface, rect)

        for surface, portal_data in self.portals:
            try:
                open_rect, close_rect, _ = portal_data
                screen.blit(surface, open_rect)
                screen.blit(surface, close_rect)

                # Draw RED circle for OPEN portal (entry)
                pygame.draw.circle(
                    screen,
                    (255, 0, 0),  # Red
                    open_rect.center,
                    5
                
                )

                # Draw ORANGE circle for CLOSE portal (exit)
                pygame.draw.circle(
                    screen,
                    (255, 165, 0),  # Orange
                    close_rect.center,
                    5
                    
                )

            except Exception as e:
                print(f"Error drawing portal: {e}")

        # print(self.win_point, self.win_point_image)
        if self.win_point and self.win_point_image:
            img_rect = self.win_point_image.get_rect(center=self.win_point)
            screen.blit(self.win_point_image, img_rect)
