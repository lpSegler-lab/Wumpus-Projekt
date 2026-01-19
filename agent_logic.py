type Action = str  #"move_up", "move_down", "move_left", "move_right", "use_ability", "stay"
class Agent:
    def __init__(self):
        #how likely does the agent want to talk
        self.talkative = 1
        #agent's current position
        self.pos = ()
        self.visited = set()
        #agent's knowledge base
        self.path = set()
        self.breeze = set()
        self.stench = set()
        self.rocks = set()
        self.pits = set()
        self.wumpus = set()
        self.map = [self.path, self.breeze, self.stench, self.rocks, self.pits, self.wumpus]
        #does the agent currently want to communicate
        self.com = False

    def update_map(self, tile_type, x, y):
        if tile_type == "breeze":
            self.breeze.add((x, y))
            print("breezy")
            print((x, y))
        elif tile_type == "stench":
            self.stench.add((x, y))
            print("stinky")
            print((x, y))
        elif tile_type == "rock":
            self.rocks.add((x, y))
            print("rocky")
            print((x, y))
        elif tile_type == "pit":
            self.pits.add((x, y))
            print("pity")
            print((x, y))
        elif tile_type == "wumpus":
            self.wumpus.add((x, y))
            print("wumpy")
            print((x, y))
        else:
            self.path.add((x, y))
        print("Known breezes:", self.breeze)
        print("Known stenches:", self.stench)
        print("Known rocks:", self.rocks)
        print("Known pits:", self.pits)
        print("Known wumpus:", self.wumpus)
        print("--------------")

    def vote(self):
        # placeholder logic for voting to communicate
        self.com = True
    
    def communicate(self, agent_a):
        for tile_set in self.map:
            tile_set.update(agent_a.map[self.map.index(tile_set)])

    def take_action(self) -> Action:
        # Placeholder for decision-making logic
        return "stay"

    def reset(self):
        for tile_set in self.map:
            tile_set.clear()
        self.com = False

