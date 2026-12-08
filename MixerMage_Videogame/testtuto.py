import math
import os
from os import listdir
from os.path import abspath, dirname, join
import random
import pygame

BASE_DIR = dirname(abspath(__file__))

pygame.init()
pygame.display.set_caption("Platformer")

width, height = 1900, 1100
fps = 60
player_speed = 5
GRAVITY = 1
FLOOR_Y = 400


window = pygame.display.set_mode((width, height))


class Player(pygame.sprite.Sprite):

    def __init__(self, x, y, target_height, image_path):
        super().__init__()
        raw_image = pygame.image.load(image_path).convert_alpha()
        orig_w, orig_h = raw_image.get_size()
        new_width = round(target_height * (orig_w / orig_h))

        self.image = pygame.transform.smoothscale(
            raw_image, (new_width, target_height)
        )
        self.rect = self.image.get_rect(topleft=(x, y))
        self.mask = pygame.mask.from_surface(self.image)

        self.x_speed = 0
        self.y_speed = 0
        self.direction = "right"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.dead = False

    def jump(self):
        if self.jump_count < 2:
            self.y_speed = -8
            self.jump_count += 1
            self.fall_count = 0

    def landed(self):
        self.fall_count = 0
        self.y_speed = 0
        self.jump_count = 0

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def move_left(self, speed):
        self.x_speed = -speed
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, speed):
        self.x_speed = speed
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0

    def loop(self, fps):
        self.y_speed += min(1, (self.fall_count / fps) * GRAVITY)
        self.move(self.x_speed, self.y_speed)
        self.fall_count += 1

        if self.rect.bottom >= FLOOR_Y:
            self.rect.bottom = FLOOR_Y
            self.landed()

    def draw(self, window):
        sprite = self.image
        if self.direction == "left":
            sprite = pygame.transform.flip(self.image, True, False)
        self.mask = pygame.mask.from_surface(sprite)
        window.blit(sprite, (self.rect.x, self.rect.y))


class FlyingEnemy(pygame.sprite.Sprite):

    def __init__(
        self, x, y, width, height, image_path, speed=4, detection_radius=2500
    ):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.pos = pygame.math.Vector2(x, y)
        self.speed = speed
        self.detection_radius = detection_radius
        self.direction = "left"

        raw_image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(raw_image, (width, height))
        self.mask = pygame.mask.from_surface(self.image)

    def follow_player(self, player_rect):
        enemy_center = pygame.math.Vector2(self.rect.center)
        player_center = pygame.math.Vector2(player_rect.center)
        direction_vec = player_center - enemy_center
        distance = direction_vec.length()

        if 0 < distance <= self.detection_radius:
            direction_vec = direction_vec.normalize()
            self.pos += direction_vec * self.speed

            if direction_vec.x > 0:
                self.direction = "right"
            elif direction_vec.x < 0:
                self.direction = "left"

        bob_offset = math.sin(pygame.time.get_ticks() * 0.005) * 0.5
        self.pos.y += bob_offset

        self.rect.x = round(self.pos.x)
        self.rect.y = round(self.pos.y)

    def check_collision(self, player):
        sprite = (
            pygame.transform.flip(self.image, True, False)
            if self.direction == "right"
            else self.image
        )
        self.mask = pygame.mask.from_surface(sprite)
        return pygame.sprite.collide_mask(self, player) is not None

    def update(self, player_rect):  # <-- Make sure this method is still here!
        self.follow_player(player_rect)

    def draw(self, win, offset_x=0):
        sprite = self.image
        if self.direction == "right":
            sprite = pygame.transform.flip(self.image, True, False)
        win.blit(sprite, (self.rect.x - offset_x, self.rect.y))


def get_background(name):
    image = pygame.image.load(
        join(BASE_DIR, "mixer_mage_assets", "backgorunds", name)
    ).convert_alpha()
    return image

game_over_path = join(
     BASE_DIR, "mixer_mage_assets", "menus", "GameOver.png"
    ) 
game_over_img = pygame.image.load(game_over_path).convert_alpha()

def draw(window, background, bunny_mage, dragonfly):
    window.blit(background, (0, 0))
    bunny_mage.draw(window)
    dragonfly.draw(window)
    pygame.display.update()
    
def draw(window, background, bunny_mage, dragonfly, font):
    window.blit(background, (0, 0))

    if not bunny_mage.dead:
        bunny_mage.draw(window)

    dragonfly.draw(window)

    def draw(window, background, bunny_mage, dragonfly, game_over_img):
        window.blit(background, (0, 0))

    if not bunny_mage.dead:
        bunny_mage.draw(window)

    dragonfly.draw(window)

    if bunny_mage.dead:
        # Center the Game Over image on the screen
        img_rect = game_over_img.get_rect(center=(width // 2, height // 3))
        window.blit(game_over_img, img_rect)

    pygame.display.update()

def movement(bunny_mage):
    keys = pygame.key.get_pressed()

    bunny_mage.x_speed = 0
    if keys[pygame.K_LEFT]:
        bunny_mage.move_left(player_speed)
    if keys[pygame.K_RIGHT]:
        bunny_mage.move_right(player_speed)


def main(window):
    clock = pygame.time.Clock()
    background = get_background("BG_colorless.png")
    game_over_path = join(
        BASE_DIR, "mixer_mage_assets", "menus", "GameOver.png"
    )
    game_over_img = pygame.image.load(game_over_path).convert_alpha()

    rabbit_path = join(
        BASE_DIR, "mixer_mage_assets", "Character", "Rabbit_WhiteMagic.png"
    )
    dragonfly_path = join(
        BASE_DIR, "mixer_mage_assets", "Character", "Dragonfly.png"
    )

    bunny_mage = Player(100, 100, 100, rabbit_path)
    dragonfly = FlyingEnemy(
        x=500, y=200, width=50, height=50, image_path=dragonfly_path, speed=3
    )

    run = True
    while run:
        clock.tick(fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            if event.type == pygame.KEYDOWN:
                if (
                    not bunny_mage.dead
                    and event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
                ):
                    bunny_mage.jump()
                elif bunny_mage.dead and event.key == pygame.K_r:
                    bunny_mage = Player(100, 100, 100, rabbit_path)
                    dragonfly = FlyingEnemy(
                        x=500,
                        y=200,
                        width=50,
                        height=50,
                        image_path=dragonfly_path,
                        speed=2,
                    )

        if run:
            if not bunny_mage.dead:
                movement(bunny_mage)
                bunny_mage.loop(fps)
                dragonfly.update(bunny_mage.rect)  # <-- Must be called every frame!

                if dragonfly.check_collision(bunny_mage):
                    bunny_mage.dead = True

            draw(window, background, bunny_mage, dragonfly, game_over_img)

    pygame.quit()



if __name__ == "__main__":
    main(window)
