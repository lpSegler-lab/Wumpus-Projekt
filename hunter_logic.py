import agent_logic

class Hunter(agent_logic.Agent):
    def __init__(self, grid_size, wumpus_map):
        super().__init__()
        self.grid_size = grid_size
        self.wumpus_map = wumpus_map

     # Wumpus in distance of up too three tiles 
    def ability(self):
        x, y = self.pos
        '''
        for (wx, wy) in self.wumpus_map:  # Check all wumpus in actual map
            if abs(wx - x) + abs(wy - y) <= 3:
                if (wx, wy) not in self.wumpus:  # If not already discovered
                    self.wumpus.add((wx, wy))  # Add to discovered wumpus
        '''
        for (wx, wy) in self.wumpus:
            if abs(wx - x) + abs(wy - y) <= 2:
                if wx == x:
                    if wy > y:
                        return "shoot_down"
                    else:
                        return "shoot_up"
                elif wy == y:
                    if wx > x:
                        return "shoot_right"
                    else:
                        return "shoot_left"
     # Check if any wumpus are known on the map
    def has_wumpus(self):
        return len(self.wumpus) > 0

    def safe_tiles(self):
        return self.path.union(self.breeze).union(self.stench).union(self.rocks)

    def get_neighbors(self, x, y):
        return [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
    
    def take_action(self) -> agent_logic.Action:
        x, y = self.pos

       # If wumpus in a ditance of two tiles shoot
        
        
        if not(self.has_wumpus()):
            self.ability()
            return "use_ability"    

        if any(x in self.safe_tiles() for x in self.get_neighbors(self.pos[0], self.pos[1])):
            neighbors = self.get_neighbors(self.pos[0], self.pos[1])
            #find best unexplored neighbor, close to center
            best_neighbor = None
            best_distance = float('inf')
            for nx, ny in neighbors:
                if (nx, ny) in self.safe_tiles() and not (nx, ny) in self.visited:
                    distance = abs(nx - self.GRID_SIZE//2) + abs(ny - self.GRID_SIZE//2)
                    if distance < best_distance:
                        best_distance = distance
                        best_neighbor = (nx, ny)
            if best_neighbor is not None:
                nx, ny = best_neighbor
                if nx < self.pos[0]:
                    return "move_left"
                elif nx > self.pos[0]:
                    return "move_right"
                elif ny < self.pos[1]:
                    return "move_up"
                elif ny > self.pos[1]:
                    return "move_down"

        return "stay"
    

    #Converts intended move into action string
    def move(self, x, y):
        # Check for out of bounds
        if x < 0 or x >= self.grid_size or y < 0 or y >= self.grid_size:
            print("Illegal move attempted by Hunter: out of bounds")
            return "stay"
        #shot wumpus
        if (x, y) in self.wumpus_map[1]:  # wumpus
            self.wumpus.remove((x, y))
            self.path.add((x, y))
            return "shoot"
        # Determine direction
        px, py = self.pos
        if x == px and y == py - 1:
            return "move_up"
        elif x == px and y == py + 1:
            return "move_down"
        elif x == px - 1 and y == py:
            return "move_left"
        elif x == px + 1 and y == py:
            return "move_right"
        print("Illegal move attempted by Hunter: not adjacent")
        return "stay" 
    

    def vote(self):
        if not(self.has_wumpus()):
            self.com = True
        else:
            self.com = False    

