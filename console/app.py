"""Giao diện thử nghiệm FloodEye: xem lỗi của mô hình trên các tập đã chấm, chạy thử pipeline, xem trạm mặt đất.

Chạy: .venv/bin/python -m console   (mở http://localhost:8501). Chỉ dùng trên máy cá nhân: không có đăng nhập.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from fastapi.responses import FileResponse, HTMLResponse

from console.errors import load_datasets, image_errors, list_runs, short_side, summarize
from console.learn import asset_path, list_docs, load_glossary, project_map, read_doc, read_source, research_questions
from console.techniques import techniques
from console.report import ROOT as REPORTS, build_report
from console.runs import RunManager, RunRequest, list_sources
from console.sandbox import LIVE_PORT, SandboxManager, SandboxRequest, compare, list_devices
from eval.metrics import SIZE_RANGES

INDEX_HTML = Path(__file__).with_name("index.html")
STATIC = {"learn.js": "text/javascript", "learn.css": "text/css", "sandbox.js": "text/javascript"}


class ReportRequest(BaseModel):
    dataset_name: str
    run: str
    config: str
    iou: float = 0.5
    conf: float = 0.25


def create_app(
    ground_url: str | None = None, runs_root: Path | None = None, reports_root: Path = REPORTS, sandbox_root: Path | None = None,
) -> FastAPI:
    """Tạo ứng dụng; ground_url là trạm mặt đất để nhúng và để lần chạy thử gửi cảnh báo tới (None: không có)."""
    app = FastAPI(title="FloodEye – giao diện thử nghiệm")
    manager = RunManager(runs_root) if runs_root is not None else RunManager()
    sandbox = SandboxManager(sandbox_root) if sandbox_root is not None else SandboxManager()

    def dataset(name: str) -> Any:
        ds = load_datasets().get(name)
        if ds is None or not ds.available:
            raise HTTPException(404, f"Không có tập {name} (hoặc tập test lũ chưa khoá)")
        return ds

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return INDEX_HTML.read_text(encoding="utf-8")

    @app.get("/static/{name}")
    def static_file(name: str) -> Response:
        if name not in STATIC:
            raise HTTPException(404, "Không có file")
        return Response(Path(__file__).with_name(name).read_text(encoding="utf-8"), media_type=STATIC[name])

    @app.get("/api/info")
    def info() -> dict[str, Any]:
        return {"ground_url": ground_url, "size_bins": list(SIZE_RANGES)}

    # --- Hiểu dự án ----------------------------------------------------------------------------------------------

    @app.get("/api/learn/map")
    def learn_map() -> dict[str, Any]:
        return project_map()

    @app.get("/api/learn/techniques")
    def learn_techniques() -> dict[str, Any]:
        """Kỹ thuật, paper gốc, cải tiến, số liệu; và các điều cần nhớ (console/techniques.py)."""
        return techniques()

    @app.get("/api/learn/questions")
    def learn_questions() -> dict[str, Any]:
        """Câu hỏi nghiên cứu và câu hỏi con, đọc lại TONG_QUAN.md mục 1.3 mỗi lần."""
        return research_questions()

    @app.get("/api/learn/glossary")
    def learn_glossary() -> list[dict[str, Any]]:
        """Đọc lại docs/THUAT_NGU.md mỗi lần, nên sửa bảng là trang thấy ngay."""
        return load_glossary()

    @app.get("/api/learn/docs")
    def learn_docs() -> list[dict[str, str]]:
        return list_docs()

    @app.get("/api/learn/doc")
    def learn_doc(path: str) -> Response:
        try:
            return Response(read_doc(path), media_type="text/plain; charset=utf-8")
        except ValueError as error:
            raise HTTPException(404, str(error)) from error

    @app.get("/api/learn/asset")
    def learn_asset(path: str) -> FileResponse:
        try:
            return FileResponse(asset_path(path))
        except ValueError as error:
            raise HTTPException(404, str(error)) from error

    @app.get("/api/learn/source")
    def learn_source(path: str) -> Response:
        try:
            return Response(read_source(path), media_type="text/plain; charset=utf-8")
        except ValueError as error:
            raise HTTPException(404, str(error)) from error

    # --- Xem lỗi -------------------------------------------------------------------------------------------------

    @app.get("/api/datasets")
    def datasets() -> list[dict[str, Any]]:
        """Tập có ảnh (tập lũ chỉ khi đã khoá) và các lần chạy trên nó."""
        return [
            {"name": d.name, "title": d.title, "runs": list_runs(d)}
            for d in load_datasets().values() if d.available
        ]

    @app.get("/api/errors")
    def errors(
        dataset_name: str, run: str, config: str, iou: float = 0.5, conf: float = 0.25, size: str = "all",
        tag: str | None = None,
    ) -> dict[str, Any]:
        """Số người thấy, bỏ sót, báo nhầm của từng ảnh và của cả tập."""
        if size not in SIZE_RANGES:
            raise HTTPException(400, f"size phải là một trong {list(SIZE_RANGES)}")
        return summarize(dataset(dataset_name), run, config, iou, conf, size, tag or None)

    @app.get("/api/errors/image")
    def errors_image(dataset_name: str, run: str, config: str, image: str, iou: float = 0.5, conf: float = 0.25) -> dict[str, Any]:
        """Box của một ảnh để vẽ: thấy (xanh), bỏ sót (đỏ), báo nhầm (cam), nằm trong vùng bỏ qua (xám)."""
        ds = dataset(dataset_name)
        try:
            err, preds, confs, gts, ignore, (width, height) = image_errors(ds, run, config, image, iou, conf)
        except KeyError as error:
            raise HTTPException(404, f"Không có ảnh {image}") from error
        gt_side, pred_side = short_side(gts), short_side(preds)

        def box(b: Any) -> list[float]:
            return [round(float(v), 1) for v in b]

        return {
            "width": width, "height": height,
            "tp": [{"box": box(gts[j]), "pred": box(preds[i]), "conf": round(float(confs[i]), 3),
                    "px": round(float(gt_side[j]), 1)} for i, j in err.tp],
            "fn": [{"box": box(gts[j]), "px": round(float(gt_side[j]), 1)} for j in err.fn],
            "fp": [{"box": box(preds[i]), "conf": round(float(confs[i]), 3), "px": round(float(pred_side[i]), 1)} for i in err.fp],
            "ignored_preds": [{"box": box(preds[i])} for i in err.ignored],
            "ignore_regions": [box(b) for b in (ignore if ignore is not None else [])],
        }

    @app.get("/api/image")
    def image_file(dataset_name: str, image: str) -> FileResponse:
        ds = dataset(dataset_name)
        path = ds.images / Path(image).name  # chỉ tên file: không cho đi ra ngoài thư mục ảnh
        if not path.is_file():
            raise HTTPException(404, "Không có ảnh")
        return FileResponse(path)

    @app.post("/api/reports")
    def make_report(req: ReportRequest) -> dict[str, str]:
        """Báo cáo phân tích lỗi (console/report.py): bảng theo nhóm kích thước, ảnh cắt các lỗi tiêu biểu."""
        out = build_report(dataset(req.dataset_name), req.run, req.config, req.iou, req.conf, root=reports_root)
        return {"url": f"/reports/{out.name}/report.html", "path": str(out / "report.md")}

    @app.get("/reports/{name}/{file:path}")
    def report_file(name: str, file: str) -> FileResponse:
        base = (reports_root / Path(name).name).resolve()
        path = (base / file).resolve()
        if base not in path.parents or not path.is_file():
            raise HTTPException(404, "Không có file")
        return FileResponse(path)

    # --- Chạy thử ------------------------------------------------------------------------------------------------

    @app.get("/api/sources")
    def sources() -> dict[str, Any]:
        return list_sources()

    @app.post("/api/runs")
    def start_run(req: RunRequest) -> dict[str, str]:
        try:
            return {"id": manager.start(req, ground_url)}
        except ValueError as error:
            raise HTTPException(400, str(error)) from error

    @app.get("/api/runs")
    def runs() -> list[dict[str, Any]]:
        return manager.list()

    def run_dir(run_id: str) -> Path:
        d = manager.root / Path(run_id).name
        if not (d / "console_request.json").is_file():
            raise HTTPException(404, "Không có lần chạy này")
        return d

    @app.get("/api/runs/{run_id}")
    def run_detail(run_id: str) -> dict[str, Any]:
        run_dir(run_id)
        return manager.detail(Path(run_id).name)

    @app.get("/api/runs/{run_id}/frame/{frame}")
    def run_frame(run_id: str, frame: str) -> FileResponse:
        path = run_dir(run_id) / "frames" / f"{Path(frame).name}.jpg"
        if not path.is_file():
            raise HTTPException(404, "Không có khung")
        return FileResponse(path)

    # --- Sân thử mô phỏng ---------------------------------------------------------------------------------------

    @app.get("/api/sandbox/options")
    def sandbox_options() -> dict[str, Any]:
        """Thiết bị chọn được, giá trị mặc định và giới hạn của từng tham số (để giao diện dựng form)."""
        schema = SandboxRequest.model_json_schema()
        return {"devices": list_devices(), "defaults": SandboxRequest().model_dump(), "fields": schema["properties"],
                "ground_url": ground_url, "live_url": f"http://localhost:{LIVE_PORT}/"}

    @app.post("/api/sandbox")
    def sandbox_start(req: SandboxRequest) -> dict[str, str]:
        try:
            return {"id": sandbox.start(req, ground_url)}
        except RuntimeError as error:
            raise HTTPException(409, str(error)) from error

    @app.get("/api/sandbox")
    def sandbox_list() -> dict[str, Any]:
        runs = sandbox.list()
        return {"runs": runs, "compare": compare(runs), "running": sandbox.running()}

    @app.get("/api/sandbox/{run_id}")
    def sandbox_detail(run_id: str) -> dict[str, Any]:
        rid = Path(run_id).name
        if not (sandbox.root / rid / "request.json").is_file():
            raise HTTPException(404, "Không có lần chạy này")
        return sandbox.detail(rid)

    @app.get("/api/runs/{run_id}/crop/{alert_id}")
    def run_crop(run_id: str, alert_id: str) -> Response:
        run_dir(run_id)
        jpeg = manager.crop(Path(run_id).name, alert_id)
        if jpeg is None:
            raise HTTPException(404, "Không có ảnh cắt")
        return Response(jpeg, media_type="image/jpeg")

    return app
