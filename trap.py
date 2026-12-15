from pygame.sprite import Sprite
from area_effect import AreaEffect
import pygame

class Trap(Sprite):
    """A trap!"""

    def __init__(self, game, damage, effects = {"fire":0,"poison":0,"slowness":0}, image = "land_mine", centerpos = (50, 380)):
        """Initialize the enemy."""
        super().__init__()
        self.game = game
        self.effects = effects
        self.group = game.traps
        self.enemies = game.enemies
        self.image = pygame.image.load(f'images/traps/{image}.bmp')
        self.type = image

        self.rect = self.image.get_rect()
        self.rect.center = centerpos
        self.damage = damage
        self.enemies_hit = []


    def update(self):
        """Update the area effect."""
        if self.type != "heal_tower":
            if pygame.sprite.spritecollideany(self, self.enemies):
                for enemy in pygame.sprite.spritecollide(self, self.enemies, False):
                    #if not enemy in self.enemies_hit:
                    self._hit(enemy)
        else:
            self.heal_towers()

    def _hit(self, enemy):
        """When this hits an enemy."""
        if self.type == "land_mine":
            enemy.hit(self.damage, self.effects)
            effect = AreaEffect(self.game, 60, 4, {}, "explosion", self.rect.center)
            self.game.area_effects.add(effect)
            self.group.remove(self)
        elif self.type == "spiderweb":
            if enemy.slowness <= 1:
                enemy.hit(self.damage, self.effects)
            if enemy.type == "blaze":
                self.group.remove(self)

        #self.enemies_hit.append(enemy)

    def heal_towers(self):
        """Heal the tower in this item's range. (Only used if this item is a tower healer.)"""
        for tower in pygame.sprite.spritecollide(self, self.game.towers, False):
            tower.health = tower.maxhealth
        self.group.remove(self)