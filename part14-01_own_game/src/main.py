import pygame
import numpy as np
import random

class Labyrinth:
    def __init__(self):
        # robot position
        self.to_left = False
        self.to_right = False
        self.xr = 0 
        self.yr = 0

        # background color
        self.color = (127, 255, 0)        

        # images
        self.load_images()
        self.robot = pygame.image.load("robot.png")
        self.coin = pygame.image.load("coin.png")

        # pygame settings
        pygame.init()
        self.font = pygame.font.SysFont("Arial", 18)
        self.window = pygame.display.set_mode((650, 650))
        pygame.display.set_caption("Labyrinth")
        
        # game atributes
        self.level = 1
        self.grid_size = 10
        self.game_over = False
        self.base_time = 30000
        self.countdown_duration = self.base_time

        # main loop
        self.new_game()
        self.main_loop()

    def load_images(self):
        self.images = []
        for name in ["coin", "door", "monster", "robot"]:
            self.images.append(pygame.image.load(name + ".png"))

    def new_game(self):
        n = self.grid_size
        tile_size = 650 // n
        '''
        creating a nxn numpy array with values:
        0 - for walls
        1 - for road
        2 - for coin
        '''
        self.map = np.zeros((n, n), dtype=int) 
        center = n // 2
        self.map[center,center] = 2
        self.generate_dense_labyrinth()
        self.map[center,center] = 2

        # placing the robot at a random border tile with value 1
        tile_x = int(self.xr // tile_size)
        tile_y = int(self.yr // tile_size)
        while self.map[tile_y, tile_x] == 0:
            choice = random.choice([True, False])

            if choice:
                tile_x = random.choice([1, n-2])
                tile_y = random.randint(0, n-1)
            else:
                tile_y = random.choice([1, n-2])
                tile_x = random.randint(0, n-1)
        
        # robot placement coordinations in pixels
        self.xr = tile_x * tile_size 
        self.yr = tile_y * tile_size

        self.start_time = pygame.time.get_ticks()

    def next_level(self):
        self.level += 1
        self.grid_size += 2
        self.xr = 0
        self.yr = 0
        self.color = random.choice([(127, 255, 0), (0, 255, 255), (255, 0, 255), (250, 104, 0), (86, 180, 233)])
        
        elapsed = pygame.time.get_ticks() - self.start_time
        self.countdown_duration -= elapsed
        self.start_time = pygame.time.get_ticks()
        self.new_game()

    def random_path(self):
        # creates a path starting from a tile with value 0
        n, m = self.map.shape
        i, j = random.randint(1, n-2), random.randint(1, m-2)
        while self.map[i, j] != 1 or self.map[i,j] == 2:
            i, j = random.randint(1, n-2), random.randint(1, m-2)
        self.recursion(i, j)

    def recursion(self, i, j):
        # creates a path up until the borders
        n, m = self.map.shape
        if i <= 0 or i >= n-1 or j <= 0 or j >= m-1:
            return
        if self.map[i, j] == 1:
            return
        neighbors = 0
        for di, dj in [(-1,0), (1,0), (0,-1), (0,1)]:
            if self.map[i+di, j+dj] == 1:
                neighbors += 1

        # makes sure the pathway cell has a maximum of two neighborhood pathway cells (so that the road has a width of one tile)
        if neighbors >= 2:
            return

        # changes the value to 1 - the value for path
        self.map[i, j] = 1

        # uses recursion to continue making pathways 
        directions = [(i-1, j), (i+1, j), (i, j-1), (i, j+1)]
        random.shuffle(directions)

        for ni, nj in directions:
            self.recursion(ni, nj)

    def generate_dense_labyrinth(self, target=0.5, max_attempts=10000):
        # creates a labyrinth with enough pathways, and adds collectable time points
        total = self.map.size
        attempts = 0
        center = self.grid_size // 2
        self.recursion(center, center)

        while np.count_nonzero(self.map) / total < target and attempts < max_attempts:
            self.random_path()  
            attempts += 1
        
        time_points = self.grid_size // 4
        for _ in range (time_points):
            xx = random.randint(1, self.grid_size - 1)
            yy = random.randint(1, self.grid_size - 1)
            while self.map[xx, yy] != 1:
                xx = random.randint(1, self.grid_size - 1)
                yy = random.randint(1, self.grid_size - 1)
            self.map[xx, yy] = 3

    def main_loop(self):
        while True:
            self.check_events()
            self.draw_window()

    def check_events(self):
        n = self.grid_size
        tile_size = 650 // n
        for event in pygame.event.get():
            if not self.game_over:
                if event.type == pygame.KEYDOWN:
                    tile_x = int(self.xr // tile_size)
                    tile_y = int(self.yr // tile_size)

                    if event.key == pygame.K_LEFT:
                        if tile_x > 0 and self.map[tile_y, tile_x - 1] == 1:
                            self.xr -= tile_size
                        if tile_x > 0 and self.map[tile_y, tile_x - 1] == 3:
                            self.xr -= tile_size
                            self.countdown_duration += 1000 + 1000 * self.level
                            self.map[tile_y, tile_x-1] = 1
                        if tile_x > 0 and self.map[tile_y, tile_x - 1] == 2:
                            self.xr -= tile_size
                            self.next_level()

                    elif event.key == pygame.K_RIGHT:
                        if tile_x < n - 1 and self.map[tile_y, tile_x + 1] == 1:
                            self.xr += tile_size
                        if tile_x < n - 1 and self.map[tile_y, tile_x + 1] == 3:
                            self.xr += tile_size
                            self.countdown_duration += 1000 + 1000 * self.level
                            self.map[tile_y, tile_x+1] = 1
                        if tile_x < n - 1 and self.map[tile_y, tile_x + 1] == 2:
                            self.xr += tile_size
                            self.next_level()

                    elif event.key == pygame.K_UP:
                        if tile_y > 0 and self.map[tile_y - 1, tile_x] == 1:
                            self.yr -= tile_size
                        if tile_y > 0 and self.map[tile_y - 1, tile_x] == 3:
                            self.yr -= tile_size
                            self.countdown_duration += 1000 + 1000 * self.level
                            self.map[tile_y - 1, tile_x] = 1
                        if tile_y > 0 and self.map[tile_y - 1, tile_x] == 2:
                            self.yr -= tile_size
                            self.next_level()

                    elif event.key == pygame.K_DOWN:
                        if tile_y < n - 1 and self.map[tile_y + 1, tile_x] == 1:
                            self.yr += tile_size
                        if tile_y < n - 1 and self.map[tile_y + 1, tile_x] == 3:
                            self.yr += tile_size
                            self.countdown_duration += 1000 + 1000 * self.level
                            self.map[tile_y + 1, tile_x] = 1
                        if tile_y < n - 1 and self.map[tile_y + 1, tile_x] == 2:
                            self.yr += tile_size
                            self.next_level()

            if event.type == pygame.QUIT:
                exit()

    def draw_map(self):
        # transforms the numoy array to a visible labyrinth
        n = self.grid_size
        tile_size = 650 / n
        for i in range(n):
            for j in range(n):
                tile_value = self.map[i, j]
                x = j * tile_size
                y = i * tile_size

                if tile_value == 0:
                    pygame.draw.rect(self.window, (0, 0, 0), (x, y, tile_size, tile_size))

                elif tile_value == 1:
                    pygame.draw.rect(self.window, self.color, (x, y, tile_size, tile_size))

                elif tile_value == 2:
                    coin_scaled = pygame.transform.scale(self.coin, (tile_size, tile_size))
                    self.window.blit(coin_scaled, (x, y))

                elif tile_value == 3:
                    pygame.draw.circle(self.window, (255, 255, 5),(x+tile_size/2, y+tile_size/2),tile_size// 4)
                    pygame.draw.circle(self.window, (255, 255, 255),(x+tile_size/2, y+tile_size/2),tile_size// 4, 2)
                
                rect = pygame.Rect(x, y, tile_size, tile_size)
                pygame.draw.rect(self.window, self.color, rect, width=2)


    def draw_window(self):
        self.window.fill(self.color)
        self.draw_map()

        tile_size = 650 / self.grid_size

        robot_scaled = pygame.transform.scale(self.robot, (tile_size, tile_size))
        self.window.blit(robot_scaled, (self.xr, self.yr))
        
        elapsed = pygame.time.get_ticks() - self.start_time
        remaining_ms = self.countdown_duration - elapsed
        remaining_seconds = max(0, remaining_ms // 1000)

        # show game over if time is up
        if remaining_seconds <= 0:
            game_over_text = self.font.render("GAME OVER", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(325, 325))  # Center of 650x650
            self.window.blit(game_over_text, text_rect)
            self.game_over = True
        else:
            time_text = self.font.render(f"Time: {remaining_seconds}", True, (255, 255, 255), (0, 0, 0))
            self.window.blit(time_text, (10, 3))
            
        level_text = self.font.render(f"Level: {self.level}", True, (255, 255, 255), (0, 0, 0))
        self.window.blit(level_text, (500, 3))

        pygame.display.flip()

if __name__ == "__main__":
    Labyrinth()