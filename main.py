import json

import pygame as pg
import pytmx

pg.init()

SCREEN_WIDTH = 1440
SCREEN_HEIGHT = 720
FPS = 80
TILE_SCALE = 6

font = pg.font.Font(None, 200)
mini_font = pg.font.Font(None, 70)

class Platform(pg.sprite.Sprite):
    def __init__(self, image, x, y, width, height):
        super(Platform, self).__init__()

        self.image = pg.transform.scale(image, (width * TILE_SCALE, height * TILE_SCALE))
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SCALE
        self.rect.y = y * TILE_SCALE
class Ball(pg.sprite.Sprite):
    def __init__(self, player_rect, direction):
        super(Ball, self).__init__()

        self.direction = direction
        self.speed = 10

        self.image = pg.image.load('Sprites/шар.png')
        self.image = pg.transform.scale(self.image, (30, 30))

        self.timer = pg.time.get_ticks()
        self.interval = 2000

        self.rect = self.image.get_rect()

        if self.direction == 'right':
            self.rect.left = player_rect.right
        else:
            self.rect.right = player_rect.left

        self.rect.y = player_rect.centery

    def update(self):
        if self.direction == 'right':
            self.rect.x += self.speed
        else:
            self.rect.x -= self.speed
        if pg.time.get_ticks() - self.timer > self.interval:
            self.kill()

class Coin(pg.sprite.Sprite):
    def __init__(self, image, x, y, width, height):
        super(Coin, self).__init__()

        self.image = pg.transform.scale(image, (width * TILE_SCALE, height * TILE_SCALE))
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SCALE
        self.rect.y = y * TILE_SCALE

class Portal(pg.sprite.Sprite):
    def __init__(self, x, y):
        super(Portal, self).__init__()

        self.load_animations()
        self.image = self.images[0]
        self.mask = pg.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect.center = x, y

        self.current_image = 0
        self.interval = 200
        self.timer = pg.time.get_ticks()

    def load_animations(self):
        tile_size = 64
        tile_scale = 6

        self.images = []

        num_images = 8
        spritesheet = pg.image.load("sprites/Green Portal Sprite Sheet.png").convert_alpha()

        for i in range(num_images):
            x = i * tile_size
            y = 0
            rect = pg.Rect(x, y, tile_size, tile_size)
            image = spritesheet.subsurface(rect)
            image = pg.transform.scale(image, (tile_size * tile_scale, tile_size * tile_scale))
            image = pg.transform.flip(image, True, False)
            self.images.append(image)

    def update(self):
        if pg.time.get_ticks() - self.timer > self.interval:
            self.current_image += 1
            if self.current_image >= len(self.images):
                self.current_image = 0
            self.image = self.images[self.current_image]
            self.timer = pg.time.get_ticks()

