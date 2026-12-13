"""Class karakter musuh (Boss) untuk Level 1, Level 2, dan Level 3."""

from characters import Character


class Boss(Character):
    """Merepresentasikan Boss sesuai konfigurasi level."""

    def __init__(self, level=1, name="Naga cina", difficulty="Mudah", max_hp=100, attack_damage=25, image=None):
        super().__init__(
            name=name,
            max_hp=max_hp,
            attack_damage=attack_damage,
            base_pos=(1085, 305),
            asset_key=f"boss_level_{level}",
            image=image,
        )
        self.level = level
        self.difficulty = difficulty

    @classmethod
    def from_level_config(cls, level_cfg, assets=None):
        """Membuat objek Boss langsung dari konfigurasi levels.json."""
        boss = cls(
            level=level_cfg["level_number"],
            name=level_cfg["boss_name"],
            difficulty=level_cfg["difficulty"],
            max_hp=level_cfg["boss_hp"],
            attack_damage=level_cfg["boss_damage"],
        )
        if assets is not None:
            boss.load_sprite(assets)
        return boss
