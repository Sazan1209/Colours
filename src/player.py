from typing import Tuple
from pygame import sprite as p_sprite
from src.sprites import MovableSprite
from src.globals import DIR_OFFSET, TILE_SIZE


class Player:

    def move(self, move_dir: str) -> None:
        """Игрок делает шаг по игровому полю

        Если игрок не может двигаться в этом направлении или не закончилась предыдущая анимация движения,
        ничего не происходит.
        move_dir может быть равно "UP", "RIGHT", "DOWN", "LEFT".

        """
        if self.texture.is_moving() or self.background.is_moving():
            return
        offset = DIR_OFFSET[move_dir]
        new_coord = (self.coord[0] + offset[0], self.coord[1] + offset[1])
        curr = self.game_map.get_tile(new_coord)
        if not curr.is_passable(self):
            return
        self.coord = new_coord
        curr.press(self)
        self.background.animated_move(offset, TILE_SIZE)
        self.texture.animated_move(offset, TILE_SIZE)

    def set_coord(self, new_coord: Tuple[int, int]) -> None:
        """Перемещает игрока на клетку игрового поля

        Не происходит активации этой клетки
        coord - координаты клетки на игровом поле

        """
        self.coord = new_coord
        self.texture.set_coord(new_coord)
        self.background.set_coord(new_coord)

    def change_colour(self, colour: str) -> None:
        """Меняет цвет игрока

        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE"

        """
        self.colour = colour
        self.background.change_colour(colour)

    def __init__(self, group: p_sprite.Group, game_map, coord: Tuple[int, int], colour: str) -> None:
        """Создаёт игрока.

        coord - координаты клетки на игровом поле
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE"
        group - группа, куда добавляются все спрайты игрока

        """
        self.background = MovableSprite("PlayerBackground", group, coord, colour)
        self.texture = MovableSprite("Player", group, coord)
        self.coord = coord
        self.game_map = game_map
        self.colour = colour
