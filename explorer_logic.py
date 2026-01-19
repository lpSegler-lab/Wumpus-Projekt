import agent_logic
import random

class Explorer(agent_logic.Agent):
    def __init__(self, grid_size, cheat_map, agent_pos_m_0, agent_pos_m_1): #cheat_map is [pits, wumpus, gold, rocks, breeze_tiles, stench_tiles]
        super().__init__()
        self.grid_size = grid_size
        self.cheat_map = cheat_map
        self.miner_pos = (agent_pos_m_0, agent_pos_m_1)
    @property
    def pitc(self):
        return len(self.cheat_map[0] - self.pits)

    def valid_neighbors(self, x, y):
        neighbors = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        valid = [
            (nx, ny)
            for nx, ny in neighbors
            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size and (nx, ny) not in self.rocks
        ]
        return valid
    
    def unexplored_neighbors(self, x, y):
        unexplored = [
            (nx, ny) for nx, ny in self.valid_neighbors(x, y)
            if not any((nx, ny) in s for s in self.map)
        ]
        return unexplored
    
    def save_neighbors(self, x, y):
        safe = [
            (nx, ny) for nx, ny in self.valid_neighbors(x, y)
            if (nx, ny) not in self.pits
            and (nx, ny) not in self.wumpus
            and (nx, ny) not in self.rocks
        ]
        return safe
    
    def take_action(self) -> agent_logic.Action:
        x, y = self.pos

        # Mark the Miner as visited if the Explorer reaches it
        if self.pos == self.miner_pos:
            self.visited.add(self.miner_pos)

        # Section 1: No unexplored neighbors
        # If all neighbors are explored, prioritize moving to the Miner or the nearest unexplored tile
        unexplored = self.unexplored_neighbors(x, y)
        if not unexplored:
            safe_neighbors = self.save_neighbors(x, y)
            if safe_neighbors:
                if self.miner_pos not in self.visited:
                    # Move closer to the Miner, avoiding already visited tiles
                    safe_neighbors = [n for n in safe_neighbors if n not in self.visited]
                    if safe_neighbors:
                        safe_neighbors.sort(key=lambda n: abs(n[0] - self.miner_pos[0]) + abs(n[1] - self.miner_pos[1]))
                        nx, ny = safe_neighbors[0]
                        return self.move(nx, ny)
                else:
                    # Move to the nearest unexplored tile
                    nx, ny = self.move_nearest_unexplored(safe_neighbors)
                    return self.move(nx, ny)
            else:
                print("Explorer stuck!")
                return "stay"

        # Section 2: Safe unexplored neighbors
        # If the current position is safe or all pits are found, prioritize unexplored neighbors
        if self.is_safe_position(x, y):
            if self.miner_pos not in self.visited:
                # Move closer to the Miner, avoiding already visited tiles
                unexplored = [n for n in unexplored if n not in self.visited]
                if unexplored:
                    unexplored.sort(key=lambda n: abs(n[0] - self.miner_pos[0]) + abs(n[1] - self.miner_pos[1]))
                    nx, ny = unexplored[0]
                    return self.move(nx, ny)
            else:
                # Move to a random unexplored neighbor
                random.shuffle(unexplored)
                nx, ny = unexplored[0]
                return self.move(nx, ny)

        # Section 3: Risky position with unexplored neighbors
        # If in a risky position (breeze or stench), use ability on a random unexplored neighbor
        if self.pos in self.breeze or self.pos in self.stench:
            if unexplored:
                return "use_ability"
            else:
                return "stay"

        # Fallback: Random move (should rarely happen)
        return random.choice(["move_up", "move_down", "move_left", "move_right"])

    # Helper method to check if the current position is safe
    def is_safe_position(self, x, y):
        # A position is considered safe if it is in the path or if all pits are found
        return self.pos in self.path or (self.pitc == 0 and self.pos in self.breeze)
    
    def scout(self):
        unexplored = self.unexplored_neighbors(self.pos[0], self.pos[1])
        if not unexplored:
            print("No unexplored neighbors to scout.")
            return
        random.shuffle(unexplored)
        x, y = unexplored[0]
        if (x, y) in self.cheat_map[0]:  # pits
            self.update_map("pit", x, y)
        elif (x, y) in self.cheat_map[1]:  # wumpus
            self.update_map("wumpus", x, y)
        elif (x, y) in self.cheat_map[3]:  # rocks
            self.update_map("rock", x, y)
        elif (x, y) in self.cheat_map[4]:  # breeze
            self.update_map("breeze", x, y)
        elif (x, y) in self.cheat_map[5]:  # stench
            self.update_map("stench", x, y)
        else:
            self.update_map("path", x, y)
        print("Scout revealed:", (x, y))

    #Converts intended move into action string
    def move(self, x, y):
        # Check for out of bounds
        if x < 0 or x >= self.grid_size or y < 0 or y >= self.grid_size:
            print("Illegal move attempted by Explorer: out of bounds")
            return "stay"
        # Check for rock
        if (x, y) in self.cheat_map[3]:  # rocks
            self.update_map("rock", x, y)
            return "stay"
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
        print("Illegal move attempted by Explorer: not adjacent")
        return "stay"

    def move_nearest_unexplored(self, safe_neighbors):
        # Get all unexplored tiles
        unexplored_tiles = [
            (nx, ny) for nx in range(self.grid_size) for ny in range(self.grid_size)
            if not any((nx, ny) in s for s in self.map)
        ]

        if not unexplored_tiles:
            print("No unexplored tiles found.")
            return self.pos  # Return the current position as a fallback

        # Find the safe neighbor closest to any unexplored tile
        best_neighbor = None
        best_distance = float('inf')

        for sx, sy in safe_neighbors:
            # Calculate the distance from this safe neighbor to the nearest unexplored tile
            distance_to_unexplored = min(
                abs(sx - ux) + abs(sy - uy) for ux, uy in unexplored_tiles
            )
            if distance_to_unexplored < best_distance:
                best_distance = distance_to_unexplored
                best_neighbor = (sx, sy)

        if best_neighbor:
            return best_neighbor  # Return the full tuple (sx, sy)

        print("No valid move found.")
        return self.pos  # Return the current position as a fallback