class Player(pg.sprite.Sprite):
    def __init__(self, map_width, map_height):
        super(Player, self).__init__()
        self.load_animation()
        self.current_animation = self.idle_animation_right
        self.direction = 'right'
        self.image = self.current_animation[0]
        self.current_image = 0

        self.rect = self.image.get_rect()
        self.rect.center = (500, 100)  # Начальное положение персонажа

        # Начальная скорость и гравитация
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 1
        self.is_jumping = False
        self.map_width = map_width * TILE_SCALE
        self.map_height = map_height * TILE_SCALE
        self.on_stair = False

        self.timer = pg.time.get_ticks()
        self.crab_interval = 1000
        self.interval = 200

        self.max_hp = 100
        self.hp = 100
        self.damage_timer = pg.time.get_ticks()
        self.damage_interval = 1000

    def load_animation(self):
        tile_size = 32
        tile_scale = 4 # размер персонажа

        self.idle_animation_right = []
        self.move_animation_right = []
        self.jump_animation_right = []
        spritesheet = pg.image.load("Sprites/2 - Mr. Mochi/Idle (32 x 32).png")
        run_spritesheet = pg.image.load('Sprites/2 - Mr. Mochi/Running (32 x 32).png')


        num_image = 2
        for i in range(num_image):
            x = i * tile_size
            y = 0
            rect = pg.Rect(x, y, tile_size, tile_size)
            image = spritesheet.subsurface(rect)
            image = pg.transform.scale(image, (tile_scale * tile_size, tile_scale * tile_size))
            self.idle_animation_right.append(image)

        num_image = 4
        for i in range(num_image):
            x = i * tile_size
            y = 0
            rect = pg.Rect(x, y, tile_size, tile_size)
            run_image = run_spritesheet.subsurface(rect)
            run_image = pg.transform.scale(run_image, (tile_scale * tile_size, tile_scale * tile_size))
            self.move_animation_right.append(run_image)
        # загрузка прыжка
        jump_image = pg.image.load('Sprites/2 - Mr. Mochi/Jumping (32 x 32).png')
        jump_image = pg.transform.scale(jump_image, (tile_scale * tile_size, tile_scale * tile_size))
        self.jump_animation_right.append(jump_image)

        self.idle_animation_left = [pg.transform.flip(image, True, False) for image in self.idle_animation_right]
        self.move_animation_left = [pg.transform.flip(image, True, False) for image in self.move_animation_right]
        self.jump_animation_left = [pg.transform.flip(jump_image, True, False)]

    def get_damage(self, enemy):
        if pg.time.get_ticks() - self.damage_timer > self.damage_interval:
            self.hp -= enemy.damage
            self.damage_timer = pg.time.get_ticks()

    def update(self, platforms):
        keys = pg.key.get_pressed()

        if keys[pg.K_SPACE] and not self.is_jumping:
            if self.current_animation == self.idle_animation_left or self.current_animation == self.move_animation_left:
                self.current_animation = self.jump_animation_left
            else:
                self.current_animation = self.jump_animation_right
            self.jump()

        if keys[pg.K_a]:
            if not self.is_jumping:
                if self.current_animation != self.move_animation_left:
                    self.current_animation = self.move_animation_left
                    self.current_image = 0
            self.velocity_x = -7
            self.direction = 'left'
        elif keys[pg.K_d]:
            if not self.is_jumping:
                if self.current_animation != self.move_animation_right:
                    self.current_animation = self.move_animation_right
                    self.current_image = 0
            self.velocity_x = 7
            self.direction = 'right'
        else:
            if not self.is_jumping:
                if self.current_animation == self.move_animation_right or self.current_animation == self.jump_animation_right:
                    self.current_animation = self.idle_animation_right
                    self.current_image = 0
                elif self.current_animation == self.move_animation_left or self.current_animation == self.jump_animation_left:
                    self.current_animation = self.idle_animation_left
                    self.current_image = 0
            self.velocity_x = 0

        new_x = self.rect.x + self.velocity_x
        if 0 <= new_x <= self.map_width - self.rect.width:
            self.rect.x = new_x

        self.velocity_y += self.gravity if not self.on_stair else 0
        self.rect.y += self.velocity_y

        for platform in platforms:
            if platform.rect.collidepoint(self.rect.midtop):
                self.rect.top = platform.rect.bottom
                self.velocity_y = 0
            if platform.rect.collidepoint(self.rect.midbottom):
                self.rect.bottom = platform.rect.top
                self.velocity_y = 0
                self.is_jumping = False
            if platform.rect.collidepoint(self.rect.midleft):
                self.rect.midleft = platform.rect.midright
            if platform.rect.collidepoint(self.rect.midright):
                self.rect.midright = platform.rect.midleft

            if self.current_animation == self.idle_animation_right or self.current_animation == self.idle_animation_left:
                interval = self.interval + 500
            else:
                interval = self.interval - 50

            if pg.time.get_ticks() - self.timer > interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

    def jump(self):
        self.velocity_y = -20
        self.is_jumping = True

