# Local LLM Benchmark

本地大模型评测工具，用于记录本地部署大模型的吞吐、延迟和内存占用，支持 OpenAI 兼容接口。

## Features

- 吞吐（throughput）：每秒生成的 token 数
- 延迟（latency）：首 token 延迟（TTFT）与总耗时
- 内存占用（memory usage）：记录评测过程中的资源占用
- 支持 OpenAI 兼容接口（`/chat/completions`），流式测量
- 仅使用 Python 标准库，无第三方依赖
- 结果以 JSON 输出，便于记录和对比

## 使用方法

```bash
python benchmark.py --base-url http://localhost:8000/v1 --model your-model
```

## Example output

```json
{
  "model": "example-local-model",
  "ttft_ms": 420,
  "tokens_per_second": 38.5,
  "prompt_tokens": 128,
  "completion_tokens": 256,
  "total_seconds": 7.07,
  "peak_memory_mb": 8192
}
```

示例文件见 [`examples/sample-result.json`](examples/sample-result.json)。

## Roadmap

- [ ] 多轮运行并输出平均值与分位数
- [ ] 不同 prompt 长度与并发下的吞吐对比
- [ ] 结果导出为 CSV / Markdown 表格
- [ ] 更细的内存与功耗采样

## License

MIT
