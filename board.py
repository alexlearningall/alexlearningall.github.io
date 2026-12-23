"""Anonymized AI career board: validated publication and fair daily rotation."""
from __future__ import annotations
import argparse, json, os, re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CST = timezone(timedelta(hours=8))
LIMIT = 4
STATUSES = {"draft", "open", "paused", "closed"}
CATEGORIES = ("LLM", "VLM", "Video / World Models", "Agents", "Embodied AI", "AI Infra", "Data & AI Trust")
FIELDS = {"id", "title", "category", "base", "focus", "priority", "pinned", "status", "published", "expires"}

def today(): return datetime.now(CST).date()
def parse_date(s): return date.fromisoformat(s)
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def dump(path, obj): path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def validate(jobs):
    if not isinstance(jobs, list): raise ValueError("jobs.json must contain a list")
    ids = set()
    for j in jobs:
        if set(j) != FIELDS: raise ValueError(f"Unexpected or missing job fields: {j.get('id')}")
        if not re.fullmatch(r"AI-[0-9]{3}", j["id"]) or j["id"] in ids:
            raise ValueError("ID must be unique and in AI-001 format")
        ids.add(j["id"])
        for key in ("title","base","focus"):
            if not isinstance(j[key],str) or not j[key].strip() or len(j[key]) > 240 or "\n" in j[key]:
                raise ValueError(f"Invalid {key} in {j['id']}")
        if j["category"] not in CATEGORIES or j["status"] not in STATUSES:
            raise ValueError("Invalid category or status")
        if type(j["priority"]) is not int or j["priority"] not in range(1,4) or type(j["pinned"]) is not bool:
            raise ValueError("Priority must be 1–3; pinned must be Boolean")
        if parse_date(j["expires"]) < parse_date(j["published"]):
            raise ValueError("Expiry must not precede publication date")
    return jobs

def active(jobs, day):
    return [j for j in jobs if j["status"] == "open" and parse_date(j["published"]) <= day <= parse_date(j["expires"])]

def select(jobs, state, day):
    """Pinned roles first; other roles rotate by least recently featured, priority as tie-breaker."""
    day_s = day.isoformat()
    if state.get("day", "") > day_s:
        raise ValueError("Cannot regenerate an earlier day over newer rotation history; use a preview copy")
    valid = {j["id"]: j for j in active(jobs, day)}
    rank = lambda j: (-j["priority"], j["id"])
    selected = [j["id"] for j in sorted(valid.values(), key=rank) if j["pinned"]][:LIMIT]
    if state.get("day") == day_s:
        for id in state.get("featured", []):
            if id in valid and id not in selected and len(selected) < LIMIT:
                selected.append(id)
    history = dict(state.get("last_featured", {}))
    remaining = sorted((j for j in valid.values() if j["id"] not in selected),
                       key=lambda j: (history.get(j["id"], ""), -j["priority"], j["id"]))
    selected += [j["id"] for j in remaining[:LIMIT-len(selected)]]
    for id in selected: history[id] = day_s
    return [valid[id] for id in selected], {"day":day_s, "featured":selected, "last_featured":dict(sorted(history.items()))}

def safe(s):
    # Markdown table-safe plain text, including HTML-sensitive input.
    return (str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            .replace("|","&#124;").replace("[","&#91;").replace("]","&#93;")
            .replace("*","&#42;").replace("_","&#95;").replace("~","&#126;")
            .replace("`","&#96;").replace("\\","&#92;"))

def localized(value, lang, translations):
    """Key translations by exact source text so a changed job never shows a stale translation."""
    entry = translations.get(value, {})
    return entry.get(lang, value) if isinstance(entry, dict) else value

ZH_CATEGORIES = dict(zip(CATEGORIES, ("大语言模型", "视觉语言模型", "视频生成 / 世界模型", "智能体", "具身智能", "AI 基础设施", "数据科学与 AI 安全治理")))

