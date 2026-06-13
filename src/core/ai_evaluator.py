from agents.algorithms.bfs_agent import BFSAgent
from agents.algorithms.dfs_agent import DFSAgent
from agents.algorithms.ucs_agent import UCSAgent
from agents.algorithms.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.local_beam_search_agent import LocalBeamSearchAgent
from agents.algorithms.and_or_search_graph_agent import AndOrSearchGraphAgent
from agents.algorithms.backtracking_csp_agent import BacktrackingCSPAgent
class AIEvaluator:
    """
    AIEvaluator - Trọng tài đánh giá và tuyển chọn AI (AI Judge).
    
    Đây là một lớp tiện ích (Utility class) tĩnh. Nó chịu trách nhiệm nhận vào một 
    danh sách các tên thuật toán (ví dụ: ["BFS", "DFS", "UCS"]), tiến hành chạy song song 
    các thuật toán này trên cùng một trạng thái trò chơi (GameState) để thi đấu.
    
    Kết quả trả về sẽ là AI xuất sắc nhất (tìm được đường ngắn nhất hoặc giải quyết 
    được bài toán).
    """
    
    @staticmethod
    def evaluate(algos: list, state, engine):
        """
        Đánh giá và so sánh năng lực của nhiều thuật toán trên cùng một GameState.
        
        Tham số:
            algos (list): Danh sách tên các thuật toán cần chạy thi đấu (VD: ["BFS", "DFS"]).
            state (GameState): Trạng thái bản đồ hiện tại.
            engine (GameEngine): Đối tượng GameEngine để tham chiếu đích đến (door_pos).
            
        Trả về:
            tuple: (Tên_AI_Thắng_Cuộc, Đường_đi_tối_ưu, Lịch_sử_quét_ô, Trạng_thái_thành_công)
        """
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
            elif algo_name == "Constaint Environment":
                agent = AndOrSearchGraphAgent()
            elif algo_name == "Backtracking CSP":
                agent = BacktrackingCSPAgent()
                if hasattr(engine, 'spike_patrol_path') and engine.spike_patrol_path:
                    agent.set_spike_patrol_path(engine.spike_patrol_path)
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
