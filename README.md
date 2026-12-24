# Local LLM Benchmark

本地大模型评测工具，用于记录本地部署大模型的吞吐、延迟和内存占用，支持 OpenAI 兼容接口。

## 功能

- 吞吐（throughput）：每秒生成的 token 数
- 延迟（latency）：首 token 延迟与总耗时
- 内存占用（memory usage）：记录评测过程中的资源占用
- 支持 OpenAI 兼容接口（`/chat/completions`）

## 使用方法

```bash
python benchmark.py --base-url http://localhost:8000/v1 --model your-model
```

运行后以 JSON 形式输出评测结果。
