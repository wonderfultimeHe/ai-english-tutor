import os
import sys
import time
import random
import threading
from openai import OpenAI
from colorama import init, Fore, Style, Back

init(autoreset=True)

API_KEY = os.getenv("AI_TUTOR_API_KEY", "YOUR_API_KEY")
BASE_URL = os.getenv("AI_TUTOR_BASE_URL", "YOUR_BASE_URL")
MODEL_NAME = os.getenv("AI_TUTOR_MODEL", "gpt-3.5-turbo")

VOCABULARY = {
    "abandon": "放弃；遗弃",
    "abstract": "抽象的；摘要",
    "academy": "学院；研究院",
    "accomplish": "完成；实现",
    "achievement": "成就；成绩",
    "adequate": "足够的；适当的",
    "adjust": "调整；适应",
    "administration": "管理；行政",
    "advocate": "提倡；拥护",
    "affect": "影响；感动",
    "allocate": "分配；拨出",
    "alter": "改变；修改",
    "alternative": "替代的；可供选择的",
    "ambiguous": "模糊的；含混的",
    "amend": "修改；改进",
    "analogous": "类似的；相似的",
    "annual": "每年的；年度的",
    "anticipate": "预期；期望",
    "apparent": "明显的；表面上的",
    "appropriate": "适当的；合适的",
}

C = Fore
S = Style

DIVIDER_CHAR = "─"
HEADER_CHAR = "═"
BOX_WIDTH = 56


def colorize(text, color):
    return f"{color}{text}{S.RESET_ALL}"


def print_divider(char=DIVIDER_CHAR, color=C.WHITE):
    print(colorize(f"  {char * (BOX_WIDTH - 2)}", color))


def print_double_divider(color=C.CYAN):
    print(colorize(f"  {HEADER_CHAR * (BOX_WIDTH - 2)}", color))


def print_box_line(text, color=C.WHITE, align_left=True):
    visible_len = len(text)
    padding = BOX_WIDTH - 4 - visible_len
    if align_left:
        line = f"  ║ {text}{' ' * max(0, padding - 1)} ║"
    else:
        line = f"  ║{' ' * max(0, padding - 1)} {text} ║"
    print(colorize(line, color))


def print_header(title, color=C.CYAN):
    print()
    print(colorize(f"  ╔{'═' * (BOX_WIDTH - 2)}╗", color))
    print(colorize(f"  ║{' ' * (BOX_WIDTH - 2)}║", color))
    print_box_line(title, color)
    print(colorize(f"  ║{' ' * (BOX_WIDTH - 2)}║", color))
    print(colorize(f"  ╚{'═' * (BOX_WIDTH - 2)}╝", color))
    print()


def print_section_title(title, color=C.YELLOW):
    print()
    print(colorize(f"  ◆ {title}", color))
    print_divider(color=C.WHITE)


def print_success(text):
    print(colorize(f"  ✓ {text}", C.GREEN))


def print_error(text):
    print(colorize(f"  ✗ {text}", C.RED))


def print_info(text):
    print(colorize(f"  ℹ {text}", C.CYAN))


def print_warning(text):
    print(colorize(f"  ⚠ {text}", C.YELLOW))


def print_prompt(text):
    return input(colorize(f"  ▶ {text}", C.WHITE + S.BRIGHT))


def loading_animation(message, duration=None):
    stop_flag = threading.Event()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    def animate():
        i = 0
        while not stop_flag.is_set():
            sys.stdout.write(f"\r  {colorize(frames[i % len(frames)], C.CYAN)} {message}   ")
            sys.stdout.flush()
            time.sleep(0.1)
            i += 1
        sys.stdout.write("\r" + " " * (len(message) + 20) + "\r")
        sys.stdout.flush()

    t = threading.Thread(target=animate, daemon=True)
    t.start()
    return stop_flag


def print_ascii_banner():
    banner = f"""
{C.CYAN}{S.BRIGHT}
   ╔══════════════════════════════════════════════════════════╗
   ║                                                          ║
   ║     █████╗ ██╗    ███████╗███╗   ██╗ ██████╗             ║
   ║    ██╔══██╗██║    ██╔════╝████╗  ██║██╔════╝             ║
   ║    ███████║██║    █████╗  ██╔██╗ ██║██║  ███╗             ║
   ║    ██╔══██║██║    ██╔══╝  ██║╚██╗██║██║   ██║             ║
   ║    ██║  ██║██║    ███████╗██║ ╚████║╚██████╔╝             ║
   ║    ╚═╝  ╚═╝╚═╝    ╚══════╝╚═╝  ╚═══╝ ╚═════╝              ║
   ║                                                          ║
   ║            {C.YELLOW}🤖 AI English Learning Assistant 🤖{C.CYAN}            ║
   ║                                                          ║
   ╚══════════════════════════════════════════════════════════╝
{S.RESET_ALL}"""
    print(banner)


