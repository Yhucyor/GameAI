import time
from typing import Iterable, List

from agents.registry import AlgorithmUnavailableError, get_algorithm
from agents.search_result import SearchResult


class AIEvaluator:
    """Runs registered algorithms and returns normalized search results."""

    @staticmethod
    def _path_cost(state, path) -> float:
        if not path:
            return 0.0
        start_index = 1 if path[0] == state.jerry_pos else 0
        return sum(state.get_cost(position) for position in path[start_index:])

    @staticmethod
    def _is_success(state, engine, path, spec=None) -> bool:
        if not path:
            return False
        goal = path[-1]
        if goal == state.cheese_pos:
            return True
        if engine is not None and engine.door_pos is not None and goal == engine.door_pos:
            return True
        if spec and spec.group == 'Local Search' and len(path) > 1:
            return True
        return False

    @staticmethod
    def _simulate_adversarial(agent, state, engine, max_steps=30):
        """
        Mô phỏng adversarial agent chơi nhiều bước để tạo path cho visualization.
        
        Agent chọn hành động cho Jerry, boss di chuyển đuổi theo Jerry.
        """
        from core.action import Action
        
        path = [state.jerry_pos]
        current_state = state
        
        for step in range(max_steps):
            if current_state.jerry_pos == current_state.cheese_pos:
                break
            
            # Jerry chọn action
            action = agent.get_action(current_state)
            if action == Action.STAY:
                break
            
            # Áp dụng action Jerry
            r, c = current_state.jerry_pos
            dr, dc = 0, 0
            if action == Action.UP: dr = -1
            elif action == Action.DOWN: dr = 1
            elif action == Action.LEFT: dc = -1
            elif action == Action.RIGHT: dc = 1
            
            nr, nc = r + dr, c + dc
            if (0 <= nr < current_state.grid_size and 
                0 <= nc < current_state.grid_size and 
                (nr, nc) not in current_state.walls):
                jerry_pos = (nr, nc)
            else:
                jerry_pos = current_state.jerry_pos
            
            current_state = current_state.apply_jerry_state(jerry_pos)
            
            # Boss đuổi theo Jerry (greedy chase)
            new_enemies = []
            for (eid, etype, epos, ehp) in current_state.enemies:
                if etype in ['vacuum_boss', 'enemy_adversarial', 'tom']:
                    # Boss di chuyển 1 bước về phía Jerry
                    best_move = epos
                    best_dist = abs(epos[0] - jerry_pos[0]) + abs(epos[1] - jerry_pos[1])
                    for bdr, bdc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        bnr, bnc = epos[0] + bdr, epos[1] + bdc
                        if (0 <= bnr < current_state.grid_size and 
                            0 <= bnc < current_state.grid_size and 
                            (bnr, bnc) not in current_state.walls):
                            dist = abs(bnr - jerry_pos[0]) + abs(bnc - jerry_pos[1])
                            if dist < best_dist:
                                best_dist = dist
                                best_move = (bnr, bnc)
                    new_enemies.append((eid, etype, best_move, ehp))
                else:
                    new_enemies.append((eid, etype, epos, ehp))
            
            current_state = current_state.apply_enemies_state(tuple(new_enemies))
            
            path.append(current_state.jerry_pos)
            
            # Kiểm tra va chạm boss
            for (eid, etype, epos, ehp) in current_state.enemies:
                if etype in ['vacuum_boss', 'enemy_adversarial'] and epos == current_state.jerry_pos:
                    return path  # Bị bắt
        
        return path

    @staticmethod
    def run(algo_name: str, state, engine=None, seed=0) -> SearchResult:
        spec = get_algorithm(algo_name)
        start = time.perf_counter()
        path = []
        visited = []
        error = None

        try:
            agent = spec.create_agent()
            if hasattr(agent, 'set_seed'):
                agent.set_seed(seed)
            if (hasattr(agent, 'set_spike_patrol_path') and engine is not None
                    and getattr(engine, 'spike_patrol_path', None)):
                agent.set_spike_patrol_path(engine.spike_patrol_path)

            if spec.group == 'Adversarial Search':
                path = AIEvaluator._simulate_adversarial(agent, state, engine, max_steps=30)
            elif spec.search_method:
                path = getattr(agent, spec.search_method)(state) or []
            else:
                agent.get_action(state)
                path = (getattr(agent, '_current_path', None)
                        or getattr(agent, 'current_path', None) or [])
                if path and path[0] != state.jerry_pos:
                    path = [state.jerry_pos, *path]
            visited = agent.get_visited_log() or []
        except AlgorithmUnavailableError as exc:
            error = str(exc)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"

        elapsed_ms = (time.perf_counter() - start) * 1000
        success = error is None and AIEvaluator._is_success(state, engine, path, spec)
        return SearchResult(
            algorithm=spec.name,
            group=spec.group,
            path=tuple(path),
            visited=tuple(visited),
            success=success,
            elapsed_ms=elapsed_ms,
            path_cost=AIEvaluator._path_cost(state, path),
            error=error,
        )

    @staticmethod
    def evaluate_all(algos: Iterable[str], state, engine=None,
                     seed=0) -> List[SearchResult]:
        return [AIEvaluator.run(name, state, engine, seed) for name in algos]

    @staticmethod
    def evaluate(algos: Iterable[str], state, engine=None, seed=0) -> SearchResult:
        results = AIEvaluator.evaluate_all(algos, state, engine, seed)
        if not results:
            raise ValueError("Danh sách thuật toán đánh giá không được rỗng")

        successful = [result for result in results if result.success]
        if successful:
            return min(
                successful,
                key=lambda result: (result.path_cost, len(result.path), result.elapsed_ms),
            )
        return results[0]