def table(rows, lang="en", translations=None):
    translations = translations or {}
    zh = lang == "zh"
    if not rows: return ["_暂无符合条件的岗位。_" if zh else "_No matching listings._", ""]
    lines = ["| 岗位 | 地点 | 技术方向 |" if zh else "| Role | Base | Technical focus |", "| :-- | :-- | :-- |"]
    for j in rows:
        lines.append("| "+" | ".join(safe(localized(j[k],lang,translations)) for k in ("title","base","focus"))+" |")
    return lines+[""]

def render(jobs, state, day, lang="en", translations=None):
    jobs=validate(jobs)
    translations=translations or {}
    zh=lang=="zh"
    f, next_state=select(jobs,state,day)
    a=active(jobs,day)
    ordered=sorted(a,key=lambda j:(-j["priority"],j["id"]))
    urgent=[j for j in ordered if j["pinned"] or j["priority"] == 3]
    new=sorted((j for j in a if 0 <= (day-parse_date(j["published"])).days < 7),
               key=lambda j:(j["published"],j["id"]),reverse=True)
    t=lambda rows: table(rows,lang,translations)
    lines=[
        '<p align="center"><a href="README.md">English</a> &nbsp;|&nbsp; <strong>简体中文</strong></p>' if zh else '<p align="center"><strong>English</strong> &nbsp;|&nbsp; <a href="README.zh-CN.md">简体中文</a></p>',
        "",
        '<h1 align="center">精选 AI 招聘机会</h1>' if zh else '<h1 align="center">AI Career Opportunities</h1>',
        '<p align="center"><strong>面向研究、工程及技术管理人才的精选机会</strong></p>' if zh else '<p align="center"><strong>Selected opportunities for researchers, engineers &amp; technical leaders</strong></p>',
        '<p align="center">中国 · 新加坡 · 全球</p>' if zh else '<p align="center">China · Singapore · International</p>',
        '<p align="center"><a href="https://github.com/alexlearningall/alexlearningall/blob/main/README.zh-CN.md">Alex Lee</a> &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/alex-li-b3b848198/">LinkedIn</a> &nbsp;·&nbsp; <a href="mailto:alexlrr@outlook.com">邮箱</a> &nbsp;·&nbsp; 微信：<code>alex521821</code></p>' if zh else '<p align="center"><a href="https://github.com/alexlearningall">Alex Lee</a> &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/alex-li-b3b848198/">LinkedIn</a> &nbsp;·&nbsp; <a href="mailto:alexlrr@outlook.com">Email</a> &nbsp;·&nbsp; WeChat: <code>alex521821</code></p>',
        "", "---", "",
        f"**展示日期：{day.isoformat()} (UTC+8)** · **{len(a)}** 个岗位 · **{len(f)}** 个精选" if zh else f"**Updated: {day.isoformat()} (UTC+8)** · **{len(a)}** listings · **{len(f)}** featured",
        "", "以下为匿名招聘机会，具体招聘状态、职级、职责范围和客户信息以私下沟通为准。本页非企业官方招聘页面。" if zh else "An anonymized list of recruiting opportunities. Current availability, seniority, scope and client details are confirmed privately. This is not an official company careers page.",
        "", "## 🔥 重点岗位" if zh else "## 🔥 Priority", "", *t(urgent),
        "## ⭐ 每日精选" if zh else "## ⭐ Featured", "",
        "固定重点岗位优先，其余每日轮转。" if zh else "Priority placements stay pinned; other listings rotate daily.", "", *t(f),
        "## 🆕 近 7 天新增" if zh else "## 🆕 New in the last 7 days", "",
        "指近七天新增到本看板的岗位，不代表企业刚刚开放招聘。" if zh else "Newly added to this board in the last seven days, not necessarily newly opened roles.", "", *t(new),
        "## 📋 全部岗位" if zh else "## 📋 All Opportunities", ""]
    for category in CATEGORIES:
        rows=[j for j in ordered if j["category"]==category]
        if rows: lines += [f"### {ZH_CATEGORIES[category] if zh else category}","",*t(rows)]
    if not a: lines += ["_暂无公开岗位。_" if zh else "_No listings pending private confirmation._",""]
    lines += ["---", "", "## 如何交流" if zh else "## How to connect", "",
              "1. 私信告知感兴趣的职位名称或技术方向。" if zh else "1. Send a private message with the role title or your preferred technical direction.",
              "2. 分享意向城市及希望负责的研究或工程方向。" if zh else "2. Include your target location and the kind of research or engineering work you hope to own.",
              "3. 欢迎提供简历、个人主页或 GitHub 链接，初次交流并非必须。" if zh else "3. A résumé, professional homepage or GitHub link is welcome, but optional for an initial conversation.",
              "", "[LinkedIn](https://www.linkedin.com/in/alex-li-b3b848198/) · [邮件联系](mailto:alexlrr@outlook.com) · 微信：`alex521821`" if zh else "[LinkedIn](https://www.linkedin.com/in/alex-li-b3b848198/) · [Email Alex](mailto:alexlrr@outlook.com) · WeChat: `alex521821`",
              "", "**隐私保护：** 请勿在公开 Issue 中发布简历、个人联系方式或保密信息。具体客户、详细 JD 及招聘安排均通过私下沟通确认。" if zh else "**Privacy:** Do not post résumés, personal contact details or confidential information in public issues. Client names, detailed job descriptions and hiring arrangements are discussed privately.",
              "", "即使暂时不在求职窗口期，也欢迎交流与建立长期联系。" if zh else "If you are not actively exploring a move, you are still welcome to connect.", ""]
    return "\n".join(lines),next_state

