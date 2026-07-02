from typing import List, Optional, Tuple

from agents.algorithms.group_5_csp.base import Assignment, CSPAgentBase, Domains, Position
from agents.search_utils import clone_domains, manhattan


class ForwardCheckingCSPAgent(CSPAgentBase):
    # Hàm Lọc trước (Forward Checking): "Nhìn xa trông rộng" 1 bước
    # Thay vì nhắm mắt đi bừa, khi Jerry nhấc chân định bước vào ô (value) ở mốc (var)
    # Nó sẽ nhìn sang mốc thời gian tiếp theo (next_var) xem còn chỗ nào để đi không.
    def _forward_check(
        self,
        domains: Domains, # Cuốn sổ ghi chép các lựa chọn (ô) còn lại cho từng thời điểm
        assignment: Assignment, # Lịch trình hiện tại
        var: int, # Mốc thời gian hiện tại
        value: Position, # Ô định bước vào
    ) -> Optional[Domains]:
        next_var = var + 1
        # Nếu đã đến mốc thời gian cuối cùng, không cần nhìn trước nữa
        if next_var > self._current_max_time:
            return domains

        # Tạo một bản sao của cuốn sổ để nháp, tránh làm hỏng bản gốc
        new_domains = clone_domains(domains)
        
        # Chỉ những ô xung quanh ô hiện tại (value) và chính nó (STAY) mới là hợp lệ cho bước tiếp theo
        allowed_positions = set(self._get_neighbors(value)) | {value}
        spike_pos = self._get_spike_position_at_time(next_var)
        
        # Bắt đầu LỌC (Cắt tỉa) các lựa chọn vô lý ở bước tiếp theo
        pruned = [
            candidate
            for candidate in new_domains.get(next_var, [])
            if candidate in allowed_positions # Phải nằm trong tầm nhảy
            and candidate != spike_pos # Phải né cái gai (Spike) ra
            # Khoảng cách từ ô đó tới đích không được lớn hơn quỹ thời gian còn lại
            and manhattan(candidate, self._cheese_pos) <= self._current_max_time - next_var
        ]
        
        # Nếu lọc xong mà không còn ô nào để đi (pruned rỗng) -> BƯỚC ĐI HIỆN TẠI LÀ MỘT SAI LẦM TAI HẠI (NGÕ CỤT)!
        if not pruned:
            return None # Trả về None để báo hiệu Thất bại ngay lập tức
            
        # Nếu vẫn còn đường sống, cập nhật danh sách các ô hợp lệ vào sổ nháp
        new_domains[next_var] = pruned
        return new_domains

    # Hàm quay lui kết hợp Forward Checking (Backtracking with Forward Checking)
    def _backtrack_fc(
        self, assignment: Assignment, domains: Domains, max_time: int
    ) -> Optional[Assignment]:
        # Ghi hình lại tiến trình để vẽ mấy cái chấm vàng lên UI
        self._record_assignment(assignment)
        
        # ĐIỀU KIỆN DỪNG: Đã đi hết quỹ thời gian cho phép
        if len(assignment) == max_time + 1:
            # Nếu ô cuối cùng đúng là phô mai -> Thành công rực rỡ! Ngược lại -> Thất bại.
            return assignment if assignment[max_time] == self._cheese_pos else None

        # Lấy mốc thời gian tiếp theo cần suy nghĩ
        var = self._next_var(assignment, max_time)
        if var is None:
            return None

        # Lấy danh sách các ô CÓ THỂ ĐI ở mốc (var). Danh sách này đã được hàm order_domain sắp xếp Ưu tiên
        for value in self._order_domain_values(var, domains.get(var, [])):
            # BƯỚC 1: Kiểm tra tính hợp lệ cơ bản (Có đụng tường không?)
            if not self._is_consistent(var, value, assignment):
                continue
                
            # BƯỚC 2: Thử đặt chân vào ô đó
            assignment[var] = value
            
            # BƯỚC 3: Dùng Nhãn thuật "Forward Check" nhìn trước 1 bước xem tương lai có bị kẹt không
            new_domains = self._forward_check(domains, assignment, var, value)
            
            # Nếu Nhãn thuật báo CÒN ĐƯỜNG SỐNG (new_domains không bị None)
            if new_domains is not None:
                # Đệ quy: Tiếp tục hành trình với cuốn sổ (new_domains) đã được LỌC SẠCH RÁC
                result = self._backtrack_fc(assignment, new_domains, max_time)
                if result is not None: # Nếu mò ra tới đích
                    return result
                    
            # Nếu Nhãn thuật báo NGÕ CỤT, hoặc đệ quy mò 1 hồi rồi bế tắc -> Rút chân lại (Xóa dấu vết) để thử ô khác
            del assignment[var]
            
        # Đã thử hết mọi ngã rẽ mà vẫn chết -> Chịu thua (Backtrack về mốc trước đó)
        return None

    # Hàm KÍCH HOẠT toàn bộ quá trình giải mã CSP bằng thuật toán Forward Checking
    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        self._prepare(state) # Khởi tạo dữ liệu bản đồ
        
        # Chiến thuật Iterative Deepening: Thử quỹ thời gian từ ngắn đến dài (Ví dụ: 10 bước, rồi 15 bước...)
        for max_time in self._attempt_limits():
            self._current_max_time = max_time
            
            # Ngay từ bước 0 (vạch xuất phát), Lọc bớt các lựa chọn vô lý cho bước 1
            domains = self._forward_check(self._init_domains(max_time), {0: self._start_pos}, 0, self._start_pos)
            if domains is None:
                continue # Nếu ngay tại vạch xuất phát mà đã vô vọng thì nới lỏng thời gian ra thử lại
                
            # Bắt đầu mò đường với cuốn sổ (domains) đã được lọc bớt rác ngay từ đầu
            solution = self._backtrack_fc({0: self._start_pos}, domains, max_time)
            
            if solution: # Nếu mò thành công
                self._current_path = self._path_from_solution(solution) # Dịch ra tọa độ màu xanh lá ném cho UI
                return self._current_path
                
        # Nếu nới hết cỡ thời gian (đã thử hết attempt_limits) mà vẫn kẹt cứng
        self._current_path = []
        return None
