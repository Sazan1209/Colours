import pygame
import src.globals as my_globals
from typing import Tuple
from pygame import image as p_image, sprite as p_sprite, rect as p_rect
from src.globals import ASSET_DIR, TILE_SIZE


class TextureCache:
    textures = {}

    @classmethod
    def load_texture(cls, file_name: str) -> pygame.Surface:
        """Загружает текстуру. Кэширует запросы.

        Работает только с .png файлами. Если указано название фала с другим расширением поведение не определено.
        file_name указывает файл, из которого загружается текстура. В file_name должно быть название
        файла без расширения.

        """
        if cls.textures.get(file_name) is not None:
            return cls.textures[file_name]
        cls.textures[file_name] = p_image.load(ASSET_DIR + file_name + ".png")
        return cls.textures[file_name]


class RegularSprite(p_sprite.Sprite):
    def __init__(self, group: p_sprite.Group, file: str, rect: p_rect.Rect) -> None:
        """Создаёт базовый спрайт и добавляет его в группу.

        group указывает группу, в которую будет добавлен спрайт.
        file_name указывает файл, из которого загружается текстура. В file_name должно быть название
        файла без расширения
        rect указывает

        """
        super(RegularSprite, self).__init__(group)
        self.image = TextureCache.load_texture(file)
        self.rect = rect


class ColoredSprite(RegularSprite):
    def move(self, offset: Tuple[int, int]) -> None:
        """Двигает спрайт на offset в пикселях"""
        self.rect = self.rect.move(offset[0], offset[1])

    def set_coord(self, new_coord: Tuple[int, int]) -> None:
        """Перемещает спрайт в точку с координатами coord"""
        self.rect = p_rect.Rect(new_coord[0] * TILE_SIZE, new_coord[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.rect = self.rect.move(*globals.map_offset)

    def __init__(self, file: str, group: p_sprite.Group, coord=(0, 0), colour="") -> None:
        """Создаёт раскрашиваемый спрайт и добавляет его в группу.

        Текстура спрайта загружается из файла file + colour + .png.
        group указывает группу, в которую будет добавлен спрайт.
        file указывает файл, из которого загружается текстура.
        сolour указывает цвет.

        """
        new_coord = (coord[0] * TILE_SIZE + my_globals.map_offset[0], coord[1] * TILE_SIZE + my_globals.map_offset[1])
        rect = p_rect.Rect(*new_coord, TILE_SIZE, TILE_SIZE)
        super(ColoredSprite, self).__init__(group, file + colour, rect)
        self.file = file

    def change_colour(self, colour: str) -> None:
        """Меняет цвет текстуры. Для корректной работы нужно, что бы файл имел вид nameCOLOUR.png"""
        self.image = TextureCache.load_texture(self.file + colour)


class MovableSprite(ColoredSprite):
    def __init__(self, file: str, group: p_sprite.Group, coord=(0, 0), colour="") -> None:
        """Создаёт движимый спрайт и добавляет его в группу.

        Текстура спрайта загружается из файла file + colour + .png.
        group указывает группу, в которую будет добавлен спрайт.
        file указывает файл, из которого загружается текстура.
        сolour указывает цвет.

        """
        super(MovableSprite, self).__init__(file, group, coord, colour)
        self.__is_moving = False
        self.__time = 0
        self.__speed = (0, 0)

    def animated_move(self, speed: Tuple[int, int], time: int) -> None:
        """Выставляет анимацию движения.

        Speed указывает то насколько должен сдвинуться спрайт за один вызов функции update.
        time указывает кол-во вызовов update перед окончанием анимации

        """
        self.__is_moving = True
        self.__time = time
        self.__speed = speed

    def update(self) -> None:
        """Двигает спрайт, если спрайт двигается. Иначе ничего не делает"""
        if not self.__is_moving:
            return
        self.move(self.__speed)
        self.__time -= 1
        if self.__time == 0:
            self.__is_moving = False

    def is_moving(self) -> bool:
        """Возвращает, закончилась ли анимация движения"""
        return self.__is_moving
