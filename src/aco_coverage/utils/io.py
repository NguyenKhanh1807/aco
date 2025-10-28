# src/aco_coverage/utils/io.py
import os
import numpy as np

def _parse_txt_map(path: str):
    """Parser linh hoạt: hỗ trợ '0/1', '.#', có/không có khoảng trắng."""
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            # nếu có khoảng trắng -> tách
            toks = line.split()
            if len(toks) > 1:
                vals = []
                for t in toks:
                    if t in ("0", ".", "free"):
                        vals.append(0)
                    elif t in ("1", "#", "X", "obs"):
                        vals.append(1)
                    else:
                        # cố gắng ép số
                        try:
                            vals.append(1 if int(t) != 0 else 0)
                        except:
                            # ký tự lạ thì coi như tường
                            vals.append(1)
                rows.append(vals)
            else:
                # không khoảng trắng -> đọc từng ký tự
                vals = []
                for ch in line:
                    if ch in ("0", ".", " "):
                        vals.append(0)
                    elif ch in ("1", "#", "X"):
                        vals.append(1)
                    else:
                        # ký tự lạ thì coi như tường
                        try:
                            vals.append(1 if int(ch) != 0 else 0)
                        except:
                            vals.append(1)
                rows.append(vals)
    arr = np.array(rows, dtype=int)
    return arr

def load_grid(map_path: str):
    """Cố gắng tạo Grid từ nhiều API khác nhau để tương thích ngược."""
    from aco_coverage.aco.grid import Grid  # import tại runtime để tránh vòng lặp

    # 1) Nếu lớp Grid đã có from_file/from_txt/... thì dùng luôn
    if hasattr(Grid, "from_file") and callable(getattr(Grid, "from_file")):
        return Grid.from_file(map_path)
    if hasattr(Grid, "from_txt") and callable(getattr(Grid, "from_txt")):
        return Grid.from_txt(map_path)
    if hasattr(Grid, "load") and callable(getattr(Grid, "load")):
        return Grid.load(map_path)
    if hasattr(Grid, "load_from_file") and callable(getattr(Grid, "load_from_file")):
        return Grid.load_from_file(map_path)

    # 2) Fallback: tự parse rồi truyền vào constructor phổ biến Grid(grid_array)
    arr = _parse_txt_map(map_path)

    try:
        # Trường hợp Grid nhận (arr) trực tiếp
        return Grid(arr)
    except TypeError:
        # Nếu có factory khác như from_array/ from_numpy
        if hasattr(Grid, "from_array"):
            return Grid.from_array(arr)
        if hasattr(Grid, "from_numpy"):
            return Grid.from_numpy(arr)
        # Hết cách: báo lỗi chỉ ra rằng thiếu factory trong Grid
        raise AttributeError(
            "Cannot construct Grid: missing factory methods (from_file/from_txt/...) "
            "and Grid(array) not supported."
        )
