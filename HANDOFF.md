# Codex LB 维护交接 · 2026-12-27

本次交付保留了已有提交和合并历史。目标是 `hrz6976/codex-lb` 的 `main`，上游为 `Soju06/codex-lb`。本文档单独提交，代码版本为 `f1a0a4661`。

## 从哪里开始审查

| 比较范围 | 用途 |
| --- | --- |
| `72630bbfe..f1a0a4661` | 从 fork 原有的 `main` 到交付代码，共 236 个上游提交和 3 个本地提交 |
| `42fec2a29..f1a0a4661` | 相对本次合入的上游版本，查看本地维护的 79 个文件差异 |

先运行 `git diff --stat 42fec2a29 f1a0a4661`。合并提交 `f1a0a4661` 包含 Bark 功能和桥接测试，单独摘取前两个功能提交会漏掉这些改动。

## 下次同步上游时要保留的行为

- **按 API Key 比较用量**（`c5991ecde`）。APIs 页面默认显示最近七天，允许切换到累计值。列表接口省略 `usageWindow` 时仍返回累计值。七天统计依赖保留的请求日志，日志保留期过短会影响结果。参见[前端规范](openspec/specs/frontend-architecture/spec.md)。
- **访客只读权限**（`ec51d83a4`）。访客可以看密钥清单、趋势和用量，也可以按密钥筛选请求日志。访客看不到完整密钥，账户邮箱会脱敏，创建、修改、重新生成和删除请求应返回 403。Viewer 的权限保持不变。参见[认证说明](docs/authentication.md)。
- **Bark 通知**（`f1a0a4661`）。默认关闭。刷新周期完成时，即便没有新写入的用量数据，也要检查可用账户的配额。数据缺失或过期时应保持静默。去重状态保存在进程内，重启或切换主节点可能重复通知。参见[Bark 操作说明](docs/bark-notifications.md)。
- **数据库迁移**。本次 Alembic 头为 `20261226_000000_merge_bark_and_pool_share_heads`，合并了上游 pool share 和已部署的 Bark 迁移。保留两条历史链。升级前备份数据库和加密密钥，在隔离副本验证升级后只有一个迁移头。降级跨过 Bark 字段迁移会删除已保存的通知地址。

## WebSocket 断流和续接 502

本次合入的上游已经包含 [#2709](https://github.com/Soju06/codex-lb/pull/2709) 和 [#2486](https://github.com/Soju06/codex-lb/pull/2486)。前者为原生 WebSocket 提供有界缓冲，后者允许已确认归属的续接请求在原账户暂时退避时继续使用该账户。

本地新增的 HTTP 桥接回归覆盖两条路径。`/v1/responses` 使用显式的 `previous_response_id`，`/backend-api/codex/responses` 使用原生轮次状态。缺少安全重放所需的输入证据时，续接应留在原账户。无关的新请求仍可选择健康账户。

如果再次出现 502，先核对断流时间、接收失败阶段和账户退避状态，再核对续接请求是否保留原账户归属。此前的对照实验复现了 `consumer_backpressure`，但历史日志缺少失败阶段，无法将每次断流都归因于它。排查记录中请隐去令牌、请求正文、轮次状态值和 Bark 地址。

## 本次本地验证

在 `f1a0a4661` 上，后端 97 项、前端 38 项通过。后端使用临时 SQLite。前端使用 Node.js 24.22.1 运行 Vitest，直接用 Bun 启动时 jsdom 初始化失败。以下命令在仓库根目录运行，需要先安装项目依赖并让 Node.js 24 位于 PATH 中。

```sh
(
  set -eu
  check_dir=$(mktemp -d)
  export CODEX_LB_TEST_DATABASE_URL="sqlite+aiosqlite:///$check_dir/tests.db"
  export CODEX_LB_DATABASE_URL="$CODEX_LB_TEST_DATABASE_URL"
  .venv/bin/python -m pytest -q \
    tests/unit/test_pool_notifications.py \
    tests/integration/test_bark_notifications.py \
    tests/integration/test_api_keys_api.py::test_api_key_list_seven_day_window \
    tests/integration/test_dashboard_permission_gates.py \
    tests/integration/test_http_responses_bridge.py::test_responses_http_bridge_routes_backed_off_hard_continuity_owner \
    tests/unit/test_dashboard_access.py tests/unit/test_dashboard_roles.py \
    tests/integration/test_dashboard_route_permission_matrix.py
  export CODEX_LB_TEST_DATABASE_URL="sqlite+aiosqlite:///$check_dir/ws.db"
  export CODEX_LB_DATABASE_URL="$CODEX_LB_TEST_DATABASE_URL"
  .venv/bin/python -m pytest -q \
    tests/integration/test_proxy_websocket_responses.py::test_backend_responses_websocket_native_burst_reaches_completion \
    tests/unit/test_native_egress.py::test_native_websocket_buffered_burst_preserves_frames_and_acknowledgments \
    tests/unit/test_native_egress.py::test_native_websocket_stalled_burst_fails_only_its_socket \
    tests/unit/test_native_websocket_failure_phase.py
  cd frontend
  node node_modules/vitest/vitest.mjs run \
    src/__integration__/guest-restricted-surfaces.test.tsx \
    src/features/apis/components/apis-page.test.tsx \
    src/features/settings/components/bark-settings.test.tsx \
    src/features/settings/components/settings-page.test.tsx
)
```

本次未跑全量 CI、PostgreSQL 迁移演练或真实 Bark 投递，也没有重新部署或重启线上服务。上次部署后的观察结果只适用于当时的运行环境。
