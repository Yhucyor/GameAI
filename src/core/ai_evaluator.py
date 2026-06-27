import time
from typing import Iterable, List

from agents.registry import AlgorithmUnavailableError, get_algorithm
from agents.search_result import SearchResult
from agents.search_utils import CARDINAL_ACTIONS
from core.boss_logic import BossLogic
from core.environment import apply_grid_action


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
        return engine is not None and engine.door_pos is not None and goal == engine.door_pos

    @staticmethod
    def _simulate_adversarial(agent, state, engine, max_steps=30):
        from core.action import Action

        path = [state.jerry_pos]
        history_states = [state]
        current_state = state

        for _ in range(max_steps):
            if current_state.jerry_pos == current_state.cheese_pos:
                break

            action = agent.get_action(current_state)
            if action == Action.STAY:
                break

            jerry_pos = apply_grid_action(
                current_state.jerry_pos,
                action if action in CARDINAL_ACTIONS else Action.STAY,
                current_state.walls,
                current_state.grid_size,
            )
            current_state = current_state.apply_jerry_state(jerry_pos)

            new_enemies = []
            for eid, etype, epos, ehp in current_state.enemies:
                if etype in ["vacuum_boss", "enemy_adversarial", "tom"]:
                    epos = BossLogic.move(current_state, etype, epos)
                new_enemies.append((eid, etype, epos, ehp))
            current_state = current_state.apply_enemies_state(tuple(new_enemies))

            path.append(current_state.jerry_pos)
            history_states.append(current_state)

            for _, etype, epos, _ in current_state.enemies:
                if etype in ["vacuum_boss", "enemy_adversarial", "tom"]:
                    if BossLogic.hits_jerry(current_state, etype, epos):
                        return path, history_states

        return path, history_states

    @staticmethod
    def run(algo_name: str, state, engine=None, seed=0) -> SearchResult:
        spec = get_algorithm(algo_name)
        start = time.perf_counter()
        path = []
        visited = []
        actions = []
        history_states = None
        error = None

        try:
            agent = spec.create_agent()
            if hasattr(agent, "set_seed"):
                agent.set_seed(seed)
            if (
                hasattr(agent, "set_spike_patrol_path")
                and engine is not None
                and getattr(engine, "spike_patrol_path", None)
            ):
                agent.set_spike_patrol_path(engine.spike_patrol_path)

            if spec.group == "Adversarial Search":
                path, history_states = AIEvaluator._simulate_adversarial(
                    agent, state, engine, max_steps=30
                )
            elif spec.search_method:
                path = getattr(agent, spec.search_method)(state) or []
            else:
                agent.get_action(state)
                path = (
                    getattr(agent, "_current_path", None)
                    or getattr(agent, "current_path", None)
                    or []
                )
                if path and path[0] != state.jerry_pos:
                    path = [state.jerry_pos, *path]
            actions = (getattr(agent, "_current_actions", None) or getattr(agent, "current_actions", None) or [])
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
            history_states=tuple(history_states) if history_states else None,
            actions=tuple(actions),
        )

    @staticmethod
    def evaluate_all(
        algos: Iterable[str], state, engine=None, seed=0
    ) -> List[SearchResult]:
        return [AIEvaluator.run(name, state, engine, seed) for name in algos]

    @staticmethod
    def evaluate(algos: Iterable[str], state, engine=None, seed=0) -> SearchResult:
        results = AIEvaluator.evaluate_all(algos, state, engine, seed)
        if not results:
            raise ValueError("Algorithm list cannot be empty")

        successful = [result for result in results if result.success]
        if successful:
            return min(
                successful,
                key=lambda result: (result.path_cost, len(result.path), result.elapsed_ms),
            )
        return results[0]
