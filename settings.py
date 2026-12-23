class Settings:
    """The settings for the game."""

    def __init__(self):
        """Initialize the settings."""
        self.web = True
        # Screen settings
        self.screen_width = 1200
        self.screen_height = 840
        self.background_color = (50, 50, 50)

        # Game settings

        # easy, normal, hard, or insane
        self.difficulty = "normal"

        if self.difficulty == "normal":
            self.starting_gold = 1800
            self.starting_base_health = 1
            self.wave_interval = 600
            self.enemy_interval = 80 # (This isn't used, but keep it here)
            self.enemy_amount_modifier = 1
            # The amount to add to the multiplier of the enemies' stats each round in the endless challenge. (0 turns this off)
            self.enemy_health_modifier_addition_amount = 0.05
            self.enemy_speed_modifier_addition_amount = 0.05
            self.enemy_item_frequency_multiplier_addition_amount = 0.1
            self.shortcut_rounds = 2
            self.rounds_to_clear_shortcut = 1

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

        elif self.difficulty == "easy":
            self.starting_gold = 240
            self.starting_base_health = 3
            self.wave_interval = 600
            self.enemy_interval = 80
            self.enemy_amount_modifier = 0.5
            # The amount to add to the multiplier of the enemies' stats each round in the endless challenge. (0 turns this off)
            self.enemy_health_modifier_addition_amount = 0.025
            self.enemy_speed_modifier_addition_amount = 0.025
            self.enemy_item_frequency_multiplier_addition_amount = 0.05
            self.shortcut_rounds = 2
            self.rounds_to_clear_shortcut = 1

        # Tower settings:
            self.tower_health = 15

        # Enemy settings
        # Multipliers for the enemies' stats (1 is normal)
            self.enemy_health_modifier = 0.75
            self.enemy_value_modifier = 1.25
            self.enemy_damage_modifier = 1
            self.enemy_speed_modifier = 0.75
            self.enemy_item_frequency_multiplier = 0.75
            self.slowness_speed_multiplier = 0.5

        elif self.difficulty == "hard":
            self.starting_gold = 180
            self.starting_base_health = 1
            self.wave_interval = 300
            self.enemy_interval = 80
            self.enemy_amount_modifier = 1.25
            # The amount to add to the multiplier of the enemies' stats each round in the endless challenge. (0 turns this off)
            self.enemy_health_modifier_addition_amount = 0.055
            self.enemy_speed_modifier_addition_amount = 0.055
            self.enemy_item_frequency_multiplier_addition_amount = 0.15
            self.shortcut_rounds = 4
            self.rounds_to_clear_shortcut = 2

        # Tower settings:
            self.tower_health = 7

        # Enemy settings
        # Multipliers for the enemies' stats (1 is normal)
            self.enemy_health_modifier = 1.25
            self.enemy_value_modifier = 1
            self.enemy_damage_modifier = 1
            self.enemy_speed_modifier = 1.15
            self.enemy_item_frequency_multiplier = 1.25
            self.slowness_speed_multiplier = 0.2

        elif self.difficulty == "insane":
            self.starting_gold = 180
            self.starting_base_health = 1
            self.wave_interval = 120
            self.enemy_interval = 80
            self.enemy_amount_modifier = 2
            # The amount to add to the multiplier of the enemies' stats each round in the endless challenge. (0 turns this off)
            self.enemy_health_modifier_addition_amount = 0.075
            self.enemy_speed_modifier_addition_amount = 0.075
            self.enemy_item_frequency_multiplier_addition_amount = 0.3
            self.shortcut_rounds = 5
            self.rounds_to_clear_shortcut = 2

        # Tower settings:
            self.tower_health = 4

        # Enemy settings
        # Multipliers for the enemies' stats (1 is normal)
            self.enemy_health_modifier = 1.5
            self.enemy_value_modifier = 1
            self.enemy_damage_modifier = 1
            self.enemy_speed_modifier = 1.2
            self.enemy_item_frequency_multiplier = 1.5
            self.slowness_speed_multiplier = 0.1