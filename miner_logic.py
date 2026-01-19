import agent_logic

class Miner(agent_logic.Agent):
    def __init__(self, GRID_SIZE):
        super().__init__()
        self.possible_gold = set()
        self.gold_cell = ()
        self.GRID_SIZE = GRID_SIZE
    
    def safe_tiles(self):
        return self.path.union(self.breeze).union(self.stench).union(self.rocks)

    def get_neighbors(self, x, y):
        return [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]

    def ability(self):
        x, y = self.pos
        neighbors = self.get_neighbors(x, y)
        for nx, ny in neighbors:
            if (nx, ny) in self.rocks:
                self.broken_rock(nx, ny)

    def broken_rock(self, x, y):
        self.path.add((x, y))
        self.rocks.remove((x, y))
        self.possible_gold.add((x, y))



    def shortest_path_to_rock(self):
        x, y = self.pos
        queue = [(x, y, [])]
        visited = set()
        while queue:
            cx, cy, path = queue.pop(0)
            if (cx, cy) in visited:
                continue
            visited.add((cx, cy))
            if (cx, cy) in self.rocks:
                return path + [(cx, cy)]
            for nx, ny in self.get_neighbors(cx, cy):
                if 0 <= nx < self.GRID_SIZE and 0 <= ny < self.GRID_SIZE and (nx, ny) not in visited and (nx, ny) in self.safe_tiles():
                    queue.append((nx, ny, path + [(cx, cy)]))
        return []

    def take_action(self) -> agent_logic.Action:
        # Implement specific decision-making logic for the miner agent
        self.visited.add(self.pos)
        if self.pos == self.gold_cell:
            self.gold_cell = ()
        if self.possible_gold:
            if self.gold_cell == ():
                self.gold_cell = self.possible_gold.pop() 
            nx, ny = self.gold_cell
            if nx < self.pos[0]:
                return "move_left"
            elif nx > self.pos[0]:
                return "move_right"
            elif ny < self.pos[1]:
                return "move_up"
            elif ny > self.pos[1]:
                return "move_down"
            else: return "stay"
            
        if self.neighboring_cell_has_rock():
            self.ability()
            return "use_ability"
        
        elif self.shortest_path_to_rock() != []:
            path = self.shortest_path_to_rock()
            next_cell = path[0]
            nx, ny = next_cell
            if nx < self.pos[0]:
                return "move_left"
            elif nx > self.pos[0]:
                return "move_right"
            elif ny < self.pos[1]:
                return "move_up"
            elif ny > self.pos[1]:
                return "move_down"

        elif any(x in self.safe_tiles() for x in self.get_neighbors(self.pos[0], self.pos[1])):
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
        
    def neighboring_cell_has_rock(self):
        x, y = self.pos
        neighbors = self.get_neighbors(x, y)
        for nx, ny in neighbors:
            if (nx, ny) in self.rocks:
                return True
        return False
    
    def update_map(self, tile_type, x, y):
        if tile_type == "rock":
            self.rocks.add((x, y))
            print("rocky")
            print((x, y))
        else:
            self.path.add((x, y))
            print("grassy")
            print((x, y))

    def vote(self):
        if not(self.rocks or self.possible_gold or self.gold_cell):
            self.com = True
        else:
            self.com = False