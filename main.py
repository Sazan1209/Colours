from typing import List, Tuple

import pygame
from pygame import image as p_image, sprite as p_sprite, rect as p_rect

RESOLUTION = (1000, 1000)
TILE_SIZE = 63
RED = 0
BLUE = 1
GREEN = 2
NONE = 3
ASSET_DIR = "assets/"
MOVE_DIRS = {"UP": (0, -1), "RIGHT": (1, 0), "DOWN": (0, 1), "LEFT": (-1, 0)}
victory_flag = False
map_offset = (0, 0)


class TextureCache:
    textures = {}

    @classmethod
    def load_texture(cls, file_name: str):
        if cls.textures.get(file_name) is not None:
            return cls.textures[file_name]
        cls.textures[file_name] = p_image.load(ASSET_DIR + file_name + ".png")
        return cls.textures[file_name]


class RegularSprite(p_sprite.Sprite):
    def __init__(self, group: p_sprite.Group, file: str, rect: p_rect.Rect):
        super(RegularSprite, self).__init__(group)
        self.image = TextureCache.load_texture(file)
        self.rect = rect


class ColoredSprite(RegularSprite):
    def move(self, offset: Tuple[int, int]):
        self.rect = self.rect.move(offset[0], offset[1])

    def set_coord(self, new_coord: Tuple[int, int]):
        self.rect = p_rect.Rect(new_coord[0] * TILE_SIZE, new_coord[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.rect = self.rect.move(map_offset[0], map_offset[1])

    def __init__(self, file: str, group: p_sprite.Group, coord=(0, 0), colour=""):
        new_coord = (coord[0] * TILE_SIZE + map_offset[0], coord[1] * TILE_SIZE + map_offset[1])
        rect = p_rect.Rect(*new_coord, TILE_SIZE, TILE_SIZE)
        super(ColoredSprite, self).__init__(group, file + colour, rect)
        self.file = file

    def change_colour(self, colour: str):
        self.image = TextureCache.load_texture(self.file + colour)


class MovableSprite(ColoredSprite):
    def __init__(self, file: str, group: p_sprite.Group, coord=(0, 0), colour=""):
        super(MovableSprite, self).__init__(file, group, coord, colour)
        self.__is_moving = False
        self.__dist = 0
        self.__speed = (0, 0)

    def animated_move(self, speed: Tuple[int, int], dist: int):
        self.__is_moving = True
        self.__dist = dist
        self.__speed = speed

    def update(self) -> None:
        if not self.__is_moving:
            return
        self.move(self.__speed)
        self.__dist -= 1
        if self.__dist == 0:
            self.__is_moving = False

    def is_moving(self):
        return self.__is_moving


class Tile:
    def press(self, player) -> None:
        pass

    def is_passable(self, player) -> bool:
        pass


class Player:

    def move(self, move_dir: str):
        if self.texture.is_moving() or self.background.is_moving():
            return
        print(move_dir)
        offset = MOVE_DIRS[move_dir]
        new_coord = (self.coord[0] + offset[0], self.coord[1] + offset[1])
        curr = self.game_map.get_tile(new_coord)
        if not curr.is_passable(self):
            return
        self.coord = new_coord
        curr.press(self)
        self.background.animated_move(offset, TILE_SIZE)
        self.texture.animated_move(offset, TILE_SIZE)

    def set_coord(self, new_coord: Tuple[int, int]):
        self.coord = new_coord
        self.texture.set_coord(new_coord)
        self.background.set_coord(new_coord)

    def change_colour(self, colour: str) -> None:
        self.colour = colour
        self.background.change_colour(colour)

    def __init__(self, group: p_sprite.Group, game_map, coord: Tuple[int, int], colour: str):
        self.background = MovableSprite("PlayerBackground", group, coord, colour)
        self.texture = MovableSprite("Player", group, coord)
        self.coord = coord
        self.game_map = game_map
        self.colour = colour


class ColourWell(Tile):
    def is_passable(self, player) -> bool:
        return True

    def press(self, player) -> None:
        player.change_colour(self.colour)

    def __init__(self, colour: str, group: p_sprite.Group, coord: Tuple[int, int]):
        self.background = ColoredSprite("Background", group, coord, colour)
        self.texture = ColoredSprite("Well", group, coord)
        self.colour = colour


class ColorableTile(Tile):
    uncolored_tiles = set()

    def is_passable(self, player) -> bool:
        return True

    def press(self, player: Player) -> None:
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

    def __init__(self, bord_colour: str, centre_colour: str, group: p_sprite.Group, coord: Tuple[int, int]):
        self.background = ColoredSprite("Background", group, coord, centre_colour)
        self.texture = ColoredSprite("Border", group, coord, bord_colour)
        self.centre_colour = centre_colour
        self.bord_colour = bord_colour
        if centre_colour != bord_colour:
            self.uncolored_tiles.add(self)


class Wall(Tile):
    def is_passable(self, player: Player) -> bool:
        return False

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int]):
        self.texture = ColoredSprite("Wall", group, coord)


class OneWayDoor(Tile):
    def is_passable(self, player) -> bool:
        return player.coord == self.allowed_coord

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], mov_dir: str):
        self.background = ColoredSprite("Door", group, coord)
        self.texture = ColoredSprite("OneWayDoor" + mov_dir, group, coord)
        self.allowed_coord = (coord[0] + MOVE_DIRS[mov_dir][0], coord[1] + MOVE_DIRS[mov_dir][1])


