from pygame.sprite import Sprite
from pygame.rect import Rect
from random import randint
import pygame

class Item(Sprite):
    """An item held by an enemy!"""

    def __init__(self, projectiles, owner, type):
        """Initialize the enemy."""
        super().__init__()
        #self.game = game
        #self.settings = game.settings
        #self.group = game.enemies
        #self.screen = game.screen
        self.image = pygame.image.load(f'images/items/{type}.bmp')
        self.type = type
        self.projectiles = projectiles
        self.owner = owner
        self.duration = randint(120, 300)

        self.rect = self.image.get_rect()
        self.rect.midright = owner.rect.midleft
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.movement_phase = 0


    def update(self):
        """Update the enemy."""
        if self.type == "shield":
            if self.owner.x_direction == "left":
                self.rect.midright = self.owner.rect.midleft
            elif self.owner.x_direction == "right":
                self.rect.midleft = self.owner.rect.midright
        elif self.type == "bubble":
            self.rect.center = self.owner.rect.center
            self.duration -= 1
            if self.duration <= 0:
                self.owner.item = None

        projectiles = pygame.sprite.spritecollide(self, self.projectiles, True)
        for projectile in projectiles:
            if projectile.damage >= 10:
                self.owner.item = None

    def hit(self, damage, effects = {}):
        """When the item gets hit."""
        pass