def get_client():
    if API_KEY == "YOUR_API_KEY":
        print_warning("API Key 未配置!")
        print()
        print(colorize("  请通过以下任一方式配置：", C.WHITE))
        print(colorize("    1. 设置环境变量 AI_TUTOR_API_KEY", C.WHITE))
        print(colorize("    2. 设置环境变量 AI_TUTOR_BASE_URL", C.WHITE))
        print(colorize("    3. 直接修改脚本顶部的配置变量", C.WHITE))
        print()
        return None
    return OpenAI(api_key=API_KEY, base_url=BASE_URL)


def grammar_correction_mode():
    print_header("📝 语法纠错模式", C.GREEN)
    print(colorize("  输入一句英文，AI 将分析语法错误并给出中文解释", C.WHITE))
    print(colorize("  输入 'b' 返回主菜单", S.DIM + C.WHITE))
    print()

    client = get_client()
    if not client:
        print_prompt("按回车返回菜单...")
        return

    history = []

    while True:
        user_input = print_prompt(colorize("请输入英文: ", C.WHITE + S.BRIGHT)).strip()
        if user_input.lower() == 'b':
            break

        if not user_input:
            print_warning("内容不能为空，请输入一句英文")
            continue

        stop = loading_animation("AI 正在分析您的句子...")

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "你是一位专业的英语语法教师。请分析用户输入的英文句子，"
                            "指出其中的时态和语法错误，并给出详细的中文解释。\n"
                            "请按以下格式回答（如果句子完全正确，请指出亮点）：\n\n"
                            "【原文】\n{用户输入的句子}\n\n"
                            "【错误分析】\n- 错误点1：...（解释）\n- 错误点2：...（解释）\n\n"
                            "【正确表达】\n{正确的英文句子}\n\n"
                            "【详细解释】\n{详细的中文语法解释}"
                        )
                    },
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
                temperature=0.7,
            )
            stop.set()
            result = response.choices[0].message.content
            history.append({"input": user_input, "result": result})

            print()
            print_section_title("分析结果", C.GREEN)
            for line in result.split('\n'):
                if line.startswith("【") and "】" in line:
                    print(colorize(f"  {line}", C.YELLOW + S.BRIGHT))
                elif line.startswith("- "):
                    print(colorize(f"    {line}", C.WHITE))
                else:
                    print(f"  {line}")
            print()

        except KeyboardInterrupt:
            stop.set()
            print()
            break
        except Exception as e:
            stop.set()
            print_error(f"请求失败: {e}")
            print_info("请检查网络连接或 API 配置")
            print()


