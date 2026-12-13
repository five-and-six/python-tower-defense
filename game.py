import pygame
import sys
from settings import Settings
from button import Button
from scoreboard import Scoreboard
from tower import Tower
from menu import Menu
from enemy import Enemy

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
        self.screen_rect = self.screen.get_rect()
        self.screen_size = (self.settings.screen_width, self.settings.screen_height)
        self.start_button = Button(self, "Start", self.screen_rect.center)
        self.gold = self.settings.starting_gold
        self.base_health = self.settings.starting_base_health
        self.nextwavetime = int(self.settings.wave_interval * 1.5)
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
        self.scoreboard = Scoreboard(self)
        self.background = pygame.image.load('images/background.bmp')
        self.menu = Menu(self)

        self.towers = pygame.sprite.Group()
        self.buttons = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.area_effects = pygame.sprite.Group()

        #enemy = Enemy(self, "miner", (50, 380))
        #self.enemies.add(enemy)

        self.game_active = False

    def run_game(self):
        """Run the game."""
        while True:
            self.check_keys()
            if self.game_active == True:
                self.menu.update()
                self.towers.update()
                self.projectiles.update()
                self.area_effects.update()
                self.enemies.update()
                self._check_waves()
            self.update_screen()
            self.clock.tick(60)

    def check_keys(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._key_pressed(event)
            elif event.type == pygame.KEYUP:
                self._key_unpressed(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_clicks(mouse_pos)

    def _key_pressed(self, event):
        """Check when a key is pressed."""
        if event.key == pygame.K_DELETE:
            sys.exit()
        elif event.key == pygame.K_s:
            mouse_pos = pygame.mouse.get_pos()
            for tower in self.towers:
                if tower.rect.collidepoint(mouse_pos):
                    tower.open_salvage_menu()

    def _key_unpressed(self, event):
        """Check when a key is unpressed."""
        pass

    def _check_clicks(self, mouse_pos):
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
        for button in self.buttons:
            if button.rect.collidepoint(mouse_pos):
                button.clicked()


    def reset(self):
        """Reset the game."""
        self.gold = self.settings.starting_gold
        self.base_health = self.settings.starting_base_health
        self.nextwavetime = int(self.settings.wave_interval * 1.5)
        self.enemies_to_spawn = 0
        self.next_enemy_types = []
        self.wave = 0
        self.enemy_interval = self.settings.enemy_interval
        self.wave_enemy_interval = self.settings.enemy_interval
        self.enemy_health_modifier = 1
        self.enemy_value_modifier = 1
        self.enemy_speed_modifier = 1
        self.enemy_item_frequency_multiplier = 1
        self.place_towers()
        self.enemies.empty()
        self.projectiles.empty()
        self.area_effects.empty()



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

    def update_screen(self):
        """Update the screen."""
        self.screen.blit(self.background, (0, 0))

        for tower in self.towers:
            tower.draw(self.screen)
        for button in self.buttons:
            button.show_button()
        
        if self.game_active:

            if self.menu.showing:
                self.menu.display()
            self.scoreboard.show_score()
            self.screen.fill(self.path_color, self.shortcut)
            for enemy in self.enemies:
                enemy.draw()
            self.projectiles.draw(self.screen)
            self.area_effects.draw(self.screen)
        if self.base_health <= 0:
            self.screen.blit(self.you_lose, (0, 0))
        if not self.game_active:
            self.start_button.show_button()
        pygame.display.flip()

    def _check_waves(self):
        """Check if a new wave or enemy needs to be spawned."""
        if self.enemies_to_spawn > 0:
            self._spawn_enemy()
        if len(self.enemies) == 0 and self.enemies_to_spawn <= 0:
            if self.shortcut_length > 0 and self.shortcut_rounds >= self.settings.shortcut_rounds:
                self.change_shortcut_length(-((180 / self.settings.wave_interval) / self.settings.rounds_to_clear_shortcut))
            self.nextwavetime -= 1
            if self.nextwavetime % 60 == 0:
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
                self.wave_enemy_interval = 1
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
                self.next_enemy_types = ["zombie","zombie","zombie","digger","zombie","zombie","zombie","zombie","zombie","zombie","zombie","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","skeleton","miner","miner","blaze","blaze","frozen","frozen","ninja"]
                self.enemy_value_modifier = 0.25
                self.enemy_speed_modifier = 1.25
        if self.wave > 10:
            self.enemy_health_modifier += self.settings.enemy_health_modifier_addition_amount
            self.enemy_speed_modifier += self.settings.enemy_speed_modifier_addition_amount
            self.enemy_item_frequency_multiplier += self.settings.enemy_item_frequency_multiplier_addition_amount
            self.enemies_to_spawn = 15 + self.wave
            self.wave_enemy_interval = 60
            self.next_enemy_types = ["random"]

        enemy = Enemy(self, self.next_enemy_types[0])
        self.enemies.add(enemy)
        if len(self.next_enemy_types) > 1:
            self.next_enemy_types.pop(0)
        self.enemies_to_spawn -= 1
        self.enemy_interval = self.wave_enemy_interval

if __name__ == '__main__':
    # Make a game instance and run the game
    game = TowerDefense()
    game.run_game()