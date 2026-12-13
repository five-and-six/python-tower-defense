import pygame.font
from settings import Settings
from pygame.sprite import Sprite

class Button(Sprite):
    """A button."""

    def __init__(self, game, message, center_pos, fontsize = 48, y_offset = 0):
        """Initialize the button's attributes."""
        super().__init__()
        self.settings = Settings()
        self.screen = game.screen
        self.screen_rect = self.screen.get_rect()
        self.screen_recty = self.settings.screen_height
        self.screen_rectx = self.settings.screen_width

        # Set the dimensions and properties of the button.
        #self.width, self.height = 200, 50
        self.button_color = (0, 135, 0)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, fontsize)

        self.image = self.font.render(message, True, self.text_color, self.button_color)
        # Place the button.
        self.rect = self.image.get_rect()
        self.rect.center = center_pos
        self.y_offset = y_offset
        self.fill_rect = pygame.Rect(self.rect.centerx, self.rect.centery, self.rect.width * 1.2, self.rect.height * 1.2)
        self.fill_rect.center = self.rect.center
        self.number = 0

        self.pressed = False

    def clicked(self):
        """When this button is clicked."""
        self.pressed = True

    def move(self, center_pos):
        """Move the button"""
        self.rect.center = center_pos
        self.fill_rect.center = self.rect.center

    def move_top(self, top_pos):
        """Move the button"""
        self.rect.centerx = top_pos[0]
        self.rect.top = top_pos[1] + self.y_offset
        self.fill_rect.center = self.rect.center

    def show_button(self):
        """Draw the button."""
        self.screen.fill(self.button_color, self.fill_rect)
        self.screen.blit(self.image, self.rect)