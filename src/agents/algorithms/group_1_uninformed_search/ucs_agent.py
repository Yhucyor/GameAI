import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, neighbors_without_cat, pos_to_action


class UCSAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._ucs(state))

    def _ucs(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        # 0.0 nghĩa là chi phí đến thời điểm hiện tại 
        # 0 chính là so sánh đường đi đi bao nhiêu ô nếu chi phí bằng nhau thì sẽ so sánh số ô đã đi 
        frontier = [(0.0, 0, [start])]
        best_cost = {start: 0.0}
        counter = 0

        while frontier:
            cost, _, path = heapq.heappop(frontier)
            current = path[-1]
            if cost > best_cost.get(current, float("inf")):
                continue

            self._visited_log.append(current)
            if current == goal:
                return path

            # Lấy các nước đi tiếp theo của Jerry Note chỉ áp dụng cho Map1, 2
            # Mà trong khi đó Map 1, 2 không có con mèo nào 
            for neighbor in neighbors_without_cat(state, current):
                new_cost = cost + state.get_cost(neighbor)
                #Nếu chưa đi qua thì sẽ có giá là vô cùng inf
                #Nếu đã đi qua thì sẽ có giá trị trước đó đã gán 
                if new_cost < best_cost.get(neighbor, float("inf")):
                    best_cost[neighbor] = new_cost
                    counter += 1
                    heapq.heappush(frontier, (new_cost, counter, path + [neighbor]))
        return []

    _pos_to_action = staticmethod(pos_to_action)