class Crab(pg.sprite.Sprite):
    def __init__(self, map_width, map_height, start_pos, final_pos):
        super(Crab, self).__init__()
        self.load_animation()
        self.current_animation = self.animation
        self.direction = 'right'
        self.image = self.current_animation[0]
        self.current_image = 0
        self.damage = 20

        self.rect = self.image.get_rect()
        self.rect.bottomleft = start_pos  # Начальное положение персонажа
        self.left_edge = start_pos[0]
        self.right_edge = final_pos[0] + self.image.get_width()

        # Начальная скорость и гравитация
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 1
        self.is_jumping = False
        self.map_width = map_width * TILE_SCALE
        self.map_height = map_height * TILE_SCALE

        self.timer = pg.time.get_ticks()
        self.interval = 200


    def load_animation(self):
        tile_size = 32
        tile_scale = 4

        self.animation = []

        image = pg.image.load("Sprites/9 - Snip Snap Crab/Movement_(Flip_image_back_and_forth) (32 x 32).png")
        image = pg.transform.scale(image, (tile_size * tile_scale, tile_size * tile_scale))
        self.animation.append(image)
        self.animation.append(pg.transform.flip(image, True, False))

    def update(self, platforms):

        if self.direction == "right":
            self.velocity_x = 5
            if self.rect.right >= self.right_edge:
                self.direction = 'left'
        if self.direction == "left":
            self.velocity_x = -5
            if self.rect.left <= self.left_edge:
                self.direction = 'right'

        new_x = self.rect.x + self.velocity_x
        if 0 <= new_x <= self.map_width - self.rect.width:
            self.rect.x = new_x

        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        for platform in platforms:
            if platform.rect.collidepoint(self.rect.midtop):
                self.rect.top = platform.rect.bottom
                self.velocity_y = 0
            if platform.rect.collidepoint(self.rect.midbottom):
                self.rect.bottom = platform.rect.top
                self.velocity_y = 0
                self.is_jumping = False
            if platform.rect.collidepoint(self.rect.midleft):
                self.rect.midleft = platform.rect.midright
            if platform.rect.collidepoint(self.rect.midright):
                self.rect.midright = platform.rect.midleft

            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

    def jump(self):
        self.velocity_y = -20
        self.is_jumping = True

class Crocodile(pg.sprite.Sprite):
    def __init__(self, map_width, map_height, start_pos, final_pos):
        super(Crocodile, self).__init__()
        self.load_animation()
        self.current_animation = self.animation_right
        # print(self.current_animation)
        self.image = self.current_animation[0]
        self.current_image = 0
        self.damage = 40

        self.rect = self.image.get_rect()
        self.rect.bottomleft = start_pos  # Начальное положение персонажа
        self.left_edge = start_pos[0]
        self.right_edge = final_pos[0] + self.image.get_width()

        # Начальная скорость и гравитация
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 1
        self.is_jumping = False
        self.map_width = map_width * TILE_SCALE
        self.map_height = map_height * TILE_SCALE

        self.timer = pg.time.get_ticks()
        self.interval = 200

        self.direction = 'right'

    def load_animation(self):
        tile_size = 32
        tile_scale = 4

        self.animation_left = []
        self.animation_right = []
        spritesheet = pg.image.load("Sprites/6 - Mr. Chomps/Crawling_(32 x 32).png")

        num_image = 6
        for i in range(num_image):
            x = i * tile_size
            y = 0
            rect = pg.Rect(x, y, tile_size, tile_size)
            image = spritesheet.subsurface(rect)
            image = pg.transform.scale(image, (tile_scale * tile_size, tile_scale * tile_size))
            self.animation_left.append(image)
            self.animation_right.append(pg.transform.flip(image, True, False))

    def update(self, platforms):
        if self.direction == "right":
            self.velocity_x = 5
            if self.rect.right >= self.right_edge:
                self.direction = 'left'
                self.current_animation = self.animation_left
        if self.direction == "left":
            self.velocity_x = -5
            if self.rect.left <= self.left_edge:
                self.direction = 'right'
                self.current_animation = self.animation_right

        new_x = self.rect.x + self.velocity_x
        if 0 <= new_x <= self.map_width - self.rect.width:
            self.rect.x = new_x

        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        for platform in platforms:
            if platform.rect.collidepoint(self.rect.midtop):
                self.rect.top = platform.rect.bottom
                self.velocity_y = 0
            if platform.rect.collidepoint(self.rect.midbottom):
                self.rect.bottom = platform.rect.top
                self.velocity_y = 0
                self.is_jumping = False
            if platform.rect.collidepoint(self.rect.midleft):
                self.rect.midleft = platform.rect.midright
            if platform.rect.collidepoint(self.rect.midright):
                self.rect.midright = platform.rect.midleft

            if pg.time.get_ticks() - self.timer > self.interval:
                self.current_image += 1
                if self.current_image >= len(self.current_animation):
                    self.current_image = 0
                self.image = self.current_animation[self.current_image]
                self.timer = pg.time.get_ticks()

    def jump(self):
        self.velocity_y = -20
        self.is_jumping = True

