"""Opt-in Claude Code check. Uses the local login. Never run this in CI."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def answer(turn, questions):
    """Select edit success, give a custom criterion, then confirm the revision."""
    if len(questions) != 1 or turn >= 3:
        raise ValueError("Expected one question per turn and three turns")
    item = questions[0]
    labels = [choice["label"] for choice in item["options"]]
    if item.get("multiSelect") or not 2 <= len(labels) <= 4 or "추천" in str(item):
        raise ValueError("Expected two to four neutral, single-select choices")
    if turn == 1:
        return "사서가 5분 안에 연체 목록을 모두 확인하면 성공이야. 5분은 목표야."
    if len(labels) != 4 or "성공" not in labels[2]:
        raise ValueError("Expected the four confirmation choices in order")
    question = item["question"]
    if len(question.splitlines()) < 5 or "연체" not in question or "벌금" not in question:
        raise ValueError("Expected the library summary, including exclusions")
    if turn == 2 and "5분" not in question:
        raise ValueError("Missing revised success criterion")
    return labels[2] if turn == 0 else labels[0]


def interview(process, prompt):
    def send(message):
        print(json.dumps(message), file=process.stdin, flush=True)

    send({"type": "control_request", "request_id": "init",
          "request": {"subtype": "initialize", "hooks": {}, "sdkMcpServers": []}})
    send({"type": "user", "message": {"role": "user", "content": prompt}})
    turn = 0
    for line in process.stdout:
        event = json.loads(line)
        if event["type"] == "control_request":
            req = event["request"]
            if req["subtype"] != "can_use_tool" or req["tool_name"] != "AskUserQuestion":
                raise ValueError("Unexpected request. No permission granted.")
            data = req["input"]
            reply = answer(turn, data["questions"])
            question = data["questions"][0]["question"]
            result = {"behavior": "allow", "updatedInput": {**data, "answers": {question: reply}}}
            send({"type": "control_response", "response": {
                "subtype": "success", "request_id": event["request_id"], "response": result}})
            turn += 1
        if event["type"] == "result":
            if event.get("is_error") or turn != 3 or "5분" not in event.get("result", ""):
                raise ValueError("The interview did not confirm the revised criterion")
            return
    raise RuntimeError("Claude Code exited without a result")


if __name__ == "__main__":
    example = (ROOT / "examples/library.ko.md").read_text(encoding="utf-8")
    prompt = example.split("\n## 사용자\n")[1].split("\n## 에이전트\n")[0].strip()
    cli = sys.argv[1] if len(sys.argv) > 1 else "claude"
    args = [cli, "-p", "--plugin-dir", str(ROOT), "--tools", "Skill,AskUserQuestion",
            "--no-chrome", "--strict-mcp-config", "--no-session-persistence",
            "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
            "--permission-mode", "default", "--permission-prompts", "host",
            "--permission-prompt-tool", "stdio"]
    with tempfile.TemporaryDirectory() as work:
        with subprocess.Popen(args, cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True, encoding="utf-8") as process:
            try:
                interview(process, prompt + " 확인 질문은 AskUserQuestion으로 보여줘.")
                process.stdin.close()
                if process.wait(timeout=20):
                    raise RuntimeError("Claude Code returned a nonzero exit code")
            finally:
                if process.poll() is None:
                    process.kill()
    print("PASS: edited the success criterion, checked the new summary and confirmed it")
