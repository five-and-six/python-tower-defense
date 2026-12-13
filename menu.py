import pygame
from pygame.sprite import Sprite

class Menu(Sprite):
    """The menu for actions"""

    def __init__(self, game):
        """Initialize the menu."""
        super().__init__()
        self.game = game
        self.rect = pygame.Rect(900, 0, 300, 840)
        self.mode = "None"
        self.color = (100, 100, 100)
        self.red_color = (200, 0, 0)

        self.showing = False

    def update(self):
        """Update the menu"""
        pass

    def clicked(self):
        """Respond to the menu being clicked."""
        print("Clicked")

    def display(self):
        """Display the menu on the screen."""
        self.game.screen.fill(self.color, self.rect)

    def activate(self):
        """Open the menu."""
        self.showing = True

    def close(self):
        """Close the menu."""
        self.showing = False

    def reset(self):
        pass