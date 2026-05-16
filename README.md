# 松智云 Python SDK

网页截图 API 的 Python 客户端库。

## 安装

```bash
pip install songzhiyun
```

## 使用

```python
from songzhiyun import SongzhiClient

client = SongzhiClient("sk-xxx")
result = client.screenshot("https://example.com", width=1280, height=720)
print(result["imageUrl"])
```

## License

MIT