def vocabulary_test_mode():
    print_header("📚 词汇测试模式", C.MAGENTA)
    print(colorize("  根据中文释义，拼写对应的英文单词", C.WHITE))
    print(colorize("  输入 'b' 返回主菜单", S.DIM + C.WHITE))
    print()

    all_words = list(VOCABULARY.items())

    print(colorize(f"  当前词库共 {len(all_words)} 个单词", C.WHITE))
    print(colorize("  1. 全部测试", C.WHITE))
    print(colorize("  2. 自定义题数", C.WHITE))
    print()

    sub_choice = print_prompt(colorize("请选择 (1/2): ", C.WHITE)).strip()

    if sub_choice == 'b':
        return

    if sub_choice == '2':
        try:
            count = int(print_prompt(colorize("请输入题数: ", C.WHITE)).strip())
            count = max(1, min(count, len(all_words)))
        except (ValueError, EOFError):
            count = min(10, len(all_words))
            print_warning(f"输入无效，将默认使用 {count} 题")
    else:
        count = len(all_words)

    random.shuffle(all_words)
    test_words = all_words[:count]

    correct = 0
    wrong_list = []
    print()
    print_divider(C.CYAN)
    print(colorize(f"  共 {count} 题，开始测试！加油！", C.CYAN + S.BRIGHT))
    print_divider(C.CYAN)
    print()

    for i, (english, chinese) in enumerate(test_words, 1):
        progress = f"[{i}/{count}]"
        bar_filled = int((i / count) * 20)
        bar = "█" * bar_filled + "░" * (20 - bar_filled)
        print(colorize(f"  {progress} {bar}", C.CYAN))
        print(colorize(f"  释义: {chinese}", C.YELLOW + S.BRIGHT))

        user_answer = print_prompt("").strip()

        if user_answer.lower() == 'b':
            print_info("提前结束测试")
            count = i - 1
            break

        if user_answer.lower() == english.lower():
            correct += 1
            print_success(f"正确!  → {english}")
        else:
            wrong_list.append((chinese, english, user_answer))
            print_error(f"错误!  正确答案: {colorize(english, C.GREEN + S.BRIGHT)}")
        print()

    print()
    print_section_title("📊 测试结果", C.CYAN)

    if count > 0:
        accuracy = (correct / count) * 100
        bar_filled = int((accuracy / 100) * 30)
        bar = "█" * bar_filled + "░" * (30 - bar_filled)

        print(colorize(f"  正确: {correct} 题", C.GREEN))
        print(colorize(f"  错误: {count - correct} 题", C.RED))
        print(colorize(f"  正确率: {accuracy:.1f}%", C.YELLOW + S.BRIGHT))
        print(colorize(f"  [{bar}] {accuracy:.1f}%", C.CYAN))
        print()

        if accuracy == 100:
            print(colorize("  🏆 完美通关！太厉害了！", C.YELLOW + S.BRIGHT))
        elif accuracy >= 80:
            print(colorize("  🎉 非常棒！继续保持！", C.GREEN + S.BRIGHT))
        elif accuracy >= 60:
            print(colorize("  💪 还不错，再接再厉！", C.YELLOW + S.BRIGHT))
        else:
            print(colorize("  📖 加油！多复习错题哦~", C.RED + S.BRIGHT))

        if wrong_list:
            print()
            print_section_title("📝 错题回顾", C.RED)
            for idx, (chinese, correct_en, user_en) in enumerate(wrong_list, 1):
                print(colorize(f"  {idx}. {chinese}", C.WHITE))
                print(colorize(f"     你的答案: {user_en}", C.RED))
                print(colorize(f"     正确答案: {correct_en}", C.GREEN))
                print()
    print()


def main():
    try:
        while True:
            os.system("cls" if os.name == "nt" else "clear")
            print_ascii_banner()

            status = colorize("✅ 已连接", C.GREEN) if API_KEY != "YOUR_API_KEY" else colorize("⚠ 未配置", C.YELLOW)
            print(colorize(f"  当前模型: {colorize(MODEL_NAME, C.WHITE + S.BRIGHT)}  |  API: {status}", S.DIM + C.WHITE))
            print()

            print(colorize("  ╭────────────────────────────────────────────────╮", C.CYAN))
            print(colorize("  │                                                │", C.CYAN))
            print(colorize(f"  │   {C.WHITE}{S.BRIGHT}1{S.RESET_ALL}{C.CYAN}. 📝  语法纠错模式                        │", C.CYAN))
            print(colorize(f"  │   {C.WHITE}{S.BRIGHT}2{S.RESET_ALL}{C.CYAN}. 📚  词汇测试模式                        │", C.CYAN))
            print(colorize(f"  │   {C.WHITE}{S.BRIGHT}3{S.RESET_ALL}{C.CYAN}. 🚪  退出程序                              │", C.CYAN))
            print(colorize("  │                                                │", C.CYAN))
            print(colorize("  ╰────────────────────────────────────────────────╯", C.CYAN))
            print()

            choice = print_prompt(colorize("请选择功能 (1-3): ", C.WHITE + S.BRIGHT)).strip()

            if choice == '1':
                grammar_correction_mode()
            elif choice == '2':
                vocabulary_test_mode()
            elif choice == '3':
                print()
                print(colorize("  ╔══════════════════════════════════════════════╗", C.CYAN))
                print(colorize("  ║                                              ║", C.CYAN))
                print(colorize(f"  ║   {C.YELLOW}感谢使用 AI 英语学习助手，再见！ 👋{C.CYAN}      ║", C.CYAN))
                print(colorize("  ║                                              ║", C.CYAN))
                print(colorize("  ╚══════════════════════════════════════════════╝", C.CYAN))
                print()
                break
            else:
                print_warning("无效选择，请输入 1、2 或 3")
                time.sleep(1)

    except KeyboardInterrupt:
        print()
        print(colorize("\n  再见！ 👋", C.CYAN))
        print()


if __name__ == "__main__":
    main()
