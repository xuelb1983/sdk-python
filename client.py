import time
import requests


class SongzhiClient:
    """松智云 网页截图 API Python SDK"""

    def __init__(self, api_key, base_url="https://api.songzhiyun.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def screenshot(self, url, **kwargs):
        """提交截图任务，轮询直到完成，返回结果 dict"""
        task = self.submit(url, **kwargs)
        return self.poll(task["taskId"])

    def submit(self, url, **kwargs):
        """提交截图任务，立即返回 taskId"""
        body = {"url": url}
        watermark = kwargs.pop("watermark", None)
        body.update({self._snake(k): v for k, v in kwargs.items()})
        if watermark and isinstance(watermark, dict):
            body["watermark"] = {
                "text": watermark.get("text", ""),
                "position": watermark.get("position", "bottom-right"),
                "opacity": watermark.get("opacity", 50),
            }
        resp = self._session.post(
            f"{self.base_url}/api/v1/screenshot", json=body
        )
        data = resp.json()
        if data["code"] != 0:
            raise SongzhiError(data["code"], data["msg"])
        return data["data"]

    def poll(self, task_id, timeout=60, interval=1):
        """轮询任务结果直到完成"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            resp = self._session.get(
                f"{self.base_url}/api/v1/screenshot/{task_id}"
            )
            data = resp.json()
            if data["code"] != 0:
                raise SongzhiError(data["code"], data["msg"])
            task = data["data"]
            if task["status"] == "done":
                return task
            if task["status"] == "failed":
                raise SongzhiError(-1, task.get("error", "截图失败"))
            time.sleep(interval)
        raise SongzhiError(-1, f"截图超时 ({timeout}s)")

    @staticmethod
    def _snake(s):
        return s.replace("fullPage", "full_page").replace("waitMs", "wait_ms").replace("adBlock", "ad_block")


class SongzhiError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")
