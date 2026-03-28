"""
每日创意项目生成器
Flask 后端 - 展示 + 自动生成随机 Web 创意项目
"""

import os
import json
import uuid
import random
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, jsonify, send_from_directory
import requests

app = Flask(__name__)

PROJECTS_DIR = Path(__file__).parent / "projects"
PROJECTS_DIR.mkdir(exist_ok=True)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o")

# ── 项目模板池 ──────────────────────────────────────
PROJECT_PROMPTS = [
    {
        "name": "万花筒",
        "description": "CSS + Canvas 动态几何万花筒动画，色彩丰富，可交互",
        "category": "🎨 艺术动画"
    },
    {
        "name": "像素画板",
        "description": "8-bit 像素艺术创作工具，支持颜色选择、橡皮擦、导出PNG",
        "category": "🛠️ 工具"
    },
    {
        "name": "音乐可视化",
        "description": "用 Web Audio API 制作音频频谱可视化动画，支持拖入音频文件",
        "category": "🎵 音乐"
    },
    {
        "name": "粒子烟花",
        "description": "Canvas 粒子系统模拟烟花效果，点击屏幕发射烟花",
        "category": "🎨 艺术动画"
    },
    {
        "name": "迷宫生成与求解",
        "description": "DFS 算法生成迷宫 + BFS/A* 求解路径，带动画展示",
        "category": "🧩 算法"
    },
    {
        "name": "俄罗斯方块",
        "description": "经典俄罗斯方块游戏，带计分、等级、下一个预览",
        "category": "🎮 游戏"
    },
    {
        "name": "Mandelbrot 分形",
        "description": "Canvas 绘制 Mandelbrot 集合，支持鼠标缩放和拖拽",
        "category": "🔬 数学"
    },
    {
        "name": "打字特效机",
        "description": "炫酷打字机效果，支持多种字体动画和粒子效果",
        "category": "🎨 艺术动画"
    },
    {
        "name": "随机诗生成器",
        "description": "随机组合诗句模板，生成优美短诗，配动态背景",
        "category": "📝 文字"
    },
    {
        "name": "天气仪表盘",
        "description": "精美天气数据可视化仪表盘，温度计、风向罗盘、湿度表",
        "category": "📊 数据可视化"
    },
    {
        "name": "贪吃蛇",
        "description": "经典贪吃蛇游戏，带特殊食物效果和关卡变化",
        "category": "🎮 游戏"
    },
    {
        "name": "2048",
        "description": "数字合并游戏2048，丝滑动画效果",
        "category": "🎮 游戏"
    },
    {
        "name": "波浪时钟",
        "description": "正弦波动态时钟，时间由流动的波浪组成",
        "category": "🎨 艺术动画"
    },
    {
        "name": "色彩调色板生成器",
        "description": "输入颜色自动生成配色方案，支持互补色、类似色、三角色",
        "category": "🛠️ 工具"
    },
    {
        "name": "生命游戏",
        "description": "Conway's Game of Life，支持画笔绘制初始状态，自动演化",
        "category": "🧬 模拟"
    }
]


def generate_project_html(project_info: dict) -> str:
    """调用 AI 生成单个 HTML 创意项目"""
    if not OPENAI_API_KEY:
        return _fallback_html(project_info)

    prompt = f"""你是一位顶级前端开发专家。请为以下项目生成一个完整的单文件 HTML：

项目名称：{project_info['name']}
项目描述：{project_info['description']}
分类：{project_info['category']}

要求：
1. 完整的单个 HTML 文件，包含所有 CSS 和 JS
2. 视觉效果精美，使用渐变色和动画
3. 交互友好，适配桌面和移动端
4. 代码中包含适当的中文注释
5. 页面标题为项目名称
6. 不需要任何外部依赖，纯原生 HTML/CSS/JS
7. 页面底部显示 "🦉 每日创意项目 · {project_info['name']}"

请直接输出完整的 HTML 代码，不要包含任何解释文字。"""

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": OPENAI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8,
        "max_tokens": 8000
    }
    try:
        resp = requests.post(
            f"{OPENAI_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=120
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        # 提取 HTML
        if "```html" in content:
            content = content.split("```html")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        return content.strip()
    except Exception as e:
        print(f"AI 生成失败: {e}")
        return _fallback_html(project_info)


def _fallback_html(project_info: dict) -> str:
    """备用简单页面（无 API 时）"""
    name = project_info["name"]
    desc = project_info["description"]
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name}</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
    min-height:100vh; display:flex; flex-direction:column;
    align-items:center; justify-content:center;
    background:linear-gradient(135deg,#1a1a2e,#16213e,#0f3460);
    color:#fff; font-family:sans-serif;
}}
h1 {{ font-size:2.5rem; margin-bottom:16px; }}
p {{ color:#aaa; max-width:400px; text-align:center; line-height:1.6; }}
.footer {{ position:fixed; bottom:16px; color:#555; font-size:13px; }}
</style>
</head>
<body>
<h1>🦉 {name}</h1>
<p>{desc}</p>
<p class="footer">🦉 每日创意项目 · {name}</p>
</body>
</html>"""


@app.route("/")
def index():
    projects = load_projects()
    return render_template("index.html", projects=projects)


@app.route("/api/projects")
def list_projects():
    return jsonify(load_projects())


@app.route("/api/generate", methods=["POST"])
def generate():
    info = random.choice(PROJECT_PROMPTS)
    html = generate_project_html(info)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{ts}_{info['name']}.html"
    (PROJECTS_DIR / filename).write_text(html, encoding="utf-8")

    meta = {
        "name": info["name"],
        "description": info["description"],
        "category": info["category"],
        "file": filename,
        "created": datetime.now().isoformat()
    }
    # 追加元数据
    meta_file = PROJECTS_DIR / "index.json"
    records = []
    if meta_file.exists():
        records = json.loads(meta_file.read_text())
    records.insert(0, meta)
    meta_file.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    return jsonify({"status": "ok", "project": meta})


@app.route("/projects/<path:filename>")
def serve_project(filename):
    return send_from_directory(PROJECTS_DIR, filename)


def load_projects():
    meta_file = PROJECTS_DIR / "index.json"
    if meta_file.exists():
        return json.loads(meta_file.read_text())
    return []


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"🦉 每日创意项目 启动中...")
    print(f"📍 http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
