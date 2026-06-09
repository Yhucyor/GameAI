from agents.algorithms.bfs_agent import BFSAgent
from agents.algorithms.dfs_agent import DFSAgent
from agents.algorithms.ucs_agent import UCSAgent
from agents.algorithms.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.local_beam_search_agent import LocalBeamSearchAgent

class AIEvaluator:
    """Class chịu trách nhiệm chạy các thuật toán AI và chọn ra kết quả tốt nhất."""
    
    @staticmethod
    def evaluate(algos: list, state, engine):
        print(f"[AI Search] Agent dang suy nghi de chon thuat toan toi uu trong: {algos}...")
        
        best_algo_name = None
        best_path = []
        best_visited_log = []
        
        last_algo = None
        last_path = []
        last_visited = []
        
        for algo_name in algos:
            agent = None
            if algo_name == "BFS":
                agent = BFSAgent()
            elif algo_name == "DFS":
                agent = DFSAgent()
            elif algo_name == "UCS":
                agent = UCSAgent()
            elif algo_name == "Hill Climbing":
                agent = HillClimbingAgent()
            elif algo_name == "Simulated Annealing":
                agent = SimulatedAnnealingAgent()
            elif algo_name == "Local Beam Search":
                agent = LocalBeamSearchAgent(k=3)

            if not agent:
                continue

            # Run search
            if algo_name in ["BFS", "DFS", "UCS"]:
                method_map = {"BFS": "_bfs", "DFS": "_dfs", "UCS": "_ucs"}
                func = getattr(agent, method_map[algo_name])
                path = func(state)
                visited_log = agent.get_visited_log()
            else:
                _ = agent.get_action(state)
                path = getattr(agent, '_current_path', [])
                visited_log = agent.get_visited_log()
                
            last_algo = algo_name
            last_path = path
            last_visited = visited_log
            
            # Kiểm tra kết quả thành công
            success = len(path) > 0
            if algo_name not in ["BFS", "DFS", "UCS"]:
                has_cheese = hasattr(state, 'cheese_pos') and path[-1] == state.cheese_pos
                has_door = hasattr(engine, 'door_pos') and path[-1] == engine.door_pos
                success = success and (has_cheese or has_door)
                
            # So sánh để tìm đường đi ngắn nhất
            if success:
                if not best_path or len(path) < len(best_path):
                    best_path = path
                    best_visited_log = visited_log
                    best_algo_name = algo_name
                    
        # Nếu không thuật toán nào tìm ra đích, dùng kết quả cuối cùng để minh họa lỗi
        if not best_algo_name:
            best_algo_name = last_algo
            best_path = last_path
            best_visited_log = last_visited
            
        algo_name = best_algo_name or "Unknown"
        path = best_path
        visited_log = best_visited_log
        success = len(path) > 0
        if algo_name not in ["BFS", "DFS", "UCS"] and success:
            has_cheese = hasattr(state, 'cheese_pos') and path[-1] == state.cheese_pos
            has_door = hasattr(engine, 'door_pos') and path[-1] == engine.door_pos
            success = has_cheese or has_door
            
        print(f"[AI Search] Agent chon thuat toan toi uu: {algo_name} voi do dai {len(path)}")
        
        return algo_name, path, visited_log, success
