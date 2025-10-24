import simpy, random, math

def run_simulation(NUM_NODES=50, TRANSMISSION_RANGE=40, NODE_SPEED=2, SIMULATION_TIME=500):
    GRID_SIZE_X, GRID_SIZE_Y = 600, 400
    MSG_ID, MSG_SOURCE_ID, MSG_TARGET_ID = "MSG_001", 0, 1
    all_nodes = []

    class SimStats:
        def __init__(self):
            self.message_delivered = False
            self.delivery_time = -1
            self.total_transfers = 0
            self.first_hop_time = -1
    stats = SimStats()

    class Message:
        def __init__(self, msg_id, src, tgt, creation):
            self.id, self.source_id, self.target_id = msg_id, src, tgt
            self.creation_time, self.hop_count = creation, 0

    class Node:
        def __init__(self, env, node_id, x, y, is_target=False):
            self.env, self.id, self.x, self.y = env, node_id, x, y
            self.is_target, self.bundle_storage = is_target, {}
            angle = random.uniform(0, 2 * math.pi)
            self.dx = math.cos(angle) * NODE_SPEED
            self.dy = math.sin(angle) * NODE_SPEED
            self.action = env.process(self.run())

        def run(self):
            while True:
                self.move()
                self.check_for_peers()
                yield self.env.timeout(1)

        def move(self):
            self.x += self.dx
            self.y += self.dy
            if self.x < 0 or self.x > GRID_SIZE_X:
                self.dx *= -1
                self.x = max(0, min(self.x, GRID_SIZE_X))
            if self.y < 0 or self.y > GRID_SIZE_Y:
                self.dy *= -1
                self.y = max(0, min(self.y, GRID_SIZE_Y))

        def get_distance(self, other):
            return math.hypot(self.x - other.x, self.y - other.y)

        def check_for_peers(self):
            for other in all_nodes:
                if other.id == self.id: continue
                if self.get_distance(other) < TRANSMISSION_RANGE:
                    self.exchange_bundles(other)

        def exchange_bundles(self, other):
            for msg_id, msg in self.bundle_storage.items():
                if msg_id not in other.bundle_storage:
                    other.receive_bundle(msg)
            for msg_id, msg in other.bundle_storage.items():
                if msg_id not in self.bundle_storage:
                    self.receive_bundle(msg)

        def receive_bundle(self, msg):
            if msg.id in self.bundle_storage: return
            new_msg = Message(msg.id, msg.source_id, msg.target_id, msg.creation_time)
            new_msg.hop_count = msg.hop_count + 1
            self.bundle_storage[new_msg.id] = new_msg
            stats.total_transfers += 1
            if stats.first_hop_time == -1 and self.id != MSG_SOURCE_ID:
                stats.first_hop_time = self.env.now
            if self.is_target and not stats.message_delivered:
                stats.message_delivered = True
                stats.delivery_time = self.env.now

    env = simpy.Environment()
    for i in range(NUM_NODES):
        if i == MSG_SOURCE_ID:
            node = Node(env, i, 20, 20)
        elif i == MSG_TARGET_ID:
            node = Node(env, i, GRID_SIZE_X - 20, GRID_SIZE_Y - 20, True)
        else:
            node = Node(env, i, random.uniform(0, GRID_SIZE_X), random.uniform(0, GRID_SIZE_Y))
        all_nodes.append(node)

    msg = Message(MSG_ID, MSG_SOURCE_ID, MSG_TARGET_ID, env.now)
    all_nodes[MSG_SOURCE_ID].bundle_storage[msg.id] = msg
    env.run(until=SIMULATION_TIME)

    return {
        "delivered": stats.message_delivered,
        "delivery_time": stats.delivery_time,
        "first_hop_time": stats.first_hop_time,
        "transfers": stats.total_transfers,
        "nodes": NUM_NODES,
        "speed": NODE_SPEED,
        "range": TRANSMISSION_RANGE,
    }
