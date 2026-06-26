import heapq
from dataclasses import replace

from agents.base_agent import BaseAgent
from core.action import Action
from core.environment import visible_positions


class PartialObservableAgent(BaseAgent):
    """Online replanning with a local sensor and a remembered wall map."""

    def __init__(self, vision_radius=None, max_nodes=2000):
        self.vision_radius = vision_radius
        self.max_nodes = max_nodes
        self.known_walls = set()
        self.current_path = []
        self._current_path = []
        self._visited_log = []

    def _update_belief_state(self, state):
        radius = state.vision_radius if self.vision_radius is None else self.vision_radius
        visible = visible_positions(state.jerry_pos, state.grid_size, radius)
        self.known_walls.update(position for position in visible if position in state.walls)

    def _get_belief_neighbors(self, pos, state):
        row, column = pos
        candidates = (
            (row - 1, column), (row + 1, column),
            (row, column - 1), (row, column + 1),
        )
        return [
            candidate for candidate in candidates
            if 0 <= candidate[0] < state.grid_size
            and 0 <= candidate[1] < state.grid_size
            and candidate not in self.known_walls
            and candidate not in state.walls
        ]

    @staticmethod
    def _heuristic(pos, goal):
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def _replanning_astar(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        frontier = [(self._heuristic(start, goal), 0, start, [start])]
        best_cost = {start: 0}
        counter = 0

        while frontier and len(self._visited_log) < self.max_nodes:
            _, cost, current, path = heapq.heappop(frontier)
            self._visited_log.append(current)
            if current == goal:
                return path
            if cost > best_cost.get(current, float('inf')):
                continue
            for neighbor in self._get_belief_neighbors(current, state):
                # Restrict UP movement due to gravity jump limit (max 3 cells high)
                if neighbor[0] < current[0]:
                    gr = current[0]
                    while gr < state.grid_size and (gr, current[1]) not in state.walls:
                        gr += 1
                    if gr - neighbor[0] > 3:
                        continue
                        
                new_cost = cost + 1
                if new_cost >= best_cost.get(neighbor, float('inf')):
                    continue
                best_cost[neighbor] = new_cost
                counter += 1
                priority = new_cost + self._heuristic(neighbor, goal)
                heapq.heappush(
                    frontier, (priority, new_cost, neighbor, path + [neighbor])
                )
        return []

    def _search(self, state):
        """Simulate sensing and replanning until the goal or a bounded failure."""
        self.known_walls = set()
        self._visited_log = []
        current = state.jerry_pos
        path = [current]
        max_steps = state.grid_size * state.grid_size * 4

        for _ in range(max_steps):
            view = replace(state, jerry_pos=current)
            self._update_belief_state(view)
            plan = self._replanning_astar(view)
            if len(plan) < 2:
                break
            next_position = plan[1]
            if next_position in state.walls:
                self.known_walls.add(next_position)
                continue
            current = next_position
            path.append(current)
            if current == state.cheese_pos:
                self._current_path = path
                return path

        self._current_path = path
        return path

    def get_action(self, state):
        self._visited_log = []
        self._update_belief_state(state)
        if self.current_path and self.current_path[0] in self.known_walls:
            self.current_path = []
        if not self.current_path:
            path = self._replanning_astar(state)
            if len(path) < 2:
                self._current_path = path
                return Action.STAY
            self.current_path = path[1:]
            self._current_path = path
        next_position = self.current_path.pop(0)
        return self._pos_to_action(state.jerry_pos, next_position)

    @staticmethod
    def _pos_to_action(pos, next_pos):
        delta = next_pos[0] - pos[0], next_pos[1] - pos[1]
        return {
            (-1, 0): Action.UP,
            (1, 0): Action.DOWN,
            (0, -1): Action.LEFT,
            (0, 1): Action.RIGHT,
        }.get(delta, Action.STAY)

    def get_visited_log(self):
        return self._visited_log
