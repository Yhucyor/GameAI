from enum import Enum # Nhập thư viện Enum (Kiểu liệt kê) từ bộ thư viện chuẩn của Python

class Action(Enum): # Tạo lớp Action kế thừa từ Enum để giới hạn danh sách hành động hợp lệ
    UP = "UP"       # Hành động di chuyển Lên
    DOWN = "DOWN"   # Hành động di chuyển Xuống
    LEFT = "LEFT"   # Hành động di chuyển Trái
    RIGHT = "RIGHT" # Hành động di chuyển Phải
    STAY = "STAY"   # Hành động Đứng yên (Không di chuyển)
    JUMP = "JUMP"   # Hành động Nhảy (Dành cho Platformer)
    JUMP_LEFT = "JUMP_LEFT" # Nhảy chéo sang trái
    JUMP_RIGHT = "JUMP_RIGHT" # Nhảy chéo sang phải
