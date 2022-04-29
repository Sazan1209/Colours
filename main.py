from typing import List, Tuple

import pygame
from pygame import image as p_image, sprite as p_sprite, rect as p_rect

RESOLUTION = (1000, 1000)
BUTTON_COORD_X = [59, 248, 437, 626, 815]
BUTTON_COORD_Y = [255, 418, 581]
VICTORY_SCREEN_DURATION = 1000
VICTORY_SCREEN_DELAY = 300
VICTORY_SCREEN_WIDTH = 378
VICTORY_SCREEN_HEIGHT = 189
TILE_SIZE = 63
ASSET_DIR = "assets/"
DIR_OFFSET = {"UP": (0, -1), "RIGHT": (1, 0), "DOWN": (0, 1), "LEFT": (-1, 0)}
victory_flag = False
map_offset = (0, 0)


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
        self.rect = self.rect.move(map_offset[0], map_offset[1])

    def __init__(self, file: str, group: p_sprite.Group, coord=(0, 0), colour="") -> None:
        """Создаёт раскрашиваемый спрайт и добавляет его в группу.

        Текстура спрайта загружается из файла file + colour + .png.
        group указывает группу, в которую будет добавлен спрайт.
        file указывает файл, из которого загружается текстура.
        сolour указывает цвет.

        """
        new_coord = (coord[0] * TILE_SIZE + map_offset[0], coord[1] * TILE_SIZE + map_offset[1])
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
        if new_colour == "NONE":
            return
        self.background.change_colour(new_colour)
        self.centre_colour = new_colour
        if self.bord_colour != new_colour:
            self.uncolored_tiles.add(self)
        else:
            if self in self.uncolored_tiles:
                self.uncolored_tiles.remove(self)
        if len(self.uncolored_tiles) == 0:
            global victory_flag
            victory_flag = True

    def __init__(self, bord_colour: str, centre_colour: str, group: p_sprite.Group, coord: Tuple[int, int]) -> None:
        """Создаёт тайл.

        coord - координаты на игровом поле.
        colour - цвет, может быть равен "RED", "BLUE", "GREEN", "NONE".
        group - группа, куда добавляются все спрайты тайла

        """
        self.background = ColoredSprite("Background", group, coord, centre_colour)
        self.texture = ColoredSprite("Border", group, coord, bord_colour)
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
        """Врзвращает false"""
        return False


class GameMap:
    def __init__(self, level_tiles: List[List[Tile]]):
        """Создаёт игровое поле с тайлами level_tiles"""
        self.grid = level_tiles

    def get_tile(self, coord: Tuple[int, int]) -> Tile:
        """Возвращает тайл с координатами coord"""
        return self.grid[coord[1]][coord[0]]


