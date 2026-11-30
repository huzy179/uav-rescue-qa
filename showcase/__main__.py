"""Máy chủ của chế độ trình chiếu: phục vụ trang và chạy nhiệm vụ với hàng đợi gửi thật của drone (edge.alerts.Outbox).

Cắt sóng là thật theo nghĩa: nút trên màn hình làm `send` của đường truyền trả về thất bại, còn lưu, chờ, thăm dò và gửi bù do
Outbox làm, cùng mã và cùng tham số (`probe_s = 2`) với cấu hình demo. Cảnh báo phát lại từ log chạy thật trên SeaDronesSee v21.

Ví dụ:
    .venv/bin/python -m showcase.build   # một lần
    .venv/bin/python -m showcase         # http://127.0.0.1:8600
"""

from __future__ import annotations

import argparse
import functools
import json
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from edge.alerts import Outbox, OutboxMessage
from shared.config import parse_args_with_config
from shared.schema import Alert

PAGE = Path(__file__).with_name("index.html")


class SwitchTransport:
    """Đường truyền có công tắc; ghi lại gói toạ độ trạm đã nhận."""

    def __init__(self) -> None:
        self.up = True
        self.received: dict[str, float] = {}
        self.failed = 0

    def send(self, msg: OutboxMessage, now: float) -> bool:
        if not self.up:
            self.failed += 1
            return False
        self.received.setdefault(msg.alert_id, now)
        return True


class Mission:
    """Một chuyến bay phát lại. Thời gian truyền từ ngoài vào (`advance`), nên kiểm thử được mà không cần chờ."""

    def __init__(self, alerts: list[dict[str, Any]], duration: float, db: Path, probe_s: float = 2.0) -> None:
        self.alerts = sorted(alerts, key=lambda a: a["t"])
        self.duration = duration
        self.link = SwitchTransport()
        self.outbox = Outbox(db, self.link, probe_s=probe_s)
        self.now, self.made = 0.0, 0
        self.created: dict[str, float] = {}

    def advance(self, now: float) -> None:
        self.now = now
        while self.made < len(self.alerts) and self.alerts[self.made]["t"] <= now:
            a = self.alerts[self.made]
            fields = {k: v for k, v in a.items() if k not in ("kind", "person")}  # hai khoá chấm điểm, chỉ để chiếu
            self.outbox.enqueue(Alert(**fields), None, a["t"])
            self.created[a["alert_id"]] = a["t"]
            self.made += 1
        self.outbox.pump(now)

    def state(self) -> dict[str, Any]:
        waits = [self.link.received[i] - t for i, t in self.created.items() if i in self.link.received]
        return {"t": self.now, "up": self.link.up, "created": self.created, "received": self.link.received, "failed": self.link.failed,
                "pending": self.outbox.pending(), "total": len(self.alerts), "max_wait": max(waits, default=0.0),
                "done": self.now >= self.duration and self.made == len(self.alerts) and self.outbox.pending() == 0}


class Runner(threading.Thread):
    """Chạy Mission theo đồng hồ máy; SQLite chỉ được chạm trong luồng này."""

    def __init__(self, alerts: list[dict[str, Any]], duration: float, folder: Path) -> None:
        super().__init__(daemon=True)
        self.alerts, self.duration, self.folder = alerts, duration, folder
        self.command: str | None = None
        self.link_up = True
        self.snapshot: dict[str, Any] = {"t": 0, "up": True, "created": {}, "received": {}, "failed": 0, "pending": 0,
                                         "total": len(alerts), "max_wait": 0, "done": False, "running": False}

    def run(self) -> None:
        mission: Mission | None = None
        start, n = 0.0, 0
        while True:
            command, self.command = self.command, None
            if command in ("start", "stop") and mission is not None:
                mission.outbox.close()
                mission = None
            if command == "start":
                n += 1
                mission, start, self.link_up = Mission(self.alerts, self.duration, self.folder / f"outbox{n}.sqlite"), time.monotonic(), True
            if mission is not None:
                mission.link.up = self.link_up
                mission.advance(time.monotonic() - start)
                self.snapshot = {**mission.state(), "running": True}
            elif self.snapshot["running"]:
                self.snapshot = {**self.snapshot, "running": False}
            time.sleep(0.1)


class Handler(SimpleHTTPRequestHandler):
    runner: Runner

    def log_message(self, *args: Any) -> None:
        pass

    def reply(self, body: bytes, kind: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/":
            self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self.reply(json.dumps(self.runner.snapshot).encode(), "application/json")
        else:
            super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        action = self.path.removeprefix("/api/")
        if action in ("start", "stop"):
            self.runner.command = action
        elif action in ("cut", "restore"):
            self.runner.link_up = action == "restore"
        else:
            self.send_error(404)
            return
        self.reply(b"{}", "application/json")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=Path, default=Path("runs/demo/show"))
    p.add_argument("--port", type=int, default=8600)
    return p


def main() -> None:
    args = parse_args_with_config(build_parser())
    if not (args.data / "data.json").exists():
        raise SystemExit("Chưa có dữ liệu: chạy `.venv/bin/python -m showcase.build` trước")
    sea = json.loads((args.data / "data.json").read_text(encoding="utf-8"))["sea"]
    with tempfile.TemporaryDirectory() as tmp:
        Handler.runner = Runner(sea["mission"], sea["duration"], Path(tmp))
        Handler.runner.start()
        # Chỉ nghe trên máy này: ảnh lũ có bản quyền, không mở ra mạng của phòng bảo vệ.
        server = ThreadingHTTPServer(("127.0.0.1", args.port), functools.partial(Handler, directory=str(args.data)))
        print(f"Trình chiếu: http://127.0.0.1:{args.port}  (F11 toàn màn hình; → tiếp, ← lùi, Ctrl+C tắt)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
