from pygame.sprite import Sprite
import pygame

class AreaEffect(Sprite):
    """An area effect! (Like an explosion)"""

    def __init__(self, game, duration, damage, effects = {"fire":0,"poison":0,"slowness":0}, image = "explosion", centerpos = (50, 380)):
        """Initialize the enemy."""
        super().__init__()
        #self.game = game
        #self.settings = game.settings
        #self.group = game.enemies
        self.effects = effects
        self.duration = duration
        self.group = game.area_effects
        self.enemies = game.enemies
        self.image = pygame.image.load(f'images/effects/{image}.bmp')

        self.rect = self.image.get_rect()
        self.rect.center = centerpos
        self.damage = damage
        self.enemies_hit = []


    def update(self):
        """Update the area effect."""
        if pygame.sprite.spritecollideany(self, self.enemies):
            for enemy in pygame.sprite.spritecollide(self, self.enemies, False):
                if not enemy in self.enemies_hit:
                    self._hit(enemy)

        self.duration -= 1
        if self.duration <= 0:
            self.group.remove(self)

    def _hit(self, enemy):
        """When this hits an enemy."""
        enemy.hit(self.damage, self.effects)
        self.enemies_hit.append(enemy)