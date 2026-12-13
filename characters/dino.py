"""Class karakter pemain (Dino) dalam Quiz Battle."""

import settings
from characters import Character


class Dino(Character):
    """Merepresentasikan karakter pemain di sisi kiri arena."""

    def __init__(self, max_hp=100, attack_damage=25, image=None, name=None):
        super().__init__(
            name=name or settings.DINO_NAME,
            max_hp=max_hp,
            attack_damage=attack_damage,
            base_pos=(195, 310),
            asset_key="dino",
            image=image,
        )
