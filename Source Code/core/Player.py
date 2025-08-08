
import pygame
import os

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, width=40, height=60, idle_images=None, walk_images=None, jump_images=None):
        from assets import load_assets
        self.sounds = load_assets()
        super().__init__()
        self.width = width
        self.height = height

        default_surface = pygame.Surface([self.width, self.height])
        default_surface.fill((255, 0, 0))

        self.idle_images = [pygame.transform.scale(img, (self.width, self.height))
                            for img in (idle_images if idle_images else [default_surface])]
        self.walk_images = [pygame.transform.scale(img, (self.width, self.height))
                            for img in (walk_images if walk_images else self.idle_images)]
        self.jump_images = [pygame.transform.scale(img, (self.width, self.height))
                            for img in (jump_images if jump_images else self.idle_images)]

        # Preload jump sound to avoid stutter
        self.jump_sfx = pygame.mixer.Sound(os.path.join("assets", "sounds", "jump.wav"))
        self.jump_sfx.set_volume(0.5)

        self.current_frame = 0
        self.animation_speed = 0.2
        self.animation_timer = 0
        self.facing_right = True
        self.image = self.idle_images[0]
        self.image_rect = self.image.get_rect()

        self.rect = pygame.Rect(x, y, int(self.width * 0.6), int(self.height * 0.8))

        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 6.5
        self.acceleration = 0.5
        self.deceleration = 0.4
        self.jump_power = -15
        self.gravity = 0.8
        self.terminal_velocity = 16
        self.is_jumping = False
        self.ground_contact = False
        self.coyote_time = 0
        self.coyote_duration = 6

    def animate(self, delta_time):
        base_speed = 0.3
        max_speed = 0.12
        velocity_norm = min(abs(self.velocity_x) / self.speed, 1)
        self.animation_speed = base_speed - (base_speed - max_speed) * velocity_norm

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
            self.image = images[self.current_frame]
            if not self.facing_right:
                self.image = pygame.transform.flip(self.image, True, False)

            self.image_rect.size = self.image.get_size()

    def move(self):
        self.rect.x += int(self.velocity_x)
        if self.rect.left < 0:
            self.rect.left = 0
            self.velocity_x = 0
        if self.rect.right > 900:
            self.rect.right = 900

    def apply_gravity(self):
        if not self.ground_contact:
            if self.velocity_y < 0:
                self.velocity_y += self.gravity * 0.85
            else:
                self.velocity_y += self.gravity

        self.velocity_y = min(self.velocity_y, self.terminal_velocity)
        self.rect.y += round(self.velocity_y)

        if self.rect.bottom > 900:
            self.rect.bottom = 900
            self.velocity_y = 0
            self.is_jumping = False
            self.ground_contact = True
            self.coyote_time = self.coyote_duration

    def jump(self):
        if (not self.is_jumping and self.ground_contact) or self.coyote_time > 0:
            self.jump_sfx.play()
            self.velocity_y = self.jump_power
            self.is_jumping = True
            self.ground_contact = False
            self.coyote_time = 0

    def update(self, delta_time=1/60):
        keys = pygame.key.get_pressed()

        # Adjust physics to actual delta time
        dt_scale = delta_time * 60
        current_accel = self.acceleration * dt_scale
        current_decel = self.deceleration * dt_scale
        max_speed = self.speed * dt_scale

        if not self.ground_contact:
            self.coyote_time = max(0, self.coyote_time - 1)

        if keys[pygame.K_LEFT]:
            self.velocity_x = max(self.velocity_x - current_accel, -max_speed)
            self.facing_right = False
        elif keys[pygame.K_RIGHT]:
            self.velocity_x = min(self.velocity_x + current_accel, max_speed)
            self.facing_right = True
        else:
            # Smooth deceleration using linear interpolation
            if abs(self.velocity_x) < 0.1:
                self.velocity_x = 0
            else:
                self.velocity_x *= 0.85

        if keys[pygame.K_SPACE]:
            self.jump()

        self.ground_contact = False
        self.move()
        self.apply_gravity()
        self.animate(delta_time)

    def draw(self, screen):
        self.image_rect.centerx = self.rect.centerx
        self.image_rect.bottom = self.rect.bottom
        screen.blit(self.image, self.image_rect)

    def debug_draw(self, screen):
        pygame.draw.rect(screen, (255, 0, 0), self.rect, 2)
        pygame.draw.rect(screen, (0, 0, 255), self.image_rect, 2)

    def is_at_bottom(self):
        return self.rect.bottom >= 900

