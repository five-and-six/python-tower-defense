from pygame.sprite import Sprite
import pygame

class Range(Sprite):
    """The viewing range of a tower."""

    def __init__(self, width, height, centerpos = (0, 0)):
        """Initialize the range."""
        super().__init__()
        preimage = pygame.image.load('images/range.bmp')
        self.image = pygame.transform.scale(preimage, (width, height))

        self.rect = self.image.get_rect()
        self.rect.center = centerpos