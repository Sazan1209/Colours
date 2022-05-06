import pygame
import src.globals as my_globals
from typing import List, Tuple
from pygame import rect as p_rect, sprite as p_sprite
from src.tiles import Tile, EmptyTile, Wall, ColourWell, ColorableTile, Lever, LeverDoor, \
    OneWayDoor, ColourDoor, SwitchColourWell
from src.globals import ASSET_DIR, RESOLUTION, TILE_SIZE, BUTTON_COORD_X, BUTTON_COORD_Y, \
    VICTORY_SCREEN_WIDTH, VICTORY_SCREEN_DELAY, VICTORY_SCREEN_HEIGHT, VICTORY_SCREEN_DURATION
from src.player import Player
from src.sprites import RegularSprite
from src.sound_cache import SoundCache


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
        file = open(ASSET_DIR + "level" + str(level_num) + '.txt', "r")
        col, row = file.readline().split(' ')
        col, row = int(col), int(row)
        my_globals.map_offset = ((RESOLUTION[0] - TILE_SIZE * col) // 2, (RESOLUTION[1] - TILE_SIZE * row) // 2)
        player_x, player_y, player_col = file.readline().split(' ')
        player_x, player_y = int(player_x), int(player_y)
        level_desc = [y.split(' ') for y in file.readlines()]
        level_tiles = [[self.load_tile(level_desc[y][x], (x, y)) for x in range(col)] for y in range(row)]
        self.game_map = GameMap(level_tiles)
        self.player = Player(self.group, self.game_map, (player_x, player_y), self.clrs[player_col[0]])

    def load_tile(self, curr: str, coord: Tuple[int, int]) -> Tile:
        """Создаёт тайл

        curr - спецификации. Первая буква спецификации указывает тип тайла, последующие - параметры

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
        button_num - номер кнопки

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
        my_globals.victory_flag = False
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
            if my_globals.victory_flag:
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
        sound = SoundCache.get_sound("Tada")
        sound.play()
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
