from flask import Flask, render_template, request
import json
import re

app = Flask(__name__)

# 读取 skill.json
with open("skill.json", "r", encoding="utf-8") as f:
    job_data = json.load(f)

# 清洗技能文本函数
def clean_skill(s):
    s = s.lower().strip()
    s = re.sub(r"[^\w\s]", "", s)  # 去标点
    s = re.sub(r"\s+", " ", s)     # 多空格变1个空格
    return s

# 给每个职务的技能加 clean_skills 字段
for job in job_data:
    job['clean_skills'] = [clean_skill(s) for s in job['skills']]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        raw_input = request.form.get("skills", "")
        # 按逗号 / 换行 / 空格切分
        raw_skills = re.split(r"[,\n\r， ]+", raw_input.strip())
        user_skills = set([clean_skill(s) for s in raw_skills if s.strip()])

        results = []
        for job in job_data:
            job_name = job["category"]
            skills = job["clean_skills"]
            matched = [s for s in skills if s in user_skills]
            missing = [s for s in skills if s not in user_skills]
            score = len(matched) / len(skills) if skills else 0

            results.append((score, job_name, matched, missing))

        # 按匹配分数降序排序
        results.sort(reverse=True, key=lambda x: x[0])

        # 拼接 HTML 输出
        result_html = "<h2>技能匹配分析结果：</h2>"
        # 过滤掉匹配分数太低的职务
        for score, job_name, matched, missing in results:
            if score < 0.2:
                continue  # 不显示
            elif score < 0.4:
                result_html += f"<p><b>{job_name}：</b> 匹配分数: {score:.2f}（大部分技能缺失，建议完善技能）<br>"
                if matched:
                    result_html += f"匹配技能: {', '.join(matched)}<br>"
                if missing:
                    result_html += f"缺失技能: {', '.join(missing)}</p>"
            else:
                result_html += f"<p><b>{job_name}：</b> 匹配分数: {score:.2f}（该职务比较符合）<br>"
                if matched:
                    result_html += f"匹配技能: {', '.join(matched)}<br>"
                if missing:
                    result_html += f"建议补充技能: {', '.join(missing)}</p>"

        if not user_skills:
            result_html = "<p style='color:red;'>⚠️ 没有输入任何技能，请重新输入。</p>"

        return render_template("result.html", result=result_html)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5001)