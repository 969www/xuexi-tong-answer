## 本地文件结构
```
xuexi_tong_answer/
├── .github/workflows/build.yml   # GitHub Actions 构建配置
├── buildozer.spec                # buildozer 配置
├── main.py                       # 主程序入口（终端菜单版）
├── config.json                   # 配置文件模板
├── .gitignore
└── run_termux.py                 # Termux 直接运行版（功能全、无需APK）
```

---

## 两种使用方式

### 方式 A：APK 安装（需 GitHub Actions 构建）
- 适合想要桌面图标、后台运行的用户
- 需要抓包填配置、OCR建库

### 方式 B：Termux 直接运行（推荐、即用）
```bash
# Termux 里执行
pkg install python tesseract python-pip -y
pip install requests pillow pytesseract
cd /sdcard/Download/DSH-Go/
python3 run_termux.py
```
- 功能完全一样：自动作答、题库管理、OCR录入、配置编辑、日志、抓包引导
- 无需打包、无需签名、启动快、更隐蔽

---

## 配置说明
首次运行生成 `config.json`，需填入抓包得到的：
- `BASE_URL`：API 域名（如 `https://api.xxx.com`）
- `QUESTION_ENDPOINT`：获取题目接口路径
- `ANSWER_ENDPOINT`：提交答案接口路径
- `TOKEN`：Authorization Bearer token 或 Cookie

抓包方法见菜单 `6. 抓包引导`。

---

## 注意事项
- 仅供个人学习研究使用，请遵守平台规则
- 题库需自行积累（OCR 录入或导入）
- 建议适当调大延时参数降低风险