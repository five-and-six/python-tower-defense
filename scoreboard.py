import pygame.font

class Scoreboard:
    """A scoreboard for the game."""

    def __init__(self, game):
        """Initialize the scoreboard."""
        self.game = game
        self.screen_rect = game.screen.get_rect()

        # Scoring information
        self.gold_text_color = (120, 20, 20)
        self.health_text_color = (250, 40, 40)
        self.nextwave_text_color = (80, 80, 80)
        self.wave_text_color = (200, 110, 110)
        self.enemies_text_color = (220, 50, 50)
        self.font = pygame.font.SysFont(None, 48)
        #self.health_font = pygame.font.SysFont(None, 24)
        self.prep_score()

    def prep_score(self):
        """Prepare the scoreboard image."""
        gold_str = f"Gold: {str(self.game.gold)}"
        self.gold_image = self.font.render(gold_str, True, self.gold_text_color, self.game.settings.background_color)

        health_str = f"Base: {str(self.game.base_health)}"
        self.health_image = self.font.render(health_str, True, self.health_text_color, self.game.settings.background_color)

        nextwave_str = f"{str(int(self.game.nextwavetime / 60))}"
        self.nextwave_image = self.font.render(nextwave_str, True, self.nextwave_text_color, self.game.settings.background_color)

        wave_str = f"Wave {str(int(self.game.wave))}"
        self.wave_image = self.font.render(wave_str, True, self.wave_text_color, self.game.settings.background_color)

        enemies_str = f"{str(int(len(self.game.enemies) + self.game.enemies_to_spawn))}"
        self.enemies_image = self.font.render(enemies_str, True, self.enemies_text_color, self.game.settings.background_color)

        # Display the information at the top right of the screen.

        self.gold_rect = self.gold_image.get_rect()
        self.gold_rect.right = self.screen_rect.right - 20
        self.gold_rect.top = 20

        self.health_rect = self.gold_image.get_rect()
        self.health_rect.centerx = self.screen_rect.centerx
        self.health_rect.top = 5

        self.nextwave_rect = self.nextwave_image.get_rect()
        self.nextwave_rect.left = self.nextwave_rect.left + 20
        self.nextwave_rect.top = 300

        self.wave_rect = self.wave_image.get_rect()
        self.wave_rect.left = self.wave_rect.left + 10
        self.wave_rect.top = 485

        self.enemies_rect = self.enemies_image.get_rect()
        self.enemies_rect.left = self.enemies_rect.left + 20
        self.enemies_rect.top = 300
        
    def show_score(self):
        """Show the scores on the screen."""
        self.game.screen.blit(self.gold_image, self.gold_rect)
        self.game.screen.blit(self.health_image, self.health_rect)
        if len(self.game.enemies) <= 0:
            self.game.screen.blit(self.nextwave_image, self.nextwave_rect)
        else:
            self.game.screen.blit(self.enemies_image, self.enemies_rect)
        self.game.screen.blit(self.wave_image, self.wave_rect)