import os
import random
import markdown
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from vocabulary import VOCAB_CATEGORIES, ALL_VOCABULARY

app = Flask(__name__)

API_KEY = os.getenv("AI_TUTOR_API_KEY", "YOUR_API_KEY")
BASE_URL = os.getenv("AI_TUTOR_BASE_URL", "YOUR_BASE_URL")
MODEL_NAME = os.getenv("AI_TUTOR_MODEL", "gpt-3.5-turbo")

client = None


def get_client():
    global client
    if client is None and API_KEY != "YOUR_API_KEY":
        client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    return client


@app.route("/")
def index():
    stats = {
        "total": len(ALL_VOCABULARY),
        "cet4": len(VOCAB_CATEGORIES["cet4"]["words"]),
        "cet6": len(VOCAB_CATEGORIES["cet6"]["words"]),
        "graduate": len(VOCAB_CATEGORIES["graduate"]["words"]),
        "api_ready": API_KEY != "YOUR_API_KEY",
        "model": MODEL_NAME,
    }
    return render_template("index.html", stats=stats)


@app.route("/grammar")
def grammar_page():
    return render_template("grammar.html", api_ready=API_KEY != "YOUR_API_KEY", model=MODEL_NAME)


@app.route("/api/grammar", methods=["POST"])
def grammar_check():
    c = get_client()
    if c is None:
        return jsonify({"error": "API Key 未配置，请设置环境变量 AI_TUTOR_API_KEY"}), 503

    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "请输入英文句子"}), 400

    try:
        response = c.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一位专业的英语语法教师。请分析用户输入的英文句子，"
                        "指出其中的时态和语法错误，并给出详细的中文解释。\n"
                        "请用 Markdown 格式回答，包含以下部分：\n\n"
                        "## 原文\n{用户输入的句子}\n\n"
                        "## 错误分析\n- 错误点1：...（解释）\n- 错误点2：...（解释）\n\n"
                        "## 正确表达\n{正确的英文句子}\n\n"
                        "## 详细解释\n{详细的中文语法解释}\n\n"
                        "如果句子完全正确，请指出亮点并给予鼓励。"
                    ),
                },
                {"role": "user", "content": text},
            ],
            temperature=0.7,
        )
        result = response.choices[0].message.content
        html_result = markdown.markdown(result, extensions=["extra", "nl2br"])
        return jsonify({"result": html_result, "raw": result})
    except Exception as e:
        return jsonify({"error": f"API 调用失败: {str(e)}"}), 500


@app.route("/vocab")
def vocab_page():
    categories = {}
    for key, val in VOCAB_CATEGORIES.items():
        categories[key] = {"name": val["name"], "count": len(val["words"])}
    return render_template("vocab.html", categories=categories)


@app.route("/api/vocab/generate", methods=["POST"])
def generate_vocab_test():
    data = request.get_json()
    category = data.get("category", "all")
    count = data.get("count", 20)

    cat = VOCAB_CATEGORIES.get(category)
    if not cat:
        return jsonify({"error": "无效的词库分类"}), 400

    words = list(cat["words"].items())
    count = max(1, min(count, len(words)))
    selected = random.sample(words, count)

    questions = []
    for i, (eng, chn) in enumerate(selected):
        wrong_pool = [w for w, _ in selected if w != eng]
        if len(wrong_pool) >= 3:
            distractors = random.sample(wrong_pool, 3)
        else:
            all_keys = [w for w in cat["words"] if w != eng]
            distractors = random.sample(all_keys, min(3, len(all_keys)))

        options = [eng] + distractors
        random.shuffle(options)
        correct_idx = options.index(eng)

        questions.append({
            "id": i,
            "chinese": chn,
            "options": options,
            "correct": correct_idx,
            "answer": eng,
        })

    return jsonify({"questions": questions, "total": count})


@app.route("/api/vocab/check", methods=["POST"])
def check_vocab_answer():
    data = request.get_json()
    selected = data.get("selected")
    correct = data.get("correct")
    return jsonify({
        "correct": selected == correct,
        "selected": selected,
        "correct_answer": correct,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
