from pygame.sprite import Sprite
from pygame.rect import Rect
from item import Item
import pygame
from random import randint
from range import Range
from projectile import Projectile

class Enemy(Sprite):
    """An enemy!"""

    def __init__(self, game, type = "zombie", pos = (50, 380), item = "Random"):
        """Initialize the enemy."""
        super().__init__()
        self.game = game
        self.settings = game.settings
        self.health_modifier = self.settings.enemy_health_modifier * self.game.enemy_health_modifier
        self.speed_modifier = self.settings.enemy_speed_modifier * self.game.enemy_speed_modifier
        self.value_modifier = self.settings.enemy_value_modifier * self.game.enemy_value_modifier
        self.damage_modifier = self.settings.enemy_damage_modifier
        self.group = game.enemies
        self.towers = game.towers
        self.screen = game.screen
        self.target = None
        self.not_moving = False
        self.dead = False
        self.attack_cooldown = 0
        if type != "random":
            self.type = type
        else:
            if self.game.wave < 25:
                randomtype = randint(1, 81)
                if randomtype <= 32:
                    self.type = "zombie"
                elif randomtype <= 48:
                    self.type = "skeleton"
                elif randomtype <= 56:
                    self.type = "miner"
                elif randomtype <= 64:
                    self.type = "blaze"
                elif randomtype <= 72:
                    self.type = "frozen"
                elif randomtype <= 75:
                    self.type = "digger"
                elif randomtype <= 77:
                    self.type = "catapult"
                else:
                    self.type = "ninja"
            else:
                randomtype = randint(1, 82)
                if randomtype <= 20:
                    self.type = "zombie"
                elif randomtype <= 40:
                    self.type = "skeleton"
                elif randomtype <= 50:
                    self.type = "miner"
                elif randomtype <= 59:
                    self.type = "blaze"
                elif randomtype <= 68:
                    self.type = "frozen"
                elif randomtype <= 73:
                    self.type = "digger"
                elif randomtype <= 77:
                    self.type = "catapult"
                else:
                    self.type = "ninja"

        self.image = pygame.transform.flip(pygame.image.load(f'images/enemies/{self.type}.bmp'), True, False)
        self.fire_image = pygame.image.load(f'images/effects/fire.bmp')
        self.frozen_image = pygame.image.load(f'images/effects/frozen.bmp')

        match self.type:
            # Enemy type stats
            case "zombie":
                self.speed = 1.5
                self.damage = 1
                self.health = 5
                self.value = 10
                self.arrow_weakness = 1
                self.fire_weakness = 1
                self.ice_weakness = 1
                self.special_move = None
            case "skeleton":
                self.speed = 2
                self.damage = 1
                self.health = 3.5
                self.value = 10
                self.arrow_weakness = 1
                self.fire_weakness = 1
                self.ice_weakness = 1
                self.special_move = None
            case "miner":
                self.speed = 1
                self.damage = 1
                self.health = 7
                self.value = 50
                self.arrow_weakness = 1
                self.fire_weakness = 1
                self.ice_weakness = 1
                self.special_move = "mine"
                self.mine_cooldown_multiplier = (randint(7, 10) / 10)
            case "digger":
                self.speed = 1
                self.damage = 1
                self.health = 6
                self.value = 60
                self.arrow_weakness = 1.25
                self.fire_weakness = 1
                self.ice_weakness = 1
                self.special_move = "dig"
            case "ninja":
                self.speed = 7
                self.damage = 1
                self.health = 1
                self.value = 70
                self.arrow_weakness = 1
                self.fire_weakness = 1
                self.ice_weakness = 1
                self.special_move = None
            case "blaze":
                self.speed = 1.5
                self.damage = 1
                self.health = 6
                self.value = 35
                self.arrow_weakness = 1
                self.fire_weakness = -1
                self.ice_weakness = 2
                self.special_move = None
            case "frozen":
                self.speed = 1
                self.damage = 1
                self.health = 8
                self.value = 20
                self.arrow_weakness = 1
                self.fire_weakness = 1.5
                self.ice_weakness = 0
                self.special_move = None
            case "catapult":
                self.speed = 0.5
                self.damage = 3
                self.health = 14
                self.value = 75
                self.arrow_weakness = 0.2
                self.fire_weakness = 2
                self.ice_weakness = 2
                self.special_move = "catapult"

        self.health *= self.health_modifier
        self.damage *= self.damage_modifier
        self.speed *= self.speed_modifier
        self.value *= self.value_modifier
        self.basespeed = self.speed

        self.maxhealth = self.health
        self.pixelsperhealth = (60 / self.maxhealth)

        self.rect = self.image.get_rect()
        self.rect.topleft = pos
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.healthbarbackground = pygame.Rect(self.rect.x, self.rect.y, 60, 10)
        self.healthbar = pygame.Rect(self.rect.x, self.rect.y, 60 - (self.pixelsperhealth * (self.maxhealth - self.health)), 10)
        self.healthbarbackgroundcolor = (160, 10, 10)
        self.healthbarcolor = (255, 10, 10)
        self.movement_phase = 0
        self.x_direction = "right"

        if item == "Random":
            randomitem = randint(1, 30)
            if randomitem <= int(2 * self.settings.enemy_item_frequency_multiplier * self.game.enemy_item_frequency_multiplier):
                if self.type != "catapult":
                    item = "shield"
            elif randomitem <= int(3 * self.settings.enemy_item_frequency_multiplier * self.game.enemy_item_frequency_multiplier):
                item = "bubble"
            else:
                item = None
            
        if item != None:
            if item == "Random":
                item = "shield"
            self.item = Item(game.projectiles, self, item)
        else:
            self.item = item

        self.fire = 0
        self.poison = 0
        self.slowness = 0
        self.frozen = 0
        self.stunned = 0


    def update(self):
        """Update the enemy."""
        self._resolve_effects()
        if not self.frozen > 0 and not self.stunned > 0 and not self.not_moving:
            self._move_enemy()
        self.healthbarbackground.midbottom = self.rect.midtop
        self.healthbar.topleft = self.healthbarbackground.topleft
        if self.special_move == "mine" and not self.frozen > 0 and not self.stunned > 0:
            self._miner_attack()
        elif self.special_move == "dig" and not self.frozen > 0 and not self.stunned > 0:
            self._digger_attack()
        elif self.special_move == "catapult" and not self.frozen > 0 and not self.stunned > 0:
            self._catapult_attack()

        if self.item != None:
            self.item.update()

    def _move_enemy(self):
        """Move the enemy along the path."""
        if pygame.sprite.spritecollideany(self, self.towers):
            tower = pygame.sprite.spritecollideany(self, self.towers)
            if tower.placed:
                placed = True
            else:
                placed = False
        else:
            tower = None
            placed = False
        if tower == None or not placed:
            match self.movement_phase:
                case 0:
                    self.x += self.speed
                    if self.x >= 220:
                        self.movement_phase = 1
                        self.x_direction = "right"
                case 1:
                    if self.game.shortcut_length < 180:
                        self.y += self.speed
                        if self.y >= 620:
                            self.movement_phase = 2
                    else:
                        self.y -= self.speed
                        if self.rect.top <= 140:
                            self.movement_phase = 8
                case 2:
                    self.x += self.speed
                    if self.x >= 1072:
                        self.movement_phase = 3
                        self.x_direction = "left"
                        self.image = pygame.image.load(f'images/enemies/{self.type}.bmp')
                case 3:
                    self.y -= self.speed
                    if self.y <= 130:
                        self.movement_phase = 4
                case 4:
                    self.x -= self.speed
                    if self.x <= 790:
                        self.movement_phase = 5
                case 5:
                    self.y += self.speed
                    if self.y >= 375:
                        self.movement_phase = 6
                case 6:
                    self.x -= self.speed
                    if self.x <= 455:
                        self.movement_phase = 7
                case 7:
                    self.y -= self.speed
                    if self.y <= 140:
                        self.movement_phase = 8
                case 8:
                    self.x -= self.speed
                    if self.x <= 130:
                        self.movement_phase = 9
                case 9:
                    self.y -= self.speed
                    if self.y <= 60:
                        self.movement_phase = -1
                        self._hit_base()
        else:
            if self.stunned <= 0:
                tower = pygame.sprite.spritecollideany(self, self.towers)
                tower.hit(self.damage, {})
                self.stunned = 60

        self.rect.x = self.x
        self.rect.y = self.y


    def hit(self, damage, effects = {}, damage_type = "arrow"):
        """When the enemy gets hit."""
        if damage_type == "arrow":
            modifier = self.arrow_weakness
        elif damage_type == "fire":
            modifier = self.fire_weakness
        elif damage_type == "ice":
            modifier = self.ice_weakness
        else:
            modifier = 1
        self.health -= damage * modifier
        if effects != {}:
            try:
                self.fire += effects["fire"]
            except KeyError:
                pass
            try:
                self.poison += effects["poison"]
            except KeyError:
                pass
            try:
                self.slowness += effects["slowness"]
            except KeyError:
                pass
            try:
                self.frozen += effects["frozen"]
            except KeyError:
                pass
        if self.health <= 0:
            if not self.dead:
                self.defeated()
        self.modify_healthbar()

    def _resolve_effects(self):
        """Make the effects on this enemy do something."""
        if self.fire > 0:
            self.fire -= 1
            if self.fire % 60 == 0:
                self.hit(1, {}, "fire")
        if self.poison > 0:
            self.poison -= 1
            if self.poison % 60 == 0:
                self.hit(1)
        if self.slowness > 0:
            self.speed = self.basespeed * self.settings.slowness_speed_multiplier
            self.slowness -= 1
            if self.slowness <= 0:
                self.speed = self.basespeed
        if self.frozen > 0:
            if self.ice_weakness <= 0:
                self.frozen = 0
                self.speed += 0.5
            else:
                self.frozen -= 1
        if self.stunned > 0:
            self.stunned -= 1
    
    def modify_healthbar(self):
        """Modify the health bar value."""
        self.healthbar = pygame.Rect(self.rect.x, self.rect.y, 60 - (self.pixelsperhealth * (self.maxhealth - self.health)), 10)

    def defeated(self):
        """When the enemy gets defeated!"""
        self.game.gold += int(self.value)
        self.dead = True
        if self.item != None:
            self.group.remove(self.item)
        self.group.remove(self)
        self.game.scoreboard.prep_score()

    def _hit_base(self):
        """Hit the base!"""
        if not self.game.base_shield:
            self.game.base_health -= self.damage
        else:
            self.game.base_shield = False
        if self.game.base_health <= 0:
            self.game.game_active = False
        self.defeated()


    def _miner_attack(self):
        """Attack a tower! (Only used if this enemy is a miner.)"""
        if self.target == None:
            if randint(1, 240) == 1:
                attackrange = Range(180, 180, self.rect.center)
                if pygame.sprite.spritecollideany(attackrange, self.towers):
                    tower = pygame.sprite.spritecollideany(attackrange, self.towers)
                    if tower.type != "none":
                        self.target = tower
                        self.not_moving = True
        else:
            if not pygame.sprite.collide_rect(self, self.target):
                if self.target.rect.x > self.rect.x:
                    self.x += self.speed
                else:
                    self.x -= self.speed
                if self.target.rect.y > self.rect.y:
                    self.y += self.speed
                else:
                    self.y -= self.speed
                self.rect.x = self.x
                self.rect.y = self.y
            else:
                if not self.stunned > 0:
                    self.target.hit(self.damage)
                    self.stunned = 120 * self.mine_cooldown_multiplier / self.speed
                    if self.target.health <= 0:
                        self.defeated()

    def _digger_attack(self):
        """Make a new path! (Only used if this enemy is a digger.)"""
        if not self.not_moving:
            if self.movement_phase == 1:
                self.not_moving = True
                self.game.shortcut_rounds = 0
        else:
            if pygame.sprite.spritecollideany(self, self.towers):
                if self.stunned <= 0:
                    tower = pygame.sprite.spritecollideany(self, self.towers)
                    tower.hit(self.damage, {})
                    self.stunned = 60
            else:
                if self.game.shortcut_length <= 180:
                        if not self.slowness > 0:
                            if self.rect.top <= 383 - self.game.shortcut_length:
                                self.game.shortcut_rounds = 0
                                self.game.change_shortcut_length(0.5)
                            self.y -= 0.5
                        else:
                            if self.rect.top <= 383 - self.game.shortcut_length:
                                self.game.shortcut_rounds = 0
                                self.game.change_shortcut_length(0.25)
                            self.y -= 0.25
                elif self.rect.top >= 140:
                    self.y -= self.speed
                else:
                    self.not_moving = False
                    self.movement_phase = 8
            self.rect.y = self.y

    def _catapult_attack(self):
        """Attack a tower by shooting it with a giant rock! (Only used if this enemy is a catapult.)"""
        if self.attack_cooldown == 0:
            attackrange = Range(180, 180, self.rect.center)
            if pygame.sprite.spritecollideany(attackrange, self.towers):
                tower = pygame.sprite.spritecollideany(attackrange, self.towers)
                if tower.type != "none":
                    projectile = Projectile(self.game, 3, tower, {}, 1, None, "rock", self.rect.center)
                    self.game.projectiles.add(projectile)
                    self.attack_cooldown = 300
        else:
            self.attack_cooldown -= 1
    
    def draw(self):
        """Draw the enemy on the screen."""
        self.screen.blit(self.image, self.rect)
        if self.fire > 0:
            self.screen.blit(self.fire_image, self.rect)
        if self.frozen > 0:
            self.screen.blit(self.frozen_image, self.rect)
        if not self.health == self.maxhealth:
            self.screen.fill(self.healthbarbackgroundcolor, self.healthbarbackground)
            self.screen.fill(self.healthbarcolor, self.healthbar)
        if self.item != None:
            self.screen.blit(self.item.image, self.item.rect)