"""Base class bersama untuk karakter Dino dan Boss."""

import settings


class Character:
    """Menyimpan atribut dasar pertarungan, sprite, dan helper render karakter."""

    def __init__(self, name, max_hp, attack_damage, base_pos, asset_key, image=None):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack_damage = attack_damage
        self.base_pos = base_pos
        self.asset_key = asset_key
        self.image = image
        self.offset_x = 0

    def take_damage(self, amount):
        """Mengurangi HP karakter dan menjaganya agar tidak pernah negatif."""
        self.hp = max(0, self.hp - max(0, amount))

    def attack(self, target):
        """Menyerang karakter lawan sebesar attack_damage."""
        target.take_damage(self.attack_damage)
        return self.attack_damage

    def is_alive(self):
        """Mengembalikan True jika HP karakter masih di atas 0."""
        return self.hp > 0

    def load_sprite(self, assets):
        """Memuat gambar karakter dari AssetManager sesuai ukuran di settings.IMAGE_SIZES."""
        size = settings.IMAGE_SIZES.get(self.asset_key, settings.IMAGE_SIZES["dino"])
        self.image = assets.get_image(self.asset_key, size)

    def draw(self, surface):
        """Menggambar sprite karakter pada posisi saat ini."""
        if self.image is not None:
            rect = self.image.get_rect(center=(self.base_pos[0] + self.offset_x, self.base_pos[1]))
            surface.blit(self.image, rect)
