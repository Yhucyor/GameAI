from collections import deque
from typing import List, Optional, Tuple

from agents.algorithms.group_5_csp.base import Assignment, CSPAgentBase, Domains, Position
from agents.search_utils import clone_domains


class AC3CSPAgent(CSPAgentBase):
    # Hàm kiểm tra Ràng buộc: Liệu ô (val_i) ở mốc (xi) có hợp lệ để đi tới ô (val_j) ở mốc (xj) hay không?
    def _satisfies_constraint(self, xi: int, val_i: Position, xj: int, val_j: Position) -> bool:
        # Nếu 2 mốc thời gian không nằm sát nhau (không phải là bước liền kề), bỏ qua kiểm tra
        if abs(xi - xj) != 1:
            return True
        # Nếu xi là bước trước, xj là bước sau: Jerry phải dậm chân tại chỗ hoặc nhảy sang ô hàng xóm
        if xi < xj:
            return val_j == val_i or val_j in self._get_neighbors(val_i)
        # Nếu xi là bước sau, xj là bước trước: (Áp dụng cho kiểm tra ngược)
        return val_i == val_j or val_i in self._get_neighbors(val_j)

    # Hàm Revise (Cắt tỉa): Nhìn từ biến xi sang xj, gạch bỏ các ô vô lý ở xi
    def _revise(self, domains: Domains, xi: int, xj: int) -> bool:
        # Tìm tất cả những ô (val_i) ở mốc xi mà KHÔNG CÓ BẤT KỲ ĐƯỜNG NÀO SỐNG SÓT để đi tiếp sang mốc xj
        unsupported = [
            val_i
            for val_i in domains.get(xi, [])
            if not any(
                self._satisfies_constraint(xi, val_i, xj, val_j)
                for val_j in domains.get(xj, [])
            )
        ]
        # Xóa (gạch bỏ) những ô bế tắc đó khỏi cuốn sổ (domains)
        for value in unsupported:
            domains[xi].remove(value)
        # Trả về True nếu cuốn sổ bị sửa đổi (có ô bị gạch), ngược lại trả về False
        return bool(unsupported)

    # Thuật toán AC-3: Duy trì sự nhất quán trên TOÀN BỘ CUNG ĐƯỜNG bằng Hiệu ứng Domino
    def _ac3(self, domains: Domains, arcs: List[Tuple[int, int]] = None) -> bool:
        # Nếu không truyền vào danh sách cạnh (arcs), tự động tạo danh sách TOÀN BỘ các cặp bước liền kề nhau
        if arcs is None:
            queue = deque(
                arc
                for time in range(self._current_max_time)
                if time in domains and time + 1 in domains
                for arc in ((time, time + 1), (time + 1, time)) # Kiểm tra xuôi và kiểm tra ngược
            )
        else:
            queue = deque(arcs)

        # HÀNG ĐỢI XỬ LÝ (Vòng lặp Domino)
        while queue:
            xi, xj = queue.popleft() # Rút 1 cặp (ví dụ T_1 và T_2) ra khỏi hàng đợi
            
            # Gọi hàm _revise để cắt tỉa bớt rác ở T_1 dựa trên tình hình của T_2
            if not self._revise(domains, xi, xj):
                continue # Nếu không có gì bị gạch bỏ, Domino dừng lại ở đây.
                
            # Nếu T_1 bị gạch SẠCH SÀNH SANH ô trống -> Đồng nghĩa Kế hoạch sụp đổ hoàn toàn
            if not domains.get(xi, []):
                return False
                
            # ĐIỂM SÁNG GIÁ NHẤT: HIỆU ỨNG DOMINO
            # Vì T_1 vừa bị gạch bớt 1 số ô (tức là T_1 hẹp đường hơn), nó sẽ gây ảnh hưởng ngược lại cho T_0!
            # Nên phải nhét T_0 (các hàng xóm xk của xi) trở lại vào hàng đợi để ép nó tự kiểm tra lại bản thân.
            for xk in (xi - 1, xi + 1):
                if xk != xj and 0 <= xk <= self._current_max_time and xk in domains:
                    queue.append((xk, xi))
        # Nếu Domino chạy xong mà chưa bị sụp đổ (domains.get rỗng), AC-3 báo cáo THÀNH CÔNG!
        return True

    # Hàm quay lui kết hợp MAC (Maintaining Arc Consistency)
    def _backtrack_mac(
        self, assignment: Assignment, domains: Domains, max_time: int
    ) -> Optional[Assignment]:
        self._record_assignment(assignment) # Vẽ chấm vàng lên UI
        if len(assignment) == max_time + 1:
            return assignment if assignment[max_time] == self._cheese_pos else None

        var = self._next_var(assignment, max_time)
        if var is None:
            return None

        for value in self._order_domain_values(var, domains.get(var, [])):
            if not self._is_consistent(var, value, assignment):
                continue
                
            assignment[var] = value
            new_domains = clone_domains(domains)
            new_domains[var] = [value] # Ép mốc thời gian hiện tại chỉ có 1 lựa chọn duy nhất là ô vừa dẫm vào
            
            # Khởi mào Hiệu ứng Domino: Kích hoạt kiểm tra lan truyền từ ô vừa dẫm sang các ô tương lai
            arcs = [
                (neighbor_var, var)
                for neighbor_var in (var - 1, var + 1)
                if 0 <= neighbor_var <= max_time and neighbor_var not in assignment
            ]
            
            # Gọi Nhãn thuật AC-3 nhìn thấu tương lai
            if self._ac3(new_domains, arcs or None):
                # Nếu tương lai hoàn toàn suôn sẻ, mạnh dạn bước tiếp
                result = self._backtrack_mac(assignment, new_domains, max_time)
                if result is not None:
                    return result
            # Rút chân lại nếu AC-3 phát hiện ngõ cụt ở tương lai xa
            del assignment[var]
        return None

    # HÀM KÍCH HOẠT CHÍNH
    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        self._prepare(state)
        for max_time in self._attempt_limits():
            self._current_max_time = max_time
            domains = self._init_domains(max_time)
            
            # Khác biệt lớn: Trước khi thợ dò mìn bước bước nào, Tướng quân đã gọi AC-3 để quét qua TOÀN BỘ BẢN ĐỒ.
            # Lọc sạch hàng tỷ ngã rẽ vô lý ngay từ lúc chưa xuất phát!
            if not self._ac3(domains):
                continue
                
            solution = self._backtrack_mac({0: self._start_pos}, domains, max_time)
            if solution:
                self._current_path = self._path_from_solution(solution)
                return self._current_path
        self._current_path = []
        return None