class ColourDoor(Tile):
    def is_passable(self, player) -> bool:
        return self.colour == player.colour

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str):
        self.background = ColoredSprite("Door", group, coord)
        self.texture = ColoredSprite("ColourDoor" + colour, group, coord)
        self.colour = colour


class Lever(Tile):
    switch = {True: "ON", False: "OFF"}
    pressed = {"RED": False, "GREEN": False, "BLUE": False}

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str, switched: bool):
        self.background = ColoredSprite("Background", group, coord, colour)
        self.texture = ColoredSprite("Lever", group, coord, "OFF")
        self.switched = switched
        self.colour = colour
        if switched:
            self.pressed[colour] = True

    def press(self, player) -> None:
        self.switched = not self.switched
        self.texture.change_colour(self.switch[self.switched])
        self.pressed[self.colour] = not self.pressed[self.colour]

    def is_passable(self, player) -> bool:
        return True


class LeverDoorSprite(ColoredSprite):
    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str):
        super(LeverDoorSprite, self).__init__("LeverDoor", group, coord, colour)
        self.colour = colour
        self.open = False

    def update(self, *args):
        if self.open != Lever.pressed[self.colour]:
            self.open = not self.open
            if not self.open:
                self.change_colour(self.colour)
            else:
                self.change_colour("NONE")


class LeverDoor(Tile):
    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str):
        self.texture = ColoredSprite("Door", group, coord)
        self.background = LeverDoorSprite(group, coord, colour)

    def is_passable(self, player) -> bool:
        return self.background.open


class SwitchColourWell(ColourWell):
    NEXT = {"RED": 'GREEN', "GREEN": "BLUE", "BLUE": "RED"}

    def __init__(self, group: p_sprite.Group, coord: Tuple[int, int], colour: str):
        super(SwitchColourWell, self).__init__(colour, group, coord)
        self.texture = ColoredSprite("SwitchWell", group, coord)

    def press(self, player) -> None:
        super(SwitchColourWell, self).press(player)
        self.colour = self.NEXT[self.colour]
        self.background.change_colour(self.colour)


class EmptyTile(Tile):
    @classmethod
    def is_passable(cls, player) -> bool:
        return False


class GameMap:
    def __init__(self, level_tiles: List[List[Tile]]):
        self.grid = level_tiles

    def get_tile(self, coord: Tuple[int, int]) -> Tile:
        return self.grid[coord[1]][coord[0]]


class Level:
    clrs = {'B': 'BLUE', 'G': 'GREEN', 'R': 'RED', 'N': 'NONE'}
    dirs = {'U': "UP", 'R': 'RIGHT', "D": "DOWN", "L": "LEFT"}
    switch = {'T': True, 'F': False}

    def __init__(self, level_num: int):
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
        if curr[0] == 'B':
            return Wall(self.group, coord)
        elif curr[0] == 'W':
            return ColourWell(self.clrs[curr[1]], self.group, coord)
        elif curr[0] == 'C':
            return ColorableTile(self.clrs[curr[2]], self.clrs[curr[1]], self.group, coord)
        elif curr[0] == 'D':
            if curr[1] == "L":
                return LeverDoor(self.group, coord, self.clrs[curr[2]])
            elif curr[1] == "O":
                return OneWayDoor(self.group, coord, self.dirs[curr[2]])
            else:
                return ColourDoor(self.group, coord, self.clrs[curr[2]])
        elif curr[0] == 'L':
            return Lever(self.group, coord, self.clrs[curr[1]], self.switch[curr[2]])
        elif curr[0] == 'S':
            return SwitchColourWell(self.group, coord, self.clrs[curr[1]])
        else:
            return EmptyTile()


class MenuButton:
    def __init__(self, group: p_sprite.Group, button_num: int, coord: Tuple[int, int]):
        self.rect = p_rect.Rect(*coord, 126, 63)
        self.background = RegularSprite(group, "ButtonBorder", self.rect)
        self.text = RegularSprite(group, "Button" + str(button_num), self.rect)
        self.button_num = button_num

    def is_pressed(self, coord: Tuple[int, int]):
        return self.rect.collidepoint(*coord)


class Game:
    def menu_loop(self):
        x_c = [59, 248, 437, 626, 815]
        y_c = [255, 418, 581]
        self.group = p_sprite.Group()
        button_list = [MenuButton(self.group, y * 5 + x + 1, (x_c[x], y_c[y])) for x in range(5) for y in range(3)]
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

    def level_loop(self, level_num: int):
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

    def __init__(self):
        self.working = True
        pygame.init()
        self.disp = pygame.display.set_mode((1000, 1000))
        self.group = p_sprite.Group()

    def win(self):
        end = pygame.time.get_ticks() + 300
        while pygame.time.get_ticks() < end:
            self.render()
        rect = p_rect.Rect((RESOLUTION[0] - 378) // 2, (RESOLUTION[1] - 189) // 2, 378, 189)
        RegularSprite(self.group, "Victory", rect)
        end += 1000
        while pygame.time.get_ticks() < end:
            self.render()

    def render(self):
        self.group.update()
        self.disp.fill((158, 158, 158))
        self.group.draw(self.disp)
        pygame.display.update()

    def quit(self):
        pygame.quit()
        self.working = False


if __name__ == "__main__":
    game = Game()
    game.menu_loop()
