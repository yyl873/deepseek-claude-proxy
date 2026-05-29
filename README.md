# DeepSeek Claude Proxy

将 Claude Code 的 Anthropic API 格式翻译为 DeepSeek API 格式的本地代理。

## 为什么需要这个？

Claude Code 发送 `system` 角色消息在 `messages` 数组中，但 DeepSeek 的 API 要求 `system` 作为顶层字段。这个代理在本地做格式转换，让你能用 DeepSeek 作为 Claude Code 的后端。

## 使用方法

### 1. 配置 Claude Code

在 `~/.claude/settings.json`（项目级则在 `.claude/settings.json`）中添加：

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "你的DeepSeek API Key",
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:9999",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "deepseek-v4-flash",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "deepseek-v4-pro",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "deepseek-v4-pro",
    "ANTHROPIC_MODEL": "deepseek-v4-pro"
  }
}
```

### 2. 启动代理

**Windows:** 双击 `start-proxy.bat`

**macOS / Linux:**
```bash
python deepseek-proxy.py
```

代理启动后监听 `http://127.0.0.1:9999`，窗口保持打开即可。

### 3. 使用 Claude Code

保持代理运行，正常使用 Claude Code，所有请求会自动走 DeepSeek。

## 工作原理

```
Claude Code → 127.0.0.1:9999 (代理) → api.deepseek.com
                  ↑
          翻译 system 消息格式
```

## 注意事项

- 如果使用 CC Switch 等工具，确保它们不会覆盖 `.claude/settings.json`
- Python 3 运行环境