class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("Платформер")
        self.clock = pg.time.Clock()
        self.level = 1

        self.setup()

    # noinspection PyAttributeOutsideInit
    def setup(self):
        self.mode = 'game'
        self.all_sprites = pg.sprite.Group()
        self.characters = pg.sprite.Group()
        self.enemies = pg.sprite.Group()
        self.platforms = pg.sprite.Group()
        self.balls = pg.sprite.Group()
        self.coins = pg.sprite.Group()
        self.ladders = pg.sprite.Group()
        self.portals = pg.sprite.Group()

        self.camera_x = 0
        self.camera_y = 0
        self.camera_speed = 4

        self.is_running = False


        self.tmx_map = pytmx.load_pygame(f'maps/{self.level}map.tmx')

        self.map_pixel_width = self.tmx_map.width * self.tmx_map.tilewidth * TILE_SCALE
        self.map_pixel_height = self.tmx_map.height * self.tmx_map.tileheight * TILE_SCALE

        self.player = Player(self.map_pixel_width, self.map_pixel_height)

        self.characters.add(self.player)

        self.collected_coins = 0

        for layer in self.tmx_map.layers:
            if layer.name == 'platforms':
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)

                    if tile:
                        platform = Platform(tile, x * self.tmx_map.tilewidth, y * self.tmx_map.tileheight,
                                            self.tmx_map.tilewidth,
                                            self.tmx_map.tileheight)
                        self.all_sprites.add(platform)
                        self.platforms.add(platform)
            elif layer.name == 'background':
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)

                    if tile:
                        background = Platform(tile, x * self.tmx_map.tilewidth, y * self.tmx_map.tileheight,
                                              self.tmx_map.tilewidth,
                                              self.tmx_map.tileheight)
                        self.all_sprites.add(background)
            elif layer.name == 'Items':
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)
                    if tile:
                        item = Platform(tile, x * self.tmx_map.tilewidth, y * self.tmx_map.tileheight,
                                        self.tmx_map.tilewidth,
                                        self.tmx_map.tileheight)
                        self.all_sprites.add(item)
            elif layer.name == "coins":
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)
                    if tile:
                        coin = Coin(tile, x * self.tmx_map.tilewidth, y * self.tmx_map.tileheight,
                                    self.tmx_map.tilewidth,
                                    self.tmx_map.tileheight
                                    )
                        self.all_sprites.add(coin)
                        self.coins.add(coin)
                    self.coins_amount = len(self.coins.sprites())
            elif layer.name == "portal":
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)
                    if tile:
                        portal = Portal(x * self.tmx_map.tilewidth * TILE_SCALE, y * self.tmx_map.tileheight * TILE_SCALE)
                        self.all_sprites.add(portal)
                        self.portals.add(portal)
            elif layer.name == 'ladders':
                for x, y, gid in layer:
                    tile = self.tmx_map.get_tile_image_by_gid(gid)
                    if tile:
                        ladder = Coin(tile, x * self.tmx_map.tilewidth, y * self.tmx_map.tileheight,
                                      self.tmx_map.tilewidth,
                                      self.tmx_map.tileheight
                                      )
                        self.all_sprites.add(ladder)
                        self.ladders.add(ladder)

        with open(f"maps/lvl{self.level}_enemies.json", "r") as json_file:
            data = json.load(json_file)

        for enemy in data['enemies']:
            x1 = enemy['start_pos'][0] * TILE_SCALE * self.tmx_map.tilewidth
            y1 = enemy['start_pos'][1] * TILE_SCALE * self.tmx_map.tileheight

            x2 = enemy['final_pos'][0] * TILE_SCALE * self.tmx_map.tilewidth
            y2 = enemy['final_pos'][1] * TILE_SCALE * self.tmx_map.tileheight

            if enemy["name"] == 'Crab':
                enemy = Crab(self.map_pixel_width, self.map_pixel_height,(x1, y1), (x2, y2))
            elif enemy["name"] == 'Crocodile':
                enemy = Crocodile(self.map_pixel_width, self.map_pixel_height, (x1, y1), (x2, y2))
            self.characters.add(enemy)
            self.enemies.add(enemy)

        self.run()

    def run(self):
        self.is_running = True
        while self.is_running:
            self.event()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pg.quit()
        quit()

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False
            if self.player.on_stair:
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_w:
                        self.player.velocity_y -= 10
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN:
                    ball = Ball(self.player.rect, self.player.direction)
                    self.balls.add(ball)
                    self.all_sprites.add(ball)

            if self.mode == 'game over' and event.type == pg.KEYDOWN:
                self.setup()

        keys = pg.key.get_pressed()

    def update(self):
        if self.player.hp <= 0:
            self.mode = 'game over'
        for enemy in self.enemies.sprites():
            if pg.sprite.collide_mask(self.player, enemy):
                self.player.get_damage(enemy)

        for enemy in self.enemies.sprites():
            enemy.update(self.platforms)
        if self.player.rect.top > self.tmx_map.width * self.tmx_map.tilewidth * TILE_SCALE:
            self.player.hp = 0
        self.camera_x = self.player.rect.x - SCREEN_WIDTH // 2
        self.camera_y = self.player.rect.y - SCREEN_HEIGHT // 2
        self.camera_x = max(0, min(self.camera_x, self.map_pixel_width - SCREEN_WIDTH))
        self.camera_y = max(0, min(self.camera_y, self.map_pixel_height - SCREEN_HEIGHT))
        self.player.update(self.platforms)
        self.balls.update()
        self.portals.update()

        if pg.sprite.spritecollide(self.player, self.ladders, False):
            self.player.on_stair = True
        else:
            self.player.on_stair = False

        hits = pg.sprite.spritecollide(self.player, self.coins, True)
        for hit in hits:
            self.collected_coins += 1


        hits = pg.sprite.spritecollide(self.player, self.portals, False, pg.sprite.collide_mask)
        if self.collected_coins > self.coins_amount / 2:
            for hit in hits:
                self.level += 1
                if self.level == 4:
                    quit()
                self.setup()
        pg.sprite.groupcollide(self.balls, self.enemies, True, True)
        pg.sprite.groupcollide(self.balls, self.platforms, True, False)

    def draw(self):

        self.screen.fill('light blue')

        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, sprite.rect.move(-self.camera_x, -self.camera_y))

        for sprite in self.coins:
            self.screen.blit(sprite.image, sprite.rect.move(-self.camera_x, -self.camera_y))

        for sprite in self.characters:
            self.screen.blit(sprite.image, sprite.rect.move(-self.camera_x, -self.camera_y))

        pg.draw.rect(self.screen, pg.Color("red"), (10, 10, self.player.max_hp, 20))
        pg.draw.rect(self.screen, pg.Color("green"), (10, 10, self.player.hp, 20), 20)

        coin_text = mini_font.render(str(self.collected_coins), True, (0, 0, 0))
        coin_text_rect = coin_text.get_rect(topright=(SCREEN_WIDTH, 0))
        self.screen.blit(coin_text, coin_text_rect)


        if self.mode == 'game over':
            text = font.render('Вы проиграли', True, (255, 0, 0))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            self.collected_coins = 0


        pg.display.flip()


if __name__ == "__main__":
    game = Game()