class Level:
    clrs = {'B': 'BLUE', 'G': 'GREEN', 'R': 'RED', 'N': 'NONE'}
    dirs = {'U': "UP", 'R': 'RIGHT', "D": "DOWN", "L": "LEFT"}
    tiles = {'B': "Wall", 'W': 'ColourWell', 'C': 'ColorableTile', 'D': "Door", 'L': 'Lever', 'S': 'SwitchWell'}
    door_subtypes = {'L': "LeverDoor", 'O': 'OneWayDoor', 'C': 'ColourDoor'}
    switch = {'T': True, 'F': False}

    def __init__(self, level_num: int) -> None:
        """Запускает уровень под номером level_num"""
        self.group = p_sprite.Group()
        file = open("level" + str(level_num) + '.txt', "r")
        col, row = file.readline().split(' ')
        col, row = int(col), int(row)
        global map_offset
        map_offset = ((RESOLUTION[0] - TILE_SIZE * col) // 2, (RESOLUTION[1] - TILE_SIZE * row) // 2)
        player_x, player_y, player_col = file.readline().split(' ')
        player_x, player_y = int(player_x), int(player_y)
        level_desc = [y.split(' ') for y in file.readlines()]
        level_tiles = [[self.load_tile(level_desc[y][x], (x, y)) for x in range(col)] for y in range(row)]
        self.game_map = GameMap(level_tiles)
        self.player = Player(self.group, self.game_map, (player_x, player_y), self.clrs[player_col[0]])

    def load_tile(self, curr: str, coord: Tuple[int, int]) -> Tile:
        """Создаёт тайл

        curr - спецификации. Первая буква спцификации указывает тип тайла, последующие - параметры

        """
        if self.tiles.get(curr[0]) is None:
            return EmptyTile()
        tile_type = self.tiles[curr[0]]
        if tile_type == "Wall":
            return Wall(self.group, coord)
        elif tile_type == 'ColourWell':
            return ColourWell(self.clrs[curr[1]], self.group, coord)
        elif tile_type == 'ColorableTile':
            return ColorableTile(self.clrs[curr[2]], self.clrs[curr[1]], self.group, coord)
        elif tile_type == 'Door':
            tile_subtype = self.door_subtypes[curr[1]]
            if tile_subtype == "LeverDoor":
                return LeverDoor(self.group, coord, self.clrs[curr[2]])
            elif tile_subtype == "OneWayDoor":
                return OneWayDoor(self.group, coord, self.dirs[curr[2]])
            elif tile_subtype == 'ColourDoor':
                return ColourDoor(self.group, coord, self.clrs[curr[2]])
        elif tile_type == 'Lever':
            return Lever(self.group, coord, self.clrs[curr[1]], self.switch[curr[2]])
        elif tile_type == 'SwitchWell':
            return SwitchColourWell(self.group, coord, self.clrs[curr[1]])


class MenuButton:
    def __init__(self, group: p_sprite.Group, button_num: int, coord: Tuple[int, int]) -> None:
        """Создаёт кнопку меню.

        coord - координаты в пикселях.
        group - группа, куда добавляются все спрайты тайла
        buttom_num - номер кнопки

        """
        self.rect = p_rect.Rect(*coord, 126, 63)
        self.background = RegularSprite(group, "ButtonBorder", self.rect)
        self.text = RegularSprite(group, "Button" + str(button_num), self.rect)
        self.button_num = button_num

    def is_pressed(self, coord: Tuple[int, int]) -> None:
        """Возвращает true, если кнопка была нажата.

        coord указывает координаты нажатия

        """
        return self.rect.collidepoint(*coord)


class Game:
    def menu_loop(self) -> None:
        """Запускает меню. Все ранее созданные графические объекты стираются"""
        self.group = p_sprite.Group()
        button_num = 1
        button_list = []
        for y_coord in BUTTON_COORD_Y:
            for x_coord in BUTTON_COORD_X:
                button_list.append(MenuButton(self.group, button_num, (x_coord, y_coord)))
                button_num += 1
        while self.working:
            self.render()
            event = pygame.event.poll()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit()
            elif event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.MOUSEBUTTONUP:
                pos = pygame.mouse.get_pos()
                for curr in button_list:
                    if curr.is_pressed(pos):
                        button_group = self.group
                        self.level_loop(curr.button_num)
                        self.group = button_group
                        break

    def level_loop(self, level_num: int) -> None:
        """Запускает уровень под номером level_num. Все ранее созданные графические объекты стираются"""
        level = Level(level_num)
        self.group = level.group
        global victory_flag
        victory_flag = False
        while self.working:
            self.render()
            event = pygame.event.poll()
            if event.type == pygame.KEYDOWN:
                move = {pygame.K_DOWN: "DOWN", pygame.K_UP: "UP", pygame.K_RIGHT: "RIGHT", pygame.K_LEFT: "LEFT"}
                if event.key in move.keys():
                    level.player.move(move[event.key])
                elif event.key == pygame.K_ESCAPE:
                    return
            elif event.type == pygame.QUIT:
                self.quit()
                return
            if victory_flag:
                self.win()
                return

    def __init__(self) -> None:
        self.working = True
        pygame.init()
        self.disp = pygame.display.set_mode(RESOLUTION)
        self.group = p_sprite.Group()

    def win(self) -> None:
        """Показывает экран победы"""
        end = pygame.time.get_ticks() + VICTORY_SCREEN_DELAY
        while pygame.time.get_ticks() < end:
            self.render()
        rect = p_rect.Rect((RESOLUTION[0] - VICTORY_SCREEN_WIDTH) // 2,
                           (RESOLUTION[1] - VICTORY_SCREEN_HEIGHT) // 2,
                           0, 0)
        RegularSprite(self.group, "Victory", rect)
        end += VICTORY_SCREEN_DURATION
        while pygame.time.get_ticks() < end:
            self.render()

    def render(self) -> None:
        """Рендерит графические объекты"""
        self.group.update()
        self.disp.fill((158, 158, 158))
        self.group.draw(self.disp)
        pygame.display.update()

    def quit(self) -> None:
        """Завершает работу игры"""
        pygame.quit()
        self.working = False


if __name__ == "__main__":
    game = Game()
    game.menu_loop()
