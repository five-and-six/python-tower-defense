class Settings:
    """The settings for the game."""

    def __init__(self):
        """Initialize the settings."""
        self.screen_width = 1200
        self.screen_height = 840
        self.background_color = (50, 50, 50)

        # Game settings
        self.starting_gold = 1800
        self.starting_base_health = 1
        self.wave_interval = 600
        self.enemy_interval = 80 # (This isn't used)
        self.enemy_amount_modifier = 1
        # The amount to add to the multiplier of the enemies' stats each round in the endless challenge. (0 turns this off)
        self.enemy_health_modifier_addition_amount = 0.05
        self.enemy_speed_modifier_addition_amount = 0.05
        self.enemy_item_frequency_multiplier_addition_amount = 0.1
        self.shortcut_rounds = 3
        self.rounds_to_clear_shortcut = 1

        # Position settings

        # Tower settings:
        self.tower_health = 10

        # Enemy settings
        # Multipliers for the enemies' stats (1 is normal)
        self.enemy_health_modifier = 1
        self.enemy_value_modifier = 1
        self.enemy_damage_modifier = 1
        self.enemy_speed_modifier = 1
        self.enemy_item_frequency_multiplier = 1
        self.slowness_speed_multiplier = 0.25