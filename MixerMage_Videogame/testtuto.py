import os
import random
import math
import pygame
from os import listdir
from os.path import isfile, join
pygame.init()

pygame.display.set_caption("Platformer")

width, height = 1000, 800
fps = 60
player_speed = 5

window = pygame.display.set_mode((width, height))

class Player(pygame.sprite.Sprite):
    color = (255, 0, 0)
    
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.x_speed = 0
        self.y_speed = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        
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
        self.move(self.x_speed, self.y_speed)
        
    def draw(self, window):
        pygame.draw.rect(window, self.color, self.rect)
    

def get_background(name):
    image = pygame.image.load(join("mixer_mage_assets", "backgrounds", name))
    _, _, width, height = image.get_rect()
  
  def draw(window, background, bunny_mage):
      window.blit(background, (0, 0))
      
      bunny_mage.draw(window)
      
      pygame.display.update()
      
def movement(bunny_mage):
    keys = pygame.key.get_pressed()
    
    bunny_mage.x_speed = 0
    if keys[pygame.K_LEFT]:
        bunny_mage.move_left(player_speed)
    if keys [pygame.K_RIGHT]:
        bunny_mage.move_right(player_speed)
    
def main(window):
    clock = pygame.time.Clock()
    background = get_background("BG_colorless.png")
    
    bunny_mage = Player(100, 100, 50, 50)
    
    run = True
    while run:
        clock.tick(fps)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            
        bunny_mage.loop(fps)       
        movement(bunny_mage)
        draw(window, background, bunny_mage)
            
    pygame.quit()
    quit()


if __name__ == "__main__":
    main(window)