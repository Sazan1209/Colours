import src.globals as my_globals
from typing import Tuple
from pygame import sprite as p_sprite
from src.sprites import ColoredSprite
from src.globals import DIR_OFFSET
from src.player import Player
from src.sound_cache import SoundCache


class Tile:
    def press(self, player) -> None:
        """Функция, которая описывает поведение клетки, когда на неё наступает игрок

        Функция должна вызываться перед тем как поменяются координаты игрока, т.к. некоторым тайлам необходимо знать
        откуда был сделан ход игрока

        """
        pass

    def is_passable(self, player) -> bool:
        """Может ли игрок пройти по клетке"""
        pass


class ColourWell(Tile):
    def is_passable(self, player) -> bool:
        """Возвращает true"""
        return True

    def press(self, player) -> None:
        """Меняет цвет игрока на цвет тайла"""
        player.change_colour(self.colour)

    def __init__(self, colour: str, group: p_sprite.Group, coord: Tuple[int, int]) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        self.background = ColoredSprite("Background", group, coord, colour)
        self.texture = ColoredSprite("Well", group, coord)
        self.colour = colour


class ColorableTile(Tile):
    uncolored_tiles = set()

    def is_passable(self, player) -> bool:
        """Возвращает true"""
        return True

    def press(self, player: Player) -> None:
        """Меняет цвет центра на цвет игрока.

        Если цвет игрока "NONE" ничего не делает. Если у всех тайлов этого типа цвет границы
        совпадает с цветом центра victory_flag выставляется true

        """
        new_colour = player.colour
        if new_colour == "NONE" or new_colour == self.centre_colour:
            return
        self.sound.play()
        self.background.change_colour(new_colour)
        self.centre_colour = new_colour
        if self.bord_colour != new_colour:
            self.uncolored_tiles.add(self)
        else:
            if self in self.uncolored_tiles:
                self.uncolored_tiles.remove(self)
        if len(self.uncolored_tiles) == 0:
            my_globals.victory_flag = True

    def __init__(self, bord_colour: str, centre_colour: str, group: p_sprite.Group, coord: Tuple[int, int]) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        self.background = ColoredSprite("Background", group, coord, centre_colour)
        self.texture = ColoredSprite("Border", group, coord, bord_colour)
        self.sound = SoundCache.get_sound("Plop")
        self.centre_colour = centre_colour
        self.bord_colour = bord_colour
        self.coord = coord
        if centre_colour != bord_colour:
            self.uncolored_tiles.add(self)


class Wall(Tile):
    def is_passable(self, player: Player) -> bool:
        """Возвращает false"""
        return False

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int]) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        group - группа, куда добавляются все спрайты тайла

        """
        self.texture = ColoredSprite("Wall", group, coord)


class OneWayDoor(Tile):
    def is_passable(self, player) -> bool:
        """Если игрок стоит с правильной стороны, возвращает true, иначе false"""
        return player.coord == self.allowed_coord

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], mov_dir: str) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        mov_dir - направление, с которого можно пройти дверь. Может быть равно "UP", "RIGHT", "DOWN", "LEFT".
        group - группа, куда добавляются все спрайты тайла

        """
        self.background = ColoredSprite("Door", group, coord)
        self.texture = ColoredSprite("OneWayDoor" + mov_dir, group, coord)
        self.allowed_coord = (coord[0] + DIR_OFFSET[mov_dir][0], coord[1] + DIR_OFFSET[mov_dir][1])


class ColourDoor(Tile):
    def is_passable(self, player) -> bool:
        """Если цвет игрока совпадает с цветом двери возвращает true иначе false"""
        return self.colour == player.colour

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        self.background = ColoredSprite("Door", group, coord)
        self.texture = ColoredSprite("ColourDoor" + colour, group, coord)
        self.colour = colour


class Lever(Tile):
    switch = {True: "ON", False: "OFF"}
    pressed = {"RED": False, "GREEN": False, "BLUE": False}

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str, switched: bool) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла
        switched - включён ли рычаг в начале уровня

        """
        self.background = ColoredSprite("Background", group, coord, colour)
        self.texture = ColoredSprite("Lever", group, coord, "OFF")
        self.switched = switched
        self.colour = colour
        if switched:
            self.pressed[colour] = True

    def press(self, player) -> None:
        """Меняет положение рычага на противоположное"""
        self.switched = not self.switched
        self.texture.change_colour(self.switch[self.switched])
        self.pressed[self.colour] = not self.pressed[self.colour]

    def is_passable(self, player) -> bool:
        """Возвращает true"""
        return True


class LeverDoorSprite(ColoredSprite):
    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str) -> None:
        """Создаёт спрайт двери.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        super(LeverDoorSprite, self).__init__("LeverDoor", group, coord, colour)
        self.colour = colour
        self.open = False

    def update(self, *args) -> None:
        """Проверяет, был ли нажат рычаг. Если был, меняет картинку двери на открытую"""
        if self.open != Lever.pressed[self.colour]:
            self.open = not self.open
            if not self.open:
                self.change_colour(self.colour)
            else:
                self.change_colour("NONE")


class LeverDoor(Tile):
    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        self.texture = ColoredSprite("Door", group, coord)
        self.background = LeverDoorSprite(group, coord, colour)

    def is_passable(self, player) -> bool:
        """Возвращает true если дверь открыта"""
        return self.background.open


class SwitchColourWell(ColourWell):
    NEXT = {"RED": 'GREEN', "GREEN": "BLUE", "BLUE": "RED"}

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        super(SwitchColourWell, self).__init__(colour, group, coord)
        self.texture = ColoredSprite("SwitchWell", group, coord)

    def press(self, player) -> None:
        """Меняет цвет игрока на текущий, после чего меняет цвет

        Цвета меняются по списку красный -> зелёный -> синий -> красный

        """
        super(SwitchColourWell, self).press(player)
        self.colour = self.NEXT[self.colour]
        self.background.change_colour(self.colour)


class EmptyTile(Tile):
    @classmethod
    def is_passable(cls, player) -> bool:
        """Возвращает false"""
        return False
