from pygame.sprite import Sprite
import pygame
from popup import Popup
from button import Button
from range import Range
from projectile import Projectile

class Tower(Sprite):
    """A tower!"""

    def __init__(self, game, pos = (0, 0), type = "none", placed = False):
        """Initialize the tower."""
        super().__init__()
        self.game = game
        self.settings = game.settings
        self.group = game.towers
        self.image = pygame.image.load('images/towers/empty.bmp')
        self.type = type

        self.rect = self.image.get_rect()
        self.rect.topleft = pos
        self.popup = None
        self.popup_number = 0
        self.current_cooldown = 0
        self.health_bar_show_time = 0

        self.level = 1
        self.damage = 0
        self.maxrange = 0
        self.range = self.maxrange
        self.attack_cooldown = 0
        self.attack_method = "none"
        self.projectile_speed = 1
        self.effects = {}
        self.projectile_hit_effect = None
        self.health = self.settings.tower_health
        self.placed = placed

        self.rangerect = Range(self.range, self.range, self.rect.center)

        self.maxhealth = self.health
        self.pixelsperhealth = (60 / self.maxhealth)
        self.healthbarbackground = pygame.Rect(self.rect.x, self.rect.y, 60, 10)
        self.healthbar = pygame.Rect(self.rect.x, self.rect.y, 60 - (self.pixelsperhealth * (self.maxhealth - self.health)), 10)
        self.healthbarbackgroundcolor = (160, 10, 10)
        self.healthbarcolor = (255, 10, 10)


    def update(self):
        """Update the tower."""
        if self.current_cooldown > 0:
            self.current_cooldown -= 1
        if self.popup is not None:
            self.popup.update()
            if self.health != self.maxhealth:
                self.health_bar_show_time = 1
        if self.game.placing_item == "heal_tower":
            self.health_bar_show_time = 1
        if self.type != "none":
            if not self.type == "mining_tower":
                if len(self.game.enemies) > 0:
                    self._search_for_enemies()
            elif self.type == "mining_tower":
                if self.game.time_active % 60 == 0:
                    self.game.gold += 1 * self.level
                    self.game.scoreboard.prep_score()

    def _search_for_enemies(self):
        """Search for enemies."""
        if pygame.sprite.spritecollideany(self.rangerect, self.game.enemies) and self.current_cooldown <= 0:
            enemy = pygame.sprite.spritecollideany(self.rangerect, self.game.enemies)
            self._attack(enemy)

    def _attack(self, enemy):
        """Attack an enemy."""
        self.current_cooldown = self.attack_cooldown
        shot = Projectile(self.game, self.damage, enemy, self.effects, self.projectile_speed, self.projectile_hit_effect, self.attack_method, self.rect.center)
        self.game.projectiles.add(shot)

    def hit(self, damage, effects = {}, damage_type = "rock"):
        """When the tower gets hit."""
        if self.type != "none":
            self.health -= damage
            if self.health <= 0:
                if not self.placed:
                    self.reset()
                else:
                    self.group.remove(self)
            self.modify_healthbar()
            self.health_bar_show_time = 300
        else:
            pass

    def modify_healthbar(self):
        """Modify the health bar value."""
        self.healthbar = pygame.Rect(self.rect.x, self.rect.y, 60 - (self.pixelsperhealth * (self.maxhealth - self.health)), 10)

    def set_healthbar(self):
        """Set the health bar value."""
        self.maxhealth = self.health
        self.pixelsperhealth = (60 / self.maxhealth)
        self.healthbarbackground = pygame.Rect(self.rect.x, self.rect.y, 60, 10)
        self.healthbar = pygame.Rect(self.rect.x, self.rect.y, 60 - (self.pixelsperhealth * (self.maxhealth - self.health)), 10)

    def clicked(self):
        """What to do when this tower is clicked."""
        match self.type:
            case "none":
                message = "An empty tower place!"
                button_message = "Build tower"
            case "arrow_tower":
                if self.level == 1:
                    message = "Arrow Tower - Level 1"
                    button_message = "Upgrade - 100G"
                elif self.level == 2:
                    message = "Arrow Tower - Level 2"
                    button_message = "Upgrade - 200G"
            case "fire_tower":
                if self.level == 1:
                    message = "Fire Tower - Level 1"
                    button_message = "Upgrade - 120G"
                elif self.level == 2:
                    message = "Fire Tower - Level 2"
                    button_message = "Upgrade - 240G"
            case "ice_tower":
                if self.level == 1:
                    message = "Ice Tower - Level 1"
                    button_message = "Upgrade - 150G"
                elif self.level == 2:
                    message = "Ice Tower - Level 2"
                    button_message = "Upgrade - 250G"
            case "rock_tower":
                if self.level == 1:
                    message = "Rock Tower - Level 1"
                    button_message = "Upgrade - 180G"
                elif self.level == 2:
                    message = "Rock Tower - Level 2"
                    button_message = "Upgrade - 240G"
            case "mining_tower":
                if self.level == 1:
                    message = "Mining Tower - Level 1"
                    button_message = "Upgrade - 200G"
                elif self.level == 2:
                    message = "Mining Tower - Level 2"
                    button_message = "Upgrade - 250G"
        if self.level == 3:
            tower_title = self.type.replace('_',' ').title()
            message = f"{tower_title} - Level 3"
            button_message = "No More Upgrades!"
        if self.popup is None:
            self.popup = Popup(self.game, self, message, (self.rect.centerx, self.rect.centery + 50), 30, [Button(self.game, button_message, (self.rect.centerx, self.rect.centery + 100), 20)])
        else:
            self.popup.delete()
            self.popup_number = 0
            self.popup = None

    def open_options_menu(self):
        """Open the menu of options for this tower."""
        if self.type != "none":
            if self.popup is not None:
                self.popup.delete()
            button1 = Button(self.game, "Salvage", (self.rect.centerx, self.rect.centery + 100), 20)
            button2 = Button(self.game, "Range Settings", (self.rect.centerx, self.rect.centery + 100), 20, 25)
            if self.type == "mining_tower":
                self.popup = Popup(self.game, self, "Tower Settings", (self.rect.centerx, self.rect.centery + 50), 30, [button1])
            else:
                self.popup = Popup(self.game, self, "Tower Settings", (self.rect.centerx, self.rect.centery + 50), 30, [button1, button2])
            self.popup_number = -11

    def popup_button_clicked(self, button_number):
        """When the popup's button is clicked."""
        self.popup_number += 1
        if self.popup_number == -10 or self.popup_number == -9:
            self._options_menu_button_clicked(button_number)
        else:
            self._tower_menu_button_clicked(button_number)

    def _tower_menu_button_clicked(self, button_number):
        """When the tower menu's button is clicked."""
        if self.type == "none":
            if self.popup_number == 1:
                self.popup.delete()
                self.popup = None
                button1 = Button(self.game, "Arrow Tower - 60G", (self.rect.centerx, self.rect.centery + 100), 20, 0)
                button2 = Button(self.game, "Fire Tower - 70G", (self.rect.centerx, self.rect.centery + 200), 20, 25)
                button3 = Button(self.game, "Ice Tower - 100G", (self.rect.centerx, self.rect.centery + 200), 20, 50)
                button4 = Button(self.game, "Rock Tower - 120G", (self.rect.centerx, self.rect.centery + 200), 20, 75)
                button5 = Button(self.game, "Mining Tower - 150G", (self.rect.centerx, self.rect.centery + 200), 20, 100)
                self.popup = Popup(self.game, self, "Choose a tower to build", (self.rect.centerx, self.rect.centery + 50), 30, [button1, button2, button3, button4, button5])
            elif self.popup_number == 2:
                self.popup.delete()
                self.popup = None

                # Arrow Tower
                if button_number == 1:
                    if self.game.gold >= 60:
                        self.type = "arrow_tower"
                        self.level = 1
                        self.damage = 1
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 600
                        self.range = self.maxrange
                        self.attack_cooldown = 60
                        self.projectile_speed = 1
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/arrow_tower_lvl1.bmp')
                        self.popup_number = 0
                        self.game.gold -= 60
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Fire Tower
                elif button_number == 2:
                    if self.game.gold >= 70:
                        self.type = "fire_tower"
                        self.level = 1
                        self.damage = 1
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 600
                        self.range = self.maxrange
                        self.attack_cooldown = 100
                        self.projectile_speed = 0.7
                        self.effects = {"fire":60}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "fire"
                        self.image = pygame.image.load('images/towers/fire_tower_lvl1.bmp')
                        self.popup_number = 0
                        self.game.gold -= 70
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Ice Tower
                elif button_number == 3:
                    if self.game.gold >= 100:
                        self.type = "ice_tower"
                        self.level = 1
                        self.damage = 1
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 500
                        self.range = self.maxrange
                        self.attack_cooldown = 120
                        self.projectile_speed = 0.6
                        self.effects = {"frozen":40}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "ice"
                        self.image = pygame.image.load('images/towers/ice_tower_lvl1.bmp')
                        self.popup_number = 0
                        self.game.gold -= 100
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Rock Tower
                elif button_number == 4:
                    if self.game.gold >= 120:
                        self.type = "rock_tower"
                        self.level = 1
                        self.damage = 3
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 400
                        self.range = self.maxrange
                        self.attack_cooldown = 240
                        self.projectile_speed = 0.5
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "rock"
                        self.image = pygame.image.load('images/towers/rock_tower_lvl1.bmp')
                        self.popup_number = 0
                        self.game.gold -= 120
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Mining Tower
                elif button_number == 5:
                    if self.game.gold >= 150:
                        self.type = "mining_tower"
                        self.level = 1
                        self.damage = 0
                        self.health = self.settings.tower_health / 3
                        self.set_healthbar()
                        self.maxrange = 1
                        self.range = self.maxrange
                        self.attack_cooldown = 2400
                        self.projectile_speed = 0.01
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/mining_tower_lvl1.bmp')
                        self.popup_number = 0
                        self.game.gold -= 150
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

        elif self.type == "arrow_tower":
            if button_number == 1:
                self.popup.delete()
                self.popup = None
                # Arrow tower level 2
                if self.level == 1:
                    if self.game.gold >= 100:
                        self.type = "arrow_tower"
                        self.level = 2
                        self.damage = 1.25
                        self.health = self.settings.tower_health * 1.5
                        self.set_healthbar()
                        self.maxrange = 800
                        self.range = self.maxrange
                        self.attack_cooldown = 60
                        self.projectile_speed = 1.2
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/arrow_tower_lvl2.bmp')
                        self.popup_number = 0
                        self.game.gold -= 100
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Arrow tower level 3
                elif self.level == 2:
                    if self.game.gold >= 200:
                        self.type = "arrow_tower"
                        self.level = 3
                        self.damage = 1.5
                        self.health = self.settings.tower_health * 2
                        self.set_healthbar()
                        self.maxrange = 900
                        self.range = self.maxrange
                        self.attack_cooldown = 50
                        self.projectile_speed = 1.4
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/arrow_tower_lvl3.bmp')
                        self.popup_number = 0
                        self.game.gold -= 200
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

        elif self.type == "fire_tower":
            if button_number == 1:
                self.popup.delete()
                self.popup = None
                # Fire tower level 2
                if self.level == 1:
                    if self.game.gold >= 120:
                        self.type = "fire_tower"
                        self.level = 2
                        self.damage = 1.5
                        self.health = self.settings.tower_health * 1.5
                        self.set_healthbar()
                        self.maxrange = 700
                        self.range = self.maxrange
                        self.attack_cooldown = 100
                        self.projectile_speed = 0.7
                        self.effects = {"fire":120}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "fire"
                        self.image = pygame.image.load('images/towers/fire_tower_lvl2.bmp')
                        self.popup_number = 0
                        self.game.gold -= 120
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])
                # Fire tower level 3
                elif self.level == 2:
                    if self.game.gold >= 240:
                        self.type = "fire_tower"
                        self.level = 3
                        self.damage = 1.5
                        self.health = self.settings.tower_health * 2
                        self.set_healthbar()
                        self.maxrange = 750
                        self.range = self.maxrange
                        self.attack_cooldown = 100
                        self.projectile_speed = 0.8
                        self.effects = {"fire":120}
                        self.projectile_hit_effect = "explode"
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "fire"
                        self.image = pygame.image.load('images/towers/fire_tower_lvl3.bmp')
                        self.popup_number = 0
                        self.game.gold -= 240
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

        elif self.type == "ice_tower":
            if button_number == 1:
                self.popup.delete()
                self.popup = None
                # Ice tower level 2
                if self.level == 1:
                    if self.game.gold >= 150:
                        self.type = "ice_tower"
                        self.level = 2
                        self.damage = 1.25
                        self.health = self.settings.tower_health * 1.5
                        self.set_healthbar()
                        self.maxrange = 600
                        self.range = self.maxrange
                        self.attack_cooldown = 100
                        self.projectile_speed = 0.7
                        self.effects = {"frozen":60}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "ice"
                        self.image = pygame.image.load('images/towers/ice_tower_lvl2.bmp')
                        self.popup_number = 0
                        self.game.gold -= 150
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])
                # Ice tower level 3
                elif self.level == 2:
                    if self.game.gold >= 250:
                        self.type = "ice_tower"
                        self.level = 3
                        self.damage = 1.5
                        self.health = self.settings.tower_health * 2
                        self.set_healthbar()
                        self.maxrange = 650
                        self.range = self.maxrange
                        self.attack_cooldown = 100
                        self.projectile_speed = 0.7
                        self.effects = {"frozen":120}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "ice"
                        self.image = pygame.image.load('images/towers/ice_tower_lvl3.bmp')
                        self.popup_number = 0
                        self.game.gold -= 250
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

        elif self.type == "rock_tower":
            if button_number == 1:
                self.popup.delete()
                self.popup = None
                # Rock tower level 2
                if self.level == 1:
                    if self.game.gold >= 180:
                        self.type = "rock_tower"
                        self.level = 2
                        self.damage = 6
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 450
                        self.range = self.maxrange
                        self.attack_cooldown = 360
                        self.projectile_speed = 1
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "rock"
                        self.image = pygame.image.load('images/towers/rock_tower_lvl2.bmp')
                        self.popup_number = 0
                        self.game.gold -= 180
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Rock tower level 2 (Trebuchet)
                elif self.level == 2:
                    if self.game.gold >= 240:
                        self.type = "rock_tower"
                        self.level = 3
                        self.damage = 10
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 500
                        self.range = self.maxrange
                        self.attack_cooldown = 300
                        self.projectile_speed = 1.5
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "rock"
                        self.image = pygame.image.load('images/towers/rock_tower_lvl3.bmp')
                        self.popup_number = 0
                        self.game.gold -= 240
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

        elif self.type == "mining_tower":
            if button_number == 1:
                self.popup.delete()
                self.popup = None
                # Mining tower level 2
                if self.level == 1:
                    if self.game.gold >= 200:
                        self.type = "mining_tower"
                        self.level = 2
                        self.damage = 0
                        self.health = self.settings.tower_health / 2
                        self.set_healthbar()
                        self.maxrange = 1
                        self.range = self.maxrange
                        self.attack_cooldown = 2400
                        self.projectile_speed = 0.01
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/mining_tower_lvl2.bmp')
                        self.popup_number = 0
                        self.game.gold -= 200
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

                # Mining tower level 2
                elif self.level == 2:
                    if self.game.gold >= 250:
                        self.type = "mining_tower"
                        self.level = 3
                        self.damage = 0
                        self.health = self.settings.tower_health
                        self.set_healthbar()
                        self.maxrange = 1
                        self.range = self.maxrange
                        self.attack_cooldown = 2400
                        self.projectile_speed = 0.01
                        self.effects = {}
                        self.projectile_hit_effect = None
                        self.rangerect = Range(self.range, self.range, self.rect.center)
                        self.attack_method = "arrow"
                        self.image = pygame.image.load('images/towers/mining_tower_lvl3.bmp')
                        self.popup_number = 0
                        self.game.gold -= 250
                        self.game.scoreboard.prep_score()
                    else:
                        self.popup = Popup(self.game, self, "Not enough gold!", (self.rect.centerx, self.rect.centery + 50), 40, [])

    def salvage(self):
        """Salvage the tower."""
        if self.level == 1:
            gold = 30
        elif self.level == 2:
            gold = 50
        elif self.level == 3:
            gold = 100
        damagelevel = self.maxhealth - self.health
        if self.placed:
            gold += 250
        goldearned = gold - ((gold / self.maxhealth) * damagelevel)
        self.game.gold += int(goldearned)
        self.game.scoreboard.prep_score()
        self.popup.delete()
        self.popup_number = 0
        self.popup = None
        if not self.placed:
            self.reset()
        else:
            self.group.remove(self)

    def _options_menu_button_clicked(self, button_number):
        """Whne a button in the options menu is clicked."""
        if self.popup_number == -10:
            if button_number == 1:
                self.salvage()
            elif button_number == 2:
                self.popup.delete()
                self.popup = None
                self.popup = Popup(self.game, self, "Choose a range", (self.rect.centerx, self.rect.centery + 50), 30, [Button(self.game, "Full Range", (self.rect.centerx, self.rect.centery + 100), 20, 0), Button(self.game, "Half Range", (self.rect.centerx, self.rect.centery + 100), 20, 25), Button(self.game, "Close Range", (self.rect.centerx, self.rect.centery + 100), 20, 50)])
        elif self.popup_number == -9:
            self.popup.delete()
            self.popup = None
            if button_number == 1:
                self.range = self.maxrange
                self.rangerect = Range(self.range, self.range, self.rect.center)
            elif button_number == 2:
                self.range = self.maxrange / 2
                self.rangerect = Range(self.range, self.range, self.rect.center)
            elif button_number == 3:
                self.range = 240
                self.rangerect = Range(self.range, self.range, self.rect.center)
            self.popup_number = 0



    def reset(self):
        """Reset the tower."""
        self.type = "none"
        self.image = pygame.image.load('images/towers/empty.bmp')
        self.level = 1
        self.damage = 0
        self.range = 0
        self.attack_cooldown = 0
        self.attack_method = "none"
        self.projectile_speed = 1
        self.effects = {}
        self.projectile_hit_effect = None
        self.health = self.settings.tower_health
        if self.popup is not None:
            self.popup.delete()
            self.popup = None
            self.popup_number = 0
        self.set_healthbar()
        self.health_bar_show_time = 0
        self.rangerect = Range(self.range, self.range, self.rect.center)




    def draw(self, screen):
        """Draw the blocks."""
        screen.blit(self.image, self.rect)
        if self.popup is not None:
            self.popup.show()
        if self.health_bar_show_time > 0:
            self.health_bar_show_time -= 1
            self.healthbarbackground.topleft = (self.rect.left, self.rect.top - 30)
            self.healthbar.topleft = (self.rect.left, self.rect.top - 30)
            screen.fill(self.healthbarbackgroundcolor, self.healthbarbackground)
            screen.fill(self.healthbarcolor, self.healthbar)