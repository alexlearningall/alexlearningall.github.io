# AI Career Opportunities | 发布及维护

**This is a public GitHub repository.** Source files, commit history and GitHub Actions logs can be visible to anyone. Only enter anonymized, already-approved hiring information. Never enter client identities, internal briefs, candidate information, or confidential details. Keep private drafts in the private test repository or your internal recruiting system.

## 管理入口

Actions → **Manage & rotate public career board** → **Run workflow** (main)

- **publish_new**：发布经过确认的匿名岗位。输入未使用过的 AI-001 格式编号、标题、方向、Base、公开技术摘要、优先级 1–3、是否固定展示、复核截止日期 YYYY-MM-DD。
- **pause**：暂停显示；需输入岗位编号。
- **resume**：恢复暂停且未到复核截止日期的岗位。
- **close**：关闭显示。
- **refresh**：重新渲染本日看板。

也可编辑 jobs.json 修改匿名标题、技术方向、Base、优先级、固定展示或复核日期，提交后自动更新 README。首次发布日期不得因轮转而重置。

**注意：** 下架只是停止展示，不是从 Git 历史删除信息。私有草稿不要存放在本仓库。真实客户名、薪酬报价、完整 JD、候选人履历等均应保留在内部系统。

## 每日轮转

- 每日北京时间 / 新加坡时间 09:17 计划执行，实际时间取决于 GitHub Actions 调度。
- 固定重点岗位优先，其余按最久未展示优先，优先级用于同等条件排序。
- 每日四条精选，保留全部有效岗位的分类列表；重复执行同一日不会刷出新岗位。
- 草稿、暂停、关闭、未到发布日期或超出复核期限的岗位不展示。
- 初始岗位设置 30 天复核期限（内部维护期限，不是企业招聘截止日）。复核后更新截止日期；未复核时自动停止展示。
- README.md（英文）和 README.zh-CN.md（中文）由同一程序、同一岗位数据、同一轮转状态生成，不要直接编辑。
- translations.json 只保存已批准匿名 title、base、focus 原文及 en/zh 译文（按原文精确匹配）；更新岗位时同步补充新原文的译文，不添加任何内部信息。没有配对译文的手动新增内容展示原文，避免旧翻译误导。

## 测试

`python3 -m unittest -v` 运行自动测试。test_fixture.json 为明确标注的合成测试样本，不是对外岗位数据。


## GitHub Pages

The public website is built automatically by the Publish and rotate AI career site workflow using only approved anonymous job information. The website is deployed at https://alexlearningall.github.io/ . Do not put identifiable clients, candidate data, unique client requirements, compensation, private links, or secrets anywhere in this public repository or workflow inputs. The private position manager is the control source for internal data. Only publish generic, authorized role summaries.