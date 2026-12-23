import pygame
import sys
from settings import Settings
from button import Button
from scoreboard import Scoreboard
from tower import Tower
from enemy import Enemy
from popup import Popup
from trap import Trap
import asyncio

class TowerDefense:
    """A recreation of the Tower Defense game!"""

    def __init__(self):
        """Initialize the game."""
        pygame.init()
        self.settings = Settings()
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Tower Defense")
        self.you_lose = pygame.image.load('images/you_lose.bmp')
        self.base_shield_image = pygame.image.load('images/base_shield.bmp')
        self.land_mine_image = pygame.image.load('images/traps/land_mine.bmp')
        self.spiderweb_image = pygame.image.load('images/traps/spiderweb.bmp')
        self.heal_tower_image = pygame.image.load('images/traps/heal_tower.bmp')
        self.new_tower_image = pygame.image.load('images/towers/empty.bmp')
        self.screen_rect = self.screen.get_rect()
        self.screen_size = (self.settings.screen_width, self.settings.screen_height)
        self.start_button = Button(self, "Start", self.screen_rect.center)
        self.gold = self.settings.starting_gold
        self.base_health = self.settings.starting_base_health
        self.nextwavetime = int(self.settings.wave_interval * 1.5)
        self.fastforwarding_wave_wait = False
        self.enemies_to_spawn = 0
        self.next_enemy_types = []
        self.wave = 0
        self.enemy_interval = self.settings.enemy_interval
        self.wave_enemy_interval = self.settings.enemy_interval
        self.enemy_health_modifier = 1
        self.enemy_value_modifier = 1
        self.enemy_speed_modifier = 1
        self.enemy_item_frequency_multiplier = 1
        self.shortcut_length = 0
        self.shortcut = pygame.Rect(220, 373, 60, self.shortcut_length)
        self.shortcut_rounds = 0
        self.path_color = (100, 100, 100)
        self.base_click_area = pygame.Rect(97, 0, 126, 120)
        self.base_popup = None
        self.base_popup_number = 0
        self.base_shield = False
        self.new_tower_cost = 500 # This is len(self.towers) * 50
        self.heal_tower_cost = 150
        self.background = pygame.image.load('images/background.bmp')
        self.item_image = None
        self.item_rect = None

        self.paused_image = pygame.font.SysFont(None, 64).render("Paused", True, (250, 250, 250), self.settings.background_color)
        self.paused_rect = self.paused_image.get_rect()
        self.paused_rect.center = self.screen_rect.center
        self.paused = False

        self.placing_item = None

        self.towers = pygame.sprite.Group()
        self.buttons = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.area_effects = pygame.sprite.Group()
        self.traps = pygame.sprite.Group()

        self.time_active = 0

        self.scoreboard = Scoreboard(self)

        #enemy = Enemy(self, "miner", (50, 380))
        #self.enemies.add(enemy)

        self.game_active = False
        #self.game_active = True
        #if self.base_health <= 0:
        #    self.reset()
        #else:
        #    self.place_towers()

    def run_game(self):
        """Run the game."""
        #while True:
        self.check_keys()
        #if not self.paused:
        if self.game_active and not self.paused:
            self.time_active += 1
            self.towers.update()
            self.projectiles.update()
            self.area_effects.update()
            self.enemies.update()
            self.traps.update()
            self._update_base_popup()
            self._check_waves()
        self.update_screen()
        self.clock.tick(60)

    def check_keys(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if not self.settings.web:
                    sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._key_pressed(event)
            elif event.type == pygame.KEYUP:
                self._key_unpressed(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if event.button == 1:
                    self._check_clicks(mouse_pos)
                elif event.button == 3:
                    self._check_right_clicks(mouse_pos)

    def _key_pressed(self, event):
        """Check when a key is pressed."""
        if event.key == pygame.K_DELETE:
            if not self.settings.web:
                sys.exit()
        elif event.key == pygame.K_p:
            if not self.paused:
                self.paused = True
            else:
                self.paused = False
        elif event.key == pygame.K_LSHIFT:
            self.fastforwarding_wave_wait = True

    def _key_unpressed(self, event):
        """Check when a key is unpressed."""
        if event.key == pygame.K_LSHIFT:
            self.fastforwarding_wave_wait = False


    def _check_clicks(self, mouse_pos):
        """When the player clicks."""
        clicked_something = False
        start_button_clicked = self.start_button.rect.collidepoint(mouse_pos)
        if start_button_clicked and not self.game_active:
            self.game_active = True
            if self.base_health <= 0:
                self.reset()
            else:
                self.place_towers()
        for tower in self.towers:
            if tower.rect.collidepoint(mouse_pos):
                tower.clicked()
                clicked_something = True
        for button in self.buttons:
            if button.rect.collidepoint(mouse_pos):
                button.clicked()
                clicked_something = True
        if self.base_click_area.collidepoint(mouse_pos):
            self.base_clicked()
            clicked_something = True
        if self.placing_item != None and not clicked_something:
            self.place_item(mouse_pos)

    def _check_right_clicks(self, mouse_pos):
        """When the player right clicks."""
        for tower in self.towers:
            if tower.rect.collidepoint(mouse_pos):
                tower.open_options_menu()

    def place_item(self, mouse_pos):
        """Place an item on the ground!"""
        if self.placing_item == "land_mine":
            trap = Trap(self, 6, {}, "land_mine", mouse_pos)
            self.traps.add(trap)
        elif self.placing_item == "spiderweb":
            trap = Trap(self, 0, {"slowness": 5}, "spiderweb", mouse_pos)
            self.traps.add(trap)
        elif self.placing_item == "heal_tower":
            trap = Trap(self, 0, 0, "heal_tower", mouse_pos)
            self.traps.add(trap)
        elif self.placing_item == "new_tower":
            tower = Tower(self, (mouse_pos[0] - 33, mouse_pos[1] - 33), "none", True)
            self.towers.add(tower)
            self.new_tower_cost = len(self.towers) * 50
        self.placing_item = None

    def base_clicked(self):
        """When the base is clicked."""
        if self.base_popup is None:
            button1 = Button(self, "Items", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 0)
            button2 = Button(self, "Upgrades", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 25)
            self.base_popup = Popup(self, self, "Base Shop", (self.base_click_area.centerx, self.base_click_area.bottom + 20), 40, [button1, button2])
        else:
            self.base_popup.delete()
            self.base_popup_number = 0
            self.base_popup = None


    def reset(self):
        """Reset the game."""
        self.gold = self.settings.starting_gold
        self.base_health = self.settings.starting_base_health
        self.nextwavetime = int(self.settings.wave_interval * 1.5)
        self.scoreboard.prep_score()
        self.enemies_to_spawn = 0
        self.next_enemy_types = []
        self.wave = 0
        self.enemy_interval = self.settings.enemy_interval
        self.wave_enemy_interval = self.settings.enemy_interval
        self.enemy_health_modifier = 1
        self.enemy_value_modifier = 1
        self.enemy_speed_modifier = 1
        self.enemy_item_frequency_multiplier = 1
        for tower in self.towers:
            if tower.popup is not None:
                tower.popup.delete()
                tower.popup_number = 0
                tower.popup = None
        self.place_towers()
        self.new_tower_cost = 500
        self.time_active = 0
        self.enemies.empty()
        self.projectiles.empty()
        self.area_effects.empty()
        self.traps.empty()
        self.change_shortcut_length(-self.shortcut_length)
        self.placing_item = None

    def _update_base_popup(self):
        """Update the base's popup shop."""
        if self.base_popup is not None:
            self.base_popup.update()

    def popup_button_clicked(self, button_number):
        """Do something when the base shop's popup buttons are clicked."""
        if self.base_popup_number == 0:
            if button_number == 1:
                self.base_popup.delete()
                self.base_popup_number = 1
                self.base_popup = None
                button1 = Button(self, "Land Mine - 200G", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 0)
                button2 = Button(self, "Spiderweb - 150G", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 25)
                button3 = Button(self, f"Heal Tower - {self.heal_tower_cost}G", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 50)
                self.base_popup = Popup(self, self, "Items", (self.base_click_area.centerx, self.base_click_area.bottom + 20), 40, [button1, button2, button3])
            elif button_number == 2:
                self.base_popup.delete()
                self.base_popup_number = -10
                self.base_popup = None
                button1 = Button(self, "Base Shield - 250G", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 0)
                button2 = Button(self, f"New Tower - {self.new_tower_cost}G", (self.base_click_area.centerx, self.base_click_area.centery + 80), 20, 25)
                self.base_popup = Popup(self, self, "Upgrades", (self.base_click_area.centerx, self.base_click_area.bottom + 20), 40, [button1, button2])
        elif self.base_popup_number == 1:
            if button_number == 1:
                if self.gold >= 200:
                    self.placing_item = "land_mine"
                    self.item_image = self.land_mine_image
                    self.item_rect = self.land_mine_image.get_rect()
                    self.gold -= 200
                    self.scoreboard.prep_score()
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = None
                else:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Not enough gold!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])
            elif button_number == 2:
                if self.gold >= 150:
                    self.placing_item = "spiderweb"
                    self.item_image = self.spiderweb_image
                    self.item_rect = self.item_image.get_rect()
                    self.gold -= 150
                    self.scoreboard.prep_score()
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = None
                else:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Not enough gold!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])
            elif button_number == 3:
                if self.gold >= self.heal_tower_cost:
                    self.placing_item = "heal_tower"
                    self.item_image = self.heal_tower_image
                    self.item_rect = self.item_image.get_rect()
                    self.gold -= self.heal_tower_cost
                    self.heal_tower_cost += 50
                    self.scoreboard.prep_score()
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = None
                else:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Not enough gold!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])
        elif self.base_popup_number == -10:
            if button_number == 1:
                if self.gold >= 250 and not self.base_shield:
                    self.base_shield = True
                    self.gold -= 250
                    self.scoreboard.prep_score()
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = None
                elif self.base_shield:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Already Bought!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])
                else:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Not enough gold!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])
            elif button_number == 2:
                if self.gold >= self.new_tower_cost:
                    self.placing_item = "new_tower"
                    self.gold -= self.new_tower_cost
                    self.item_image = self.new_tower_image
                    self.item_rect = self.item_image.get_rect()
                    self.scoreboard.prep_score()
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = None
                else:
                    self.base_popup.delete()
                    self.base_popup_number = 0
                    self.base_popup = Popup(self, self, "Not enough gold!", (self.base_click_area.centerx, self.base_click_area.centery + 80), 40, [])

    def place_towers(self):
        """Reset the towers!"""
        self.towers.empty()

        tower = Tower(self, (330, 50))
        self.towers.add(tower)
        tower = Tower(self, (330, 250))
        self.towers.add(tower)
        tower = Tower(self, (330, 500))
        self.towers.add(tower)
        tower = Tower(self, (530, 500))
        self.towers.add(tower)
        tower = Tower(self, (730, 500))
        self.towers.add(tower)
        tower = Tower(self, (930, 500))
        self.towers.add(tower)
        tower = Tower(self, (930, 250))
        self.towers.add(tower)
        tower = Tower(self, (615, 250))
        self.towers.add(tower)
        tower = Tower(self, (615, 50))
        self.towers.add(tower)
        tower = Tower(self, (930, 50))
        self.towers.add(tower)

    def change_shortcut_length(self, amount):
        """Change the legnth of the shortcut."""
        self.shortcut_length += amount
        self.shortcut.bottom = 382
        self.shortcut.height = self.shortcut_length

    def _check_waves(self):
        """Check if a new wave or enemy needs to be spawned."""
        if self.enemies_to_spawn > 0:
            self._spawn_enemy()
        if len(self.enemies) == 0 and self.enemies_to_spawn <= 0:
            if self.shortcut_length > 0 and self.shortcut_rounds >= self.settings.shortcut_rounds:
                self.change_shortcut_length(-((180 / self.settings.wave_interval) / self.settings.rounds_to_clear_shortcut))
            if not self.fastforwarding_wave_wait:
                self.nextwavetime -= 1
            else:
                self.nextwavetime -= 2
            if self.nextwavetime % 60 == 0 or (self.nextwavetime - 1) % 60 == 0:
                self.scoreboard.prep_score()
            if self.nextwavetime <= 0:
                if self.shortcut_length > 0:
                    self.shortcut_rounds += 1
                self._spawn_wave()

    def _spawn_enemy(self):
        """Spawn an enemy!"""
        self.enemy_interval -= 1
        if self.enemy_interval <= 0:
            enemy = Enemy(self, self.next_enemy_types[0])
            self.enemies.add(enemy)
            self.enemies_to_spawn -= 1
            if len(self.next_enemy_types) > 1:
                self.next_enemy_types.pop(0)
            self.enemy_interval = self.wave_enemy_interval

    def _spawn_wave(self):
        """Spawn a wave of enemies!"""
        self.wave += 1
        self.nextwavetime = self.settings.wave_interval

        match self.wave:
            case 1:
                self.enemies_to_spawn = 3
                self.wave_enemy_interval = 50
                self.next_enemy_types = ["zombie"]
            case 2:
                self.enemies_to_spawn = 4
                self.wave_enemy_interval = 50
                self.next_enemy_types = ["zombie"]
            case 3:
                self.enemies_to_spawn = 5
                self.wave_enemy_interval = 50
                self.next_enemy_types = ["zombie"]
            case 4:
                self.enemies_to_spawn = 3
                self.wave_enemy_interval = 35
                self.next_enemy_types = ["skeleton"]
            case 5:
                self.enemies_to_spawn = 5
                self.wave_enemy_interval = 35
                self.next_enemy_types = ["skeleton"]
            case 6:
                self.enemies_to_spawn = 2
                self.wave_enemy_interval = 60
                self.next_enemy_types = ["miner"]
            case 7:
                self.enemies_to_spawn = 1
                self.wave_enemy_interval = 30
                self.next_enemy_types = ["ninja"]
            case 8:
                self.enemies_to_spawn = 12
                self.wave_enemy_interval = 50
                self.next_enemy_types = ["zombie"]
            case 9:
                self.enemies_to_spawn = 10
                self.wave_enemy_interval = 35
                self.next_enemy_types = ["skeleton"]
            case 10:
                self.enemies_to_spawn = 3
                self.wave_enemy_interval = 40
                self.next_enemy_types = ["blaze"]
            case 11:
                self.enemies_to_spawn = 4
                self.wave_enemy_interval = 60
                self.next_enemy_types = ["frozen"]
            case 12:
                self.enemies_to_spawn = 26
                self.wave_enemy_interval = 60
                self.next_enemy_types = ["zombie","zombie","zombie","digger","zombie","zombie","zombie","zombie","zombie","zombie","zombie","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","miner","miner","blaze","blaze","frozen","frozen","ninja","random"]
                self.enemy_speed_modifier = 1.25
            case 13:
                self.enemies_to_spawn = 4
                self.wave_enemy_interval = 60
                self.next_enemy_types = ["miner","digger","ninja","catapult","random"]
        if self.wave > 13:
            self.enemy_health_modifier += self.settings.enemy_health_modifier_addition_amount
            self.enemy_speed_modifier += self.settings.enemy_speed_modifier_addition_amount
            self.enemy_item_frequency_multiplier += self.settings.enemy_item_frequency_multiplier_addition_amount
            self.enemies_to_spawn = 15 + self.wave
            if self.wave <= 20:
                self.wave_enemy_interval = 60
            elif self.wave <= 30:
                self.wave_enemy_interval = 40
            elif self.wave <= 40:
                self.wave_enemy_interval = 30
            else:
                self.wave_enemy_interval = 20
            self.next_enemy_types = ["random"]
        self.enemies_to_spawn = int(self.enemies_to_spawn * self.settings.enemy_amount_modifier)
        if self.enemies_to_spawn <= 0:
            self.enemies_to_spawn = 1

        enemy = Enemy(self, self.next_enemy_types[0])
        self.enemies.add(enemy)
        if len(self.next_enemy_types) > 1:
            self.next_enemy_types.pop(0)
        self.enemies_to_spawn -= 1
        self.enemy_interval = self.wave_enemy_interval
        if self.heal_tower_cost > 150:
            self.heal_tower_cost -= 10
        self.scoreboard.prep_score()

    def _show_item_placement(self):
        """Show the item that you are going to place."""
        mouse_pos = pygame.mouse.get_pos()
        self.screen.blit(self.item_image, (mouse_pos[0] - 30, mouse_pos[1] - 30))

    def update_screen(self):
        """Update the screen."""
        self.screen.blit(self.background, (0, 0))

        self.screen.fill(self.path_color, self.shortcut)
        for tower in self.towers:
            tower.draw(self.screen)
        if self.game_active:
            self.traps.draw(self.screen)
        for button in self.buttons:
            button.show_button()
        
        if self.game_active:
            self.scoreboard.show_score()
            for enemy in self.enemies:
                enemy.draw()
            self.projectiles.draw(self.screen)
            self.area_effects.draw(self.screen)
            if self.base_shield:
                self.screen.blit(self.base_shield_image, self.base_click_area)
            if self.base_popup is not None:
                self.base_popup.show()
            if self.placing_item:
                self._show_item_placement()
        if self.base_health <= 0:
            self.screen.blit(self.you_lose, (0, 0))
            wave_rect = self.scoreboard.wave_image.get_rect()
            wave_rect.center = (self.screen_rect.centerx, self.screen_rect.centery + 200)
            self.screen.blit(self.scoreboard.wave_image, wave_rect)
        if not self.game_active:
            self.start_button.show_button()
        if self.paused:
            self.screen.blit(self.paused_image, self.paused_rect)
        pygame.display.flip()

async def main():
    game = TowerDefense()
    while True:
        game.run_game()
        await asyncio.sleep(0)  # This line is critical; ensure you keep the sleep time at 0

asyncio.run(main())