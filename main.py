import pygame
import sys
import random
import agent_logic
import miner_logic
import explorer_logic
import hunter_logic

# Game config
GRID_SIZE = 20
TILE_SIZE = 32
WINDOW_SIZE = GRID_SIZE * TILE_SIZE

# Game element counts
NUM_PITS = 20
NUM_WUMPUS = 3
NUM_GOLD = 1
NUM_ROCKS = 3

# Colors
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
BLACK = (0, 0, 0)
UNVISITED_COLOR = (230, 230, 230)
AGENT_COLOR = (0, 100, 255)
WUMPUS_COLOR = (150, 0, 0)
GOLD_COLOR = (255, 215, 0)
PIT_COLOR = (50, 50, 50)
BREEZE_COLOR = (173, 216, 230)
STENCH_COLOR = (255, 182, 193)
LIGHT_GRAY = (209, 209, 209)

# Initialize pygame
pygame.init()
LEGEND_WIDTH = 250  # space for legend
screen = pygame.display.set_mode((WINDOW_SIZE + LEGEND_WIDTH, WINDOW_SIZE))
pygame.display.set_caption("Wumpus World 20x20")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 24)

# Grid setup
agent_pos_m = [0, 0]
agent_pos_h = [19, 0]
agent_pos_e = [0, 19]
visited = set()
pits = set()
wumpus = set()
gold = set()
rocks = set()
breeze_tiles = set()
stench_tiles = set()
map = set()
game_over = False
win = False


# Helper functions
def in_bounds(x, y):
    return 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE

def get_neighbors(x, y):
    return [(nx, ny) for nx, ny in [(x+1,y), (x-1,y), (x,y+1), (x,y-1)] if in_bounds(nx, ny)]

def place_random_items():
    global pits, wumpus, gold, breeze_tiles, stench_tiles, rocks, map

    pits.clear()
    wumpus.clear()
    gold.clear()
    rocks.clear()
    breeze_tiles.clear()
    stench_tiles.clear()
    map.clear()

    forbidden = {(0, 0),(19,0),(0,19)}
    all_cells = [(x, y) for x in range(GRID_SIZE) for y in range(GRID_SIZE) if (x, y) not in forbidden]

    pits = set(random.sample(all_cells, NUM_PITS))
    available = [cell for cell in all_cells if cell not in pits]
    wumpus = set(random.sample(available, NUM_WUMPUS))
    available = [cell for cell in available if cell not in wumpus]
    rocks = set(random.sample(available, NUM_ROCKS))
    available = [cell for cell in available if cell in rocks]
    gold = set(random.sample(available, NUM_GOLD))
    map = [pits, wumpus, gold, rocks, breeze_tiles, stench_tiles]

    # Calculate percepts
    for px, py in pits:
        for n in get_neighbors(px, py):
            breeze_tiles.add(n)

    for wx, wy in wumpus:
        for n in get_neighbors(wx, wy):
            stench_tiles.add(n)

def draw_grid():
    for x in range(0, WINDOW_SIZE, TILE_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, WINDOW_SIZE))
    for y in range(0, WINDOW_SIZE, TILE_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WINDOW_SIZE, y))

def draw_world():
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            cell = (x, y)

            #if cell in visited:
            if True:

                # Show percepts if visited
                if cell in breeze_tiles:
                    pygame.draw.rect(screen, BREEZE_COLOR, rect)
                elif cell in stench_tiles:
                    pygame.draw.rect(screen, STENCH_COLOR, rect)
                else:
                    pygame.draw.rect(screen, WHITE, rect)

                if cell in pits:
                    pygame.draw.rect(screen, PIT_COLOR, rect)
                if cell in wumpus:
                    pygame.draw.rect(screen, WUMPUS_COLOR, rect)
                if cell in gold:
                    pygame.draw.rect(screen, GOLD_COLOR, rect)
                if cell in rocks:
                    pygame.draw.rect(screen, LIGHT_GRAY, rect)

            else:
                pygame.draw.rect(screen, UNVISITED_COLOR, rect)

            # Grid border
            pygame.draw.rect(screen, GRAY, rect, 1)

