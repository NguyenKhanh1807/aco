---

# README.md

```markdown
# 🐜 ACO Coverage Planner

Dự án triển khai **thuật toán tối ưu bầy đàn kiến (Ant Colony Optimization - ACO)** cho bài toán **coverage path planning** và so sánh với phương pháp baseline **Lawnmower (cắt cỏ)**.

Mục tiêu:
- So sánh hiệu năng giữa LawnMower và ACO trong việc phủ bản đồ (coverage).
- Đo các chỉ số: coverage (%), chiều dài đường đi, số lần rẽ, mức độ overlap, và thời gian thực thi.
- Sinh báo cáo và trực quan hóa đường đi.

---

## 📂 Cấu trúc thư mục

```

BTL/
│── data/
│   └── maps/                  # Các bản đồ test (*.txt)
│
│── results/                   # Lưu kết quả (CSV, hình vẽ, báo cáo)
│   ├── results.csv
│   ├── viz/
│   └── report/
│
│── scripts/
│   └── analyze_results.py      # Script phân tích và sinh báo cáo
│
│── src/
│   └── aco_coverage/
│       ├── aco/                # Thuật toán ACO
│       │   ├── aco.py
│       │   ├── grid.py
│       │   └── planner.py
│       ├── baselines/          # Thuật toán baseline (lawnmower, A*)
│       ├── utils/              # Hàm tiện ích IO, helper
│       ├── viz.py              # Hàm vẽ đường đi trên bản đồ
│       ├── runner.py           # Hàm run_planner, run_batch
│       └── cli.py              # CLI entry point (Typer)
│
│── pyproject.toml              # Cấu hình build/install
│── README.md                   # Tài liệu này

````

---

## ⚙️ Cài đặt

Yêu cầu:
- Python >= 3.10
- pip >= 21

Clone repo và cài đặt ở chế độ development:

```bash
git clone <repo>
cd BTL
pip install -e .
````

Sau khi cài, bạn sẽ có lệnh CLI tên là **`aco`**.

---

## 🚀 Sử dụng CLI

### 1. Chạy một bản đồ

Chạy ACO hoặc LawnMower trên 1 file map:

```bash
aco run data/maps/room_empty_32x32.txt aco --out-csv results/results.csv
aco run data/maps/room_empty_32x32.txt lawnmower
```

### 2. Chạy batch nhiều bản đồ

Tự động chạy trên tất cả file map trong thư mục:

```bash
aco batch --maps-dir data/maps --out-csv results/results.csv
```

👉 Output: file `results/results.csv`

---

### 3. Phân tích kết quả

Sinh bảng so sánh & biểu đồ:

```bash
aco analyze --csv results/results.csv --outdir results/report
```

Output trong `results/report/`:

* `overall_summary.csv` : kết quả trung bình theo phương pháp
* `per_map_comparison.csv` : so sánh chi tiết ACO vs LawnMower
* Biểu đồ PNG:

  * `avg_coverage.png`
  * `avg_length.png`
  * `avg_turns.png`
  * `avg_overlap.png`
  * `avg_time.png`
  * `*_per_map.png`

---

### 4. Vẽ đường đi (Visualization)

```bash
aco viz data/maps/warehouse_64x64.txt aco --out-png results/viz/warehouse_aco.png
aco viz data/maps/warehouse_64x64.txt lawnmower --out-png results/viz/warehouse_lm.png
```

👉 Output: ảnh đường đi được vẽ và lưu trong `results/viz/`.

---

## 📊 Metrics được đo lường

* **coverage (%)**: % số ô trống được phủ
* **length**: tổng chiều dài đường đi
* **turns**: số lần rẽ
* **overlap**: tỉ lệ đi đè lên ô đã thăm
* **time_sec**: thời gian chạy (giây)

---

## 🔬 Kết quả mẫu

Khi chạy batch 8 bản đồ:

* **Coverage trung bình**:

  * LawnMower: ~100%
  * ACO: ~80–90%
* **ACO** thường sinh đường đi dài hơn, nhiều turns và overlap hơn.
* **LawnMower** ổn định, đơn giản nhưng không tối ưu trong một số trường hợp.

Báo cáo chi tiết nằm trong `results/report/`.

---

## ⚡ Tinh chỉnh tham số ACO

Trong `aco/aco.py`, bạn có thể chỉnh:

* `ants`: số lượng kiến
* `iters`: số vòng lặp
* `alpha, beta, rho`: trọng số pheromone và heuristic
* `revisit_penalty`, `turn_penalty`: phạt khi đi lại ô cũ hoặc rẽ nhiều

Ví dụ gọi trực tiếp:

```python
from aco_coverage.aco.aco import ACOCoverage
grid = Grid.from_file("data/maps/room_empty_32x32.txt")
aco = ACOCoverage(grid, ants=12, iters=40, alpha=1.2, beta=3.5, rho=0.15)
path, metrics = aco.run(start=(0,0))
print(metrics)
```

---

## ✨ Công nghệ sử dụng

* Python 3.10+
* [Typer](https://typer.tiangolo.com/) (CLI)
* Numpy, Pandas, Matplotlib (phân tích + vẽ biểu đồ)

---

## 📄 License

MIT License

```

---

Bạn có muốn mình **thêm hình ảnh minh họa trực tiếp vào README** (ví dụ nhúng `results/viz/warehouse_aco.png`) để báo cáo nhìn trực quan hơn không?
```
