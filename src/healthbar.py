class HealthBar:
    symbol_remaining: str = "█"
    symbol_lost: str = "_"
    barrier: str = "|"
    colors: dict = {"red": "\033[91m",
                    "purple": "\33[95m",
                    "blue": "\33[34m",
                    "blue2": "\33[36m",
                    "blue3": "\33[96m",
                    "green": "\033[92m",
                    "green2": "\033[32m",
                    "brown": "\33[33m",
                    "yellow": "\33[93m",
                    "grey": "\33[37m",
                    "default": "\033[0m"
                    }

    def __init__(self,
                 entity,
                 length: int = 20,
                 is_colored: bool = True,
                 color: str = "") -> None:
        self.entity = entity
        self.length = length
        self.max_value = entity.health_max
        self.current_value = entity.health

        self.is_colored = is_colored
        self.color_name = color
        self.color = self.colors.get(color, self.colors['default'])

    def update(self) -> None:
        self.current_value = self.entity.health

    @classmethod
    def meter(cls, current, maximum, length=20, color="green", *, plain=False):
        """One inline bar for menus, health, mana or experience."""
        current = max(0, min(maximum, current))
        filled = round(current / maximum * length) if maximum > 0 else 0
        if current and current < maximum:
            filled = max(1, min(length-1, filled))
        if plain:
            return "[" + "#" * filled + "-" * (length-filled) + "]"
        start = cls.colors.get(color, "")
        reset = cls.colors["default"] if start else ""
        return (cls.barrier + start + cls.symbol_remaining * filled + reset
                + cls.symbol_lost * (length-filled) + cls.barrier)

    def draw(self) -> None:
        self.update()
        print(f"{self.entity.name}'s HEALTH: {self.entity.health}/{self.entity.health_max}")
        print(self.meter(self.current_value, self.max_value, self.length,
                         self.color_name if self.is_colored else ""))
