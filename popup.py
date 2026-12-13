import pygame.font

class Popup:
    """A popup or tooltip."""

    def __init__(self, game, owner, message, centerpos, size = 24, buttons = []):
        """Initialize the message."""
        self.screen = game.screen
        #self.screen_rect = game.screen.get_rect()
        self.settings = game.settings
        self.button_group = game.buttons

        self.text_color = (125, 125, 125)
        self.font = pygame.font.SysFont(None, size)
        self.image = self.font.render(message, True, self.text_color, self.settings.background_color)

        self.rect = self.image.get_rect()
        self.rect.center = centerpos

        self.buttons = buttons
        if self.buttons is not []:
            number = 1
            for button in self.buttons:
                button.number = number
                button.move_top((self.rect.centerx, self.rect.bottom + 10))
                game.buttons.add(button)
                number += 1
        self.owner = owner

    def update(self):
        """Update this popup."""
        if self.buttons is not []:
            for button in self.buttons:
                if button.pressed:
                    #try:
                        button.pressed = False
                        self.owner.popup_button_clicked(button.number)
                    #except AttributeError:
                    #    print("Object does not have a popup_button_clicked action!")

    def delete(self):
        """Delete the popup."""
        for button in self.buttons:
            self.button_group.remove(button)
        self.buttons = []
        
    def show(self):
        """Show this popup."""
        self.screen.blit(self.image, self.rect)