def refresh(root, day):
    jobs=load(root/"jobs.json")
    state=load(root/"rotation.json") if (root/"rotation.json").exists() else {}
    translations=load(root/"translations.json") if (root/"translations.json").exists() else {}
    readme,next_state=render(jobs,state,day,"en",translations)
    chinese,cn_state=render(jobs,state,day,"zh",translations)
    if cn_state != next_state: raise ValueError("Language versions must share one rotation")
    dump(root/"rotation.json",next_state)
    (root/"README.md").write_text(readme,encoding="utf-8")
    (root/"README.zh-CN.md").write_text(chinese,encoding="utf-8")
    return next_state

def manage(jobs, op, id, new=None, day=None):
    """Create or modify a test job; status-only operations preserve initial publication date."""
    validate(jobs)
    day=day or today()
    rows=[dict(j) for j in jobs]
    current=next((j for j in rows if j["id"]==id),None)
    if op=="publish_new":
        if current is not None: raise ValueError("ID already exists")
        rows.append({"id":id,**new,"status":"open","published":day.isoformat()})
    elif op in {"publish","pause","resume","close"}:
        if current is None: raise ValueError("Job not found")
        target={"publish":"open","pause":"paused","resume":"open","close":"closed"}[op]
        allowed={"publish":{"draft"},"pause":{"open"},"resume":{"paused"},"close":{"open","paused","draft"}}[op]
        if current["status"] not in allowed: raise ValueError(f"Cannot {op} {current['status']} job")
        if op=="publish":
            current["published"]=day.isoformat()
        if target=="open" and parse_date(current["expires"]) < day: raise ValueError("Job has expired; edit expiry first")
        current["status"]=target
    else: raise ValueError("Unsupported operation")
    return validate(rows)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--date",help="ISO date; for local preview/test only")
    parser.add_argument("--manage-env",action="store_true",help="Read manual workflow inputs from environment")
    args=parser.parse_args(); day=parse_date(args.date) if args.date else today()
    if args.manage_env and os.environ.get("JOB_OPERATION","refresh") != "refresh":
        op=os.environ["JOB_OPERATION"]
        new=None
        if op=="publish_new":
            new={"title":os.environ.get("JOB_TITLE",""),"base":os.environ.get("JOB_BASE",""),
                 "category":os.environ.get("JOB_CATEGORY",""),"focus":os.environ.get("JOB_FOCUS",""),
                 "priority":int(os.environ.get("JOB_PRIORITY","2")),
                 "pinned":os.environ.get("JOB_PINNED","false").lower()=="true",
                 "expires":os.environ.get("JOB_EXPIRES","")}
        rows=manage(load(args.root/"jobs.json"),op,os.environ.get("JOB_ID",""),new,day)
        dump(args.root/"jobs.json",rows)
    print(json.dumps(refresh(args.root,day),ensure_ascii=False))

if __name__=="__main__": main()
