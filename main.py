import random
from openai import OpenAI

API_KEY = "YOUR_API_KEY"
BASE_URL = "YOUR_BASE_URL"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

VOCABULARY = {
    "abandon": "放弃",
    "abstract": "抽象的",
    "academy": "学院",
    "accomplish": "完成",
    "achievement": "成就",
    "adequate": "足够的",
    "adjust": "调整",
    "administration": "管理",
    "advocate": "提倡",
    "affect": "影响",
    "aggregate": "总数",
    "allocate": "分配",
    "alter": "改变",
    "alternative": "替代的",
    "ambiguous": "模糊的",
    "amend": "修改",
    "analogous": "类似的",
    "annual": "每年的",
    "anticipate": "预期",
    "apparent": "明显的"
}


def print_divider():
    print("=" * 50)


def print_header(title):
    print()
    print_divider()
    print(f"  {title}")
    print_divider()


def grammar_correction_mode():
    print_header("语法纠错模式")
    print("请输入一句英文进行语法检查（输入 'q' 返回菜单）")
    print()

    while True:
        user_input = input("请输入英文: ").strip()
        if user_input.lower() == 'q':
            break

        if not user_input:
            print("请输入有效的英文句子")
            continue

        print("\n正在分析，请稍候...\n")

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的英语语法教师。请分析用户输入的英文句子，指出其中的时态和语法错误，并给出详细的中文解释。请按以下格式回答：\n\n【原文】\n{用户输入的句子}\n\n【错误分析】\n- 错误点1：...（解释）\n- 错误点2：...（解释）\n\n【正确表达】\n{正确的英文句子}\n\n【详细解释】\n{详细的中文语法解释}"
                    },
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
                temperature=0.7
            )
            result = response.choices[0].message.content
            print(result)
            print()

        except Exception as e:
            print(f"错误: {e}")
            print("请检查网络连接或 API 配置")
            print()


def vocabulary_test_mode():
    print_header("词汇测试模式")
    print("根据中文释义拼写英文单词（输入 'q' 返回菜单）")
    print()

    words = list(VOCABULARY.items())
    random.shuffle(words)

    correct = 0
    total = 0

    for english, chinese in words:
        total += 1
        print(f"第 {total} 题: {chinese}")
        user_answer = input("请拼写英文: ").strip().lower()

        if user_answer == 'q':
            break

        if user_answer == english.lower():
            print("✓ 正确!")
            correct += 1
        else:
            print(f"✗ 错误! 正确答案是: {english}")
        print()

    if total > 0:
        accuracy = (correct / total) * 100
        print_divider()
        print(f"  本轮正确率: {correct}/{total} ({accuracy:.1f}%)")
        print_divider()
    print()


def main():
    while True:
        print_header("AI 英语学习辅助 Agent")
        print("  1. 语法纠错模式")
        print("  2. 词汇测试模式")
        print("  3. 退出")
        print()
        choice = input("请选择功能 (1-3): ").strip()

        if choice == '1':
            grammar_correction_mode()
        elif choice == '2':
            vocabulary_test_mode()
        elif choice == '3':
            print_header("感谢使用，再见!")
            break
        else:
            print("\n无效选择，请输入 1、2 或 3\n")


if __name__ == "__main__":
    main()
