from pygame.sprite import Sprite
import pygame
from area_effect import AreaEffect

class Projectile(Sprite):
    """A projectile!"""

    def __init__(self, game, damage, target, effects = {"fire":0,"poison":0,"slowness":0,"frozen":0}, speed = 1, hit_effect = None, image = "arrow", centerpos = (50, 380)):
        """Initialize the enemy."""
        super().__init__()
        self.game = game
        #self.settings = game.settings
        #self.group = game.enemies
        self.effects = effects
        self.hit_effect = hit_effect
        self.group = game.projectiles
        self.enemies = game.enemies
        self.damage_type = image
        self.image = pygame.image.load(f'images/projectiles/{image}.bmp')

        self.rect = self.image.get_rect()
        self.rect.center = centerpos
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.target = target
        self.slope = (self.rect.centery - target.rect.centery / self.rect.centerx - target.rect.centerx)
        self.directionx = (self.rect.centerx - target.rect.centerx)
        self.directiony = (self.rect.centery - target.rect.centery)

        self.speed = speed
        self.damage = damage


    def update(self):
        """Update the projectile."""
        self._move_projectile()
        if "hit_all" in self.effects:
            print("Make this: 'Hit all projectiles'")
        else:
            if pygame.sprite.collide_rect(self, self.target):
                self._hit()
        self._check_offscreen()

    def _hit(self):
        """When the projectile hits the enemy."""
        self.target.hit(self.damage, self.effects, self.damage_type)
        if self.hit_effect != None:
            match self.hit_effect:
                case "explode":
                    effect = AreaEffect(self.game, 30, 1, {"fire":60}, "explosion", self.target.rect.center)
                    self.game.area_effects.add(effect)

        self.group.remove(self)

    def _move_projectile(self):
        """Move the projectile toward the target."""
        self.x -= (self.directionx / 30) * self.speed
        self.y -= (self.directiony / 30) * self.speed

        self.rect.x = self.x
        self.rect.y = self.y

    def _check_offscreen(self):
        """Check if the projectile is offscreen."""
        if self.rect.right < 0 or self.rect.left > self.game.screen_rect.width or self.rect.bottom < 0 or self.rect.top > self.game.screen_rect.height:
            self.group.remove(self)