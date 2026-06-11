# tools

本目录存放项目辅助脚本，而不是核心交付物。

## 子目录

- `qa/`：数据核对、页面巡检、截图分析、临时测试页面
- `screenshots/`：整页截图、图表裁剪、浏览器启动辅助脚本

## 使用约定

- 这些脚本默认以 `work4/` 为项目根目录，通过相对路径访问 `visualization/` 和 `data-cleaning/`。
- 运行页面类脚本前，请先在 `visualization/` 目录启动本地 HTTP 服务：
  `python -m http.server 8765`
- 如需改端口，可通过环境变量 `VIS_BASE_URL` 指定页面地址。

## 注意

- `visualization/screenshots/` 下的截图是生成产物，可能滞后于当前代码版本。
- 课程最终提交时，可以保留本目录作为审查与复现辅助，但不应把其中的测试脚本当作作业主体内容。
