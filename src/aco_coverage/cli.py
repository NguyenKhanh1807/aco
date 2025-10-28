import os
import sys
import typer
from typing import Optional

from .runner import run_planner, run_batch

app = typer.Typer(add_completion=False, help="ACO Coverage – CLI")


@app.command(help="Chạy 1 map với phương pháp cho trước và in metrics. Tuỳ chọn ghi thêm vào CSV.")
def run(
    map: str = typer.Argument(..., help="Đường dẫn file map .txt"),
    method: str = typer.Argument("aco", help="aco | lawnmower"),
    out_csv: Optional[str] = typer.Option(None, help="Nếu set, append metrics vào CSV"),
):
    _, _, m = run_planner(map, method)
    typer.echo(m)
    if out_csv:
        # để tiện: dùng batch 1-map tái sử dụng logic từ run_batch
        run_batch(os.path.dirname(map) or ".", out_csv, only_maps=[map])


@app.command(help="Chạy toàn bộ map trong thư mục và ghi kết quả vào CSV.")
def batch(
    maps_dir: str = typer.Option("data/maps", help="Folder chứa các map *.txt"),
    out_csv: str = typer.Option("results/results.csv", help="CSV xuất kết quả"),
):
    run_batch(maps_dir, out_csv)
    typer.echo(f"Saved results to {out_csv}")


@app.command(help="Vẽ đường đi lên ảnh PNG.")
def viz(
    map: str = typer.Argument(..., help="Đường dẫn file map .txt"),
    method: str = typer.Argument(..., help="aco | lawnmower"),
    out_png: str = typer.Option("results/viz/path.png", help="Đường dẫn ảnh PNG kết quả"),
):
    # Vẽ dùng cùng planner
    from .viz import draw_path  # bạn đã có util tương tự; hoặc di chuyển code viz vào đây

    grid, path, m = run_planner(map, method)
    os.makedirs(os.path.dirname(out_png) or ".", exist_ok=True)
    draw_path(grid, path, out_png)
    typer.echo(f"Saved: {out_png}")
    typer.echo(f"metrics: {m}")


@app.command(help="Phân tích CSV kết quả, sinh bảng/biểu đồ vào thư mục outdir.")
def analyze(
    csv_path: str = typer.Option("results/results.csv", "--csv", "--csv-path", help="CSV kết quả"),
    outdir: str = typer.Option("results/report", "--outdir", help="Thư mục xuất report"),
):
    # Cho phép import scripts/analyze_results.py
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if root not in sys.path:
        sys.path.insert(0, root)

    try:
        from scripts.analyze_results import main as analyze_main
    except Exception as e:
        typer.echo(f"[ERROR] cannot import scripts.analyze_results: {e}", err=True)
        raise typer.Exit(code=1)

    analyze_main(csv_path, outdir)


def main():
    """Entry point cho console-script `aco`."""
    app()


if __name__ == "__main__":
    main()