def draw_agent():
    global miner, explorer, hunter
    x, y = miner.pos
    label = font.render("M", True, BLACK)
    screen.blit(label, (x * TILE_SIZE + TILE_SIZE // 4, y * TILE_SIZE + TILE_SIZE // 4))
    x, y = hunter.pos
    label = font.render("H", True, BLACK)
    screen.blit(label, (x * TILE_SIZE + TILE_SIZE // 4, y * TILE_SIZE + TILE_SIZE // 4))
    x, y = explorer.pos
    label = font.render("E", True, BLACK)
    screen.blit(label, (x * TILE_SIZE + TILE_SIZE // 4, y * TILE_SIZE + TILE_SIZE // 4))

def draw_legend():
    legend_items = [
        ("Explorer", WHITE, "E"),
        ("Miner", WHITE, "M"),
        ("Hunter", WHITE, "H"),
        ("Rock", LIGHT_GRAY, ""),
        ("Gold", GOLD_COLOR, ""),
        ("Pit", PIT_COLOR, ""),
        ("Wumpus", WUMPUS_COLOR, ""),
        ("Breeze", BREEZE_COLOR, ""),
        ("Stench", STENCH_COLOR, ""),
        ("Visited", WHITE, ""),
        ("Unvisited", UNVISITED_COLOR, ""),
    ]

    start_x = WINDOW_SIZE + 20
    start_y = 20
    spacing = 40

    for i, (label_text, color, symbol) in enumerate(legend_items):
        y = start_y + i * spacing

        pygame.draw.rect(screen, color, (start_x, y, 30, 30))
        pygame.draw.rect(screen, GRAY, (start_x, y, 30, 30), 1)  # border

        if symbol:
            label = font.render(symbol, True, BLACK)
            screen.blit(label, (start_x + 8, y + 4))

        label = font.render(label_text, True, BLACK)
        screen.blit(label, (start_x + 40, y + 5))

def show_message(text, color):
    label = font.render(text, True, color)
    screen.blit(label, (10, 10))

# Place game items
place_random_items()

# Create agents
miner = miner_logic.Miner(GRID_SIZE)
explorer = explorer_logic.Explorer(GRID_SIZE, map, agent_pos_m[0], agent_pos_m[1])
hunter = hunter_logic.Hunter(GRID_SIZE, wumpus)

miner.pos = (agent_pos_m[0], agent_pos_m[1])
explorer.pos = (agent_pos_e[0], agent_pos_e[1])
hunter.pos = (agent_pos_h[0], agent_pos_h[1])
agents = [miner, explorer, hunter]

# Main game loop
def game_loop():
    global agent_pos_m, game_over, win, agents, miner, explorer, hunter

    active_agent_index = 0

    running = True
    while running:
        screen.fill(WHITE)
        draw_world()
        draw_grid()
        draw_agent()
        draw_legend()

        if game_over:
            show_message("Game Over! Press R to Restart.", (255, 0, 0))
        elif win:
            show_message("You found the gold! Press R to Restart.", (0, 180, 0))

        pygame.display.flip()
        

        for event in pygame.event.get():
            

            if event.type == pygame.QUIT:
                running = False

            # placeholder agents are currently moving one after another after pressing spacebar
            # no logic so far

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_game()
                if game_over or win:
                    continue
                
                a = agents[active_agent_index]

                x, y = a.pos

                # perceive current tile before deciding
                if (x, y) in breeze_tiles:
                    a.update_map("breeze", x, y)
                elif (x, y) in stench_tiles:
                    a.update_map("stench", x, y)
                else:
                    a.update_map("path", x, y)

                action = a.take_action()
                if action == "stay":
                    pass
                elif action == "move_up" and y > 0:
                    y -= 1
                elif action == "move_down" and y < GRID_SIZE - 1:
                    y += 1
                elif action == "move_left" and x > 0:
                    x -= 1
                elif action == "move_right" and x < GRID_SIZE - 1:
                    x += 1
               
                elif action == "shoot_up":
                    for (wx, wy) in wumpus:
                        if wx == x and wy < y:
                            wumpus.remove((wx, wy))
                elif action == "shoot_down":
                    for (wx, wy) in wumpus:
                        if wx == x and wy > y:
                            wumpus.remove((wx, wy))   
                elif action == "shoot_left":
                    for (wx, wy) in wumpus:
                        if wy == y and wx < x:
                            wumpus.remove((wx, wy))
                elif action == "shoot_right":
                    for (wx, wy) in wumpus:
                        if wy == y and wx > x:
                            wumpus.remove((wx, wy))
                

                elif action == "use_ability":
                    if a == miner:
                        # Miner ability: clear rock in adjacent cell
                        for nx, ny in get_neighbors(x, y):
                            if (nx, ny) in rocks:
                                rocks.remove((nx, ny))                        
                    elif a == explorer:
                        a.scout()
                        
                    elif a == hunter:
                        for (wx, wy) in wumpus:
                            if abs(wx - x) + abs(wy - y) <= 2:
                                wumpus.remove((wx, wy))

                                
                else:
                    raise ValueError("Invalid action returned by agent")

                if event.key == pygame.K_UP and y > 0:
                    y -= 1
                elif event.key == pygame.K_DOWN and y < GRID_SIZE - 1:
                    y += 1
                elif event.key == pygame.K_LEFT and x > 0:
                    x -= 1
                elif event.key == pygame.K_RIGHT and x < GRID_SIZE - 1:
                    x += 1
                elif event.key == pygame.K_SPACE:
                    pass  # next turn

                visited.add((x, y))
                if (x, y) not in rocks:
                    a.pos = (x, y)
                    # update agent knowledge about the tile just entered
                    if (x, y) in pits:
                        a.update_map("pit", x, y)
                    elif (x, y) in wumpus:
                        a.update_map("wumpus", x, y)
                    elif (x, y) in gold:
                        a.update_map("gold", x, y)
                    elif (x, y) in breeze_tiles:
                        a.update_map("breeze", x, y)
                    elif (x, y) in stench_tiles:
                        a.update_map("stench", x, y)
                    else:
                        a.update_map("path", x, y)

                    # then check outcomes (game_over / win) as you already do
                    if (x, y) in pits or (x, y) in wumpus:
                        game_over = True
                    elif (x, y) in gold:
                        win = True
                else:
                    prev = a.pos
                    a.pos = (x, y)
                    a.update_map("rock", x, y)
                    a.pos = prev

                #test
                #if (x,y) in breeze_tiles:
                #    a.update_map("breeze", x, y)
                #elif (x,y) in stench_tiles:
                #    a.update_map("stench", x, y)
                #else:
                #    a.update_map("path", x, y)
                print(a.com)
                a.vote()

            



                active_agent_index = (active_agent_index + 1) % len(agents)

        clock.tick(10)

    pygame.quit()
    sys.exit()

def reset_game():
    global agent_pos_m, agent_pos_h, agent_pos_e, visited, pits, wumpus, gold, breeze_tiles, stench_tiles, game_over, win, agents, miner, explorer, hunter
    miner.pos = (agent_pos_m[0], agent_pos_m[1])
    explorer.pos = (agent_pos_e[0], agent_pos_e[1])
    hunter.pos = (agent_pos_h[0], agent_pos_h[1])
    visited = set()
    pits = set()
    wumpus = set()
    gold = set()
    breeze_tiles = set()
    stench_tiles = set()
    for a in agents:
        a.reset()
    game_over = False
    win = False
    place_random_items()

if __name__ == "__main__":
    game_loop()
