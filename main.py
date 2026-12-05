#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 学习通自动答题 APP（完善版）
# 功能：配置编辑、题库管理、OCR录入、自动作答、日志查看、抓包引导
# 防封号：随机延时 + 未命中不提交 + 每轮休眠 + 可配置限速

import time
import random
import json
import os
import sys
import re
import requests
from PIL import Image
import pytesseract

BASE_DIR = "/root/workspace"
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
BANK_PATH = os.path.join(BASE_DIR, "answer_bank.json")
LOG_PATH = os.path.join(BASE_DIR, "answer.log")

DEFAULT_CONFIG = {
    "BASE_URL": "https://[TARGET]",
    "QUESTION_ENDPOINT": "[QUESTION_ENDPOINT]",
    "ANSWER_ENDPOINT": "[ANSWER_ENDPOINT]",
    "TOKEN": "[TOKEN]",
    "USER_AGENT": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36",
    "DELAY_MIN": 3,
    "DELAY_MAX": 8,
    "ROUND_SLEEP_MIN": 10,
    "ROUND_SLEEP_MAX": 30,
    "OCR_ENABLED": True,
    "OCR_LANG": "chi_sim",
    "HEADERS_EXTRA": {}
}

# ===================== 基础工具 =====================

def load_config():
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    # 合并默认值，保证新增字段存在
    merged = DEFAULT_CONFIG.copy()
    merged.update(cfg)
    return merged

