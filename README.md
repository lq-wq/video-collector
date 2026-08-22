# 🎬 Video Collector - 视频采集系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/Docker-支持-blue)](https://www.docker.com/)

一个功能完整的视频采集系统，支持自定义视频地址管理、定时采集任务和 RESTful API 接口。

## ✨ 功能特性

- **📝 视频地址管理** - 自定义添加、删除、查询视频采集地址
- **⏰ 定时采集** - 通过 GitHub Actions 每天自动执行采集任务
- **🔌 API 接口** - 提供完整的 RESTful API 用于系统集成
- **🐳 Docker 支持** - 一键部署，支持 Docker Compose
- **📊 采集记录** - 自动保存每次采集结果，支持历史查询
- **🏷️ 标签分类** - 支持为视频添加标签进行分类管理

## 🚀 快速开始

### 方式一：本地运行

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/video-collector.git
cd video-collector

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 启动 API 服务
python api/app.py
```

访问 `http://localhost:5000` 查看接口文档

### 方式二：Docker 部署

```bash
# 使用 docker-compose（推荐）
docker-compose up -d

# 或手动构建运行
docker build -t video-collector .
docker run -p 5000:5000 -v $(pwd)/config:/app/config -v $(pwd)/data:/app/data video-collector
```

### 方式三：部署到云服务

#### Render / Railway / Fly.io

1. Fork 本仓库到你的 GitHub 账号
2. 在平台导入仓库
3. 设置环境变量：
   - `FLASK_ENV=production`
   - `PORT=5000`
4. 部署后自动获得公网可访问的 API 地址

#### Vercel (Serverless)

```bash
# 安装 Vercel CLI
npm i -g vercel

# 部署
vercel
```

## 📡 API 接口文档

基础 URL: `http://YOUR_DOMAIN:5000`

### 接口列表

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | API 文档首页 |
| GET | `/api/videos` | 获取所有视频列表 |
| POST | `/api/videos` | 添加新视频 |
| GET | `/api/videos/<id>` | 获取单个视频详情 |
| DELETE | `/api/videos/<id>` | 删除视频 |
| POST | `/api/collect` | 触发采集任务 |
| GET | `/api/results` | 获取最近采集结果 |
| GET | `/api/stats` | 获取统计信息 |

### 使用示例

#### 获取视频列表
```bash
curl http://localhost:5000/api/videos
```

#### 添加新视频
```bash
curl -X POST http://localhost:5000/api/videos \
  -H "Content-Type: application/json" \
  -d '{
    "name": "示例视频",
    "url": "https://example.com/video.mp4",
    "source": "来源网站",
    "tags": ["教程", "示例"]
  }'
```

#### 触发采集
```bash
curl -X POST http://localhost:5000/api/collect
```

#### 查看统计信息
```bash
curl http://localhost:5000/api/stats
```

## ⏰ 定时任务配置

本项目使用 GitHub Actions 实现每天定时采集：

1. **默认时间**: 北京时间每天 09:00 自动执行
2. **手动触发**: 可在 GitHub Actions 页面手动触发
3. **结果保存**: 采集结果自动提交到仓库 `data/` 目录

修改定时时间：
编辑 `.github/workflows/schedule.yml` 中的 cron 表达式：

```yaml
schedule:
  # 格式: 分 时 日 月 周 (UTC 时间)
  # 北京时间 09:00 = UTC 01:00
  - cron: '0 1 * * *'
```

## 📁 项目结构

```
video-collector/
├── api/
│   └── app.py              # Flask API 服务
├── scripts/
│   └── collector.py        # 视频采集脚本
├── config/
│   └── videos.json         # 视频配置文件
├── data/                   # 采集结果存储（自动生成）
├── .github/
│   └── workflows/
│       └── schedule.yml    # GitHub Actions 定时任务
├── templates/              # 前端模板（可选）
├── Dockerfile              # Docker 构建文件
├── docker-compose.yml      # Docker 编排文件
├── requirements.txt        # Python 依赖
├── .gitignore             # Git 忽略规则
└── README.md              # 项目文档
```

## ⚙️ 配置说明

编辑 `config/videos.json` 管理视频地址：

```json
{
  "videos": [
    {
      "id": 1,
      "name": "视频名称",
      "url": "https://example.com/video.mp4",
      "source": "来源网站",
      "enabled": true,
      "added_date": "2026-08-22",
      "tags": ["标签1", "标签2"]
    }
  ],
  "settings": {
    "collection_time": "09:00",
    "timezone": "Asia/Shanghai",
    "max_retries": 3,
    "timeout": 30
  }
}
```

## 🔧 命令行工具

```bash
# 列出所有视频
python scripts/collector.py --list

# 添加视频
python scripts/collector.py --add "视频名称" "https://example.com/video.mp4"

# 删除视频
python scripts/collector.py --remove 1

# 手动执行采集
python scripts/collector.py --collect
```

## 🛠️ 技术栈

- **后端框架**: Flask 3.0+
- **HTTP 客户端**: Requests
- **跨域支持**: Flask-CORS
- **部署容器**: Docker + Gunicorn
- **CI/CD**: GitHub Actions
- **编程语言**: Python 3.11+

## 📋 开发计划

- [x] 基础视频采集功能
- [x] RESTful API 接口
- [x] GitHub Actions 定时任务
- [x] Docker 部署支持
- [ ] Web 管理界面
- [ ] 用户认证系统
- [ ] 采集规则引擎
- [ ] 数据可视化面板
- [ ] 多源适配器（YouTube、Bilibili 等）

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 💬 支持与反馈

- 📧 提交 Issue: [GitHub Issues](https://github.com/YOUR_USERNAME/video-collector/issues)
- 💬 功能建议: 欢迎 PR 和讨论
- 🐛 Bug 报告: 请提供详细复现步骤

---

⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！