def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def load_bank():
    if not os.path.exists(BANK_PATH):
        return {}
    with open(BANK_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_bank(bank):
    with open(BANK_PATH, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)

def log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def pause():
    input("按回车继续...")

# ===================== 配置编辑 =====================

def edit_config(cfg):
    while True:
        print("\n--- 配置编辑 ---")
        for k, v in cfg.items():
            print(f"{k} = {v}")
        print("输入要修改的字段名，或 q 返回：")
        key = input("> ").strip()
        if key.lower() == "q":
            return cfg
        if key in cfg:
            val = input(f"新值（当前 {cfg[key]}）：").strip()
            # 尝试转换类型
            if isinstance(cfg[key], bool):
                cfg[key] = val.lower() in ("1", "true", "yes", "y")
            elif isinstance(cfg[key], int):
                try:
                    cfg[key] = int(val)
                except:
                    print("需要整数，保持原值。")
            elif isinstance(cfg[key], dict):
                print("这是字典字段，请直接编辑 config.json。")
            else:
                cfg[key] = val
            save_config(cfg)
            log(f"[配置修改] {key} -> {cfg[key]}")
        else:
            print("字段不存在。")

# ===================== 题库管理 =====================

def manage_bank(bank):
    while True:
        print(f"\n--- 题库管理（共 {len(bank)} 条）---")
        print("1. 查看前 10 条")
        print("2. 搜索题目")
        print("3. 手动添加")
        print("4. 删除指定题目")
        print("5. 从文件导入（JSON）")
        print("6. 导出题库")
        print("q. 返回")
        c = input("> ").strip()
        if c == "1":
            for i, (q, a) in enumerate(list(bank.items())[:10]):
                print(f"{i+1}. {q[:40]}... -> {a}")
            pause()
        elif c == "2":
            kw = input("关键词：").strip()
            found = [(q, a) for q, a in bank.items() if kw in q]
            for q, a in found[:20]:
                print(f"{q[:50]}... -> {a}")
            if not found:
                print("未找到。")
            pause()
        elif c == "3":
            q = input("题目：").strip()
            a = input("答案：").strip()
            if q and a:
                bank[q] = a
                save_bank(bank)
                log(f"[题库添加] {q[:30]}... -> {a}")
            pause()
        elif c == "4":
            kw = input("要删除的题目关键词：").strip()
            to_del = [q for q in bank if kw in q]
            for q in to_del:
                del bank[q]
            save_bank(bank)
            log(f"[题库删除] 匹配 {len(to_del)} 条")
            pause()
        elif c == "5":
            path = input("JSON 文件路径：").strip()
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                bank.update(data)
                save_bank(bank)
                log(f"[题库导入] {len(data)} 条")
            else:
                print("文件不存在。")
            pause()
        elif c == "6":
            path = input("导出路径：").strip()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(bank, f, ensure_ascii=False, indent=2)
            log(f"[题库导出] -> {path}")
            pause()
        elif c.lower() == "q":
            return bank

# ===================== OCR 录入 =====================

def ocr_image(image_path, lang="chi_sim"):
    try:
        img = Image.open(image_path)
        return pytesseract.image_to_string(img, lang=lang).strip()
    except Exception as e:
        log(f"[OCR失败] {e}")
        return ""

def ocr_entry(bank, cfg):
    path = input("截图路径：").strip()
    if not os.path.exists(path):
        print("文件不存在。")
        pause()
        return bank
    text = ocr_image(path, cfg.get("OCR_LANG", "chi_sim"))
    print(f"识别结果：\n{text}")
    ans = input("答案（留空跳过）：").strip()
    if ans:
        bank[text] = ans
        save_bank(bank)
        log(f"[OCR录入] {text[:30]}... -> {ans}")
    pause()
    return bank

# ===================== 匹配与提交 =====================

def match_answer(question_text, bank):
    if not question_text:
        return None
    if question_text in bank:
        return bank[question_text]
    # 去空格后精确匹配
    norm = re.sub(r"\s+", "", question_text)
    for q, a in bank.items():
        if re.sub(r"\s+", "", q) == norm:
            return a
    # 包含匹配
    for q, a in bank.items():
        if q and q in question_text:
            return a
    return None

def build_headers(cfg):
    h = {
        "Authorization": f"Bearer {cfg.get('TOKEN','')}",
        "Content-Type": "application/json",
        "User-Agent": cfg.get("USER_AGENT", ""),
    }
    extra = cfg.get("HEADERS_EXTRA", {})
    if isinstance(extra, dict):
        h.update(extra)
    return h

def fetch_questions(cfg):
    """占位：抓题接口。请按抓包结果实现。"""
    url = cfg.get("BASE_URL", "") + cfg.get("QUESTION_ENDPOINT", "")
    headers = build_headers(cfg)
    # 示例（取消注释并修改解析）：
    # r = requests.get(url, headers=headers, timeout=10)
    # data = r.json()
    # return data.get("questions", [])
    return []

def submit_answer(cfg, question_id, answer):
    delay = random.uniform(cfg.get("DELAY_MIN", 3), cfg.get("DELAY_MAX", 8))
    time.sleep(delay)
    url = cfg.get("BASE_URL", "") + cfg.get("ANSWER_ENDPOINT", "")
    headers = build_headers(cfg)
    # 示例（取消注释并修改字段名）：
    # payload = {"questionId": question_id, "answer": answer}
    # r = requests.post(url, headers=headers, json=payload, timeout=10)
    # return r.status_code == 200
    log(f"[模拟提交] id={question_id}, ans={answer}, 延时{delay:.1f}s")
    return True

# ===================== 自动作答循环 =====================

def auto_run(cfg, bank):
    log("自动作答启动。Ctrl+C 停止。")
    try:
        while True:
            questions = fetch_questions(cfg)
            for q in questions:
                qid = q.get("id")
                text = q.get("text", "")
                img_path = q.get("image_path")
                if cfg.get("OCR_ENABLED") and img_path and os.path.exists(img_path):
                    text = ocr_image(img_path, cfg.get("OCR_LANG", "chi_sim"))
                ans = match_answer(text, bank)
                if ans:
                    if submit_answer(cfg, qid, ans):
                        log(f"[已作答] {qid}: {ans}")
                    else:
                        log(f"[提交失败] {qid}")
                else:
                    log(f"[未命中] {qid}: {text[:40]}... 需人工。")
            t = random.uniform(cfg.get("ROUND_SLEEP_MIN",10), cfg.get("ROUND_SLEEP_MAX",30))
            time.sleep(t)
    except KeyboardInterrupt:
        log("自动作答停止。")

# ===================== 日志与抓包引导 =====================

def show_log():
    if not os.path.exists(LOG_PATH):
        print("暂无日志。")
    else:
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
        for l in lines[-30:]:
            print(l.rstrip())
    pause()

def capture_guide():
    print("""
--- 抓包引导 ---
1. 手机安装 HttpCanary / Charles / Fiddler。
2. 开启抓包，打开学习通进入答题页面。
3. 过滤关键词：question / answer / exam / paper / task / submit / tiku / mooc / chaoxing / xuexi / work / test
4. 导出抓包为 txt，传到本机。
5. 运行：python3 capture_analyzer.py <抓包文件.txt>
6. 把输出里的域名填到 config.json 的 BASE_URL，路径填到 QUESTION_ENDPOINT / ANSWER_ENDPOINT。
7. 在请求头里找 Authorization 或 Cookie，填到 TOKEN。
""")
    pause()

# ===================== 主菜单 =====================

def main():
    cfg = load_config()
    bank = load_bank()
    log("APP 启动。")
    while True:
        print("\n=== 学习通自动答题 APP ===")
        print("1. 自动作答")
        print("2. 题库管理")
        print("3. OCR 录入")
        print("4. 配置编辑")
        print("5. 查看日志")
        print("6. 抓包引导")
        print("7. 退出")
        c = input("> ").strip()
        if c == "1":
            auto_run(cfg, bank)
        elif c == "2":
            bank = manage_bank(bank)
        elif c == "3":
            bank = ocr_entry(bank, cfg)
        elif c == "4":
            cfg = edit_config(cfg)
        elif c == "5":
            show_log()
        elif c == "6":
            capture_guide()
        elif c == "7":
            log("退出。")
            break
        else:
            print("无效选项。")

if __name__ == "__main__":
    main()