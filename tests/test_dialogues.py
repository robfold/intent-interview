"""Check actual chat turns from the Korean examples. No model calls in CI."""

import re
import unittest
from pathlib import Path

from live import answer


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def transcript(name):
    text = (EXAMPLES / f"{name}.ko.md").read_text(encoding="utf-8")
    turns = text.split("\n## 사용자\n")[1:]
    return [tuple(part.strip() for part in turn.split("\n## 에이전트\n")) for turn in turns]


def options(reply):
    return re.findall(r"^(\d+)\. (.+)$", reply, re.M)


def summary(reply):
    return re.findall(r"^- \*\*(.+?):\*\* (.+)$", reply, re.M)


class DialogueTests(unittest.TestCase):
    def test_one_neutral_question_per_turn_until_done(self):
        for name in ("sales", "library"):
            turns = transcript(name)
            self.assertEqual(len(turns), 5)
            for prompt, reply in turns[:-1]:
                with self.subTest(name=name, prompt=prompt):
                    menu = options(reply)
                    self.assertEqual(reply.count("?"), 1)
                    self.assertIn(len(menu), range(2, 5))
                    self.assertEqual([int(n) for n, _ in menu], list(range(1, len(menu) + 1)))
                    self.assertNotRegex(reply, r"추천|권장|확신도")
            last = turns[-1][1]
            self.assertNotIn("?", last)
            self.assertEqual(options(last), [])

    def check_summary(self, reply):
        self.assertEqual(len(summary(reply)), 5)
        menu = options(reply)
        self.assertEqual(len(menu), 4)
        for (_, label), pattern in zip(menu, ["확인|확정", "결과.*이유", "성공", "(제한|한계).*(제외|하지 않을 일)"]):
            self.assertRegex(label, pattern)
        return dict(summary(reply))

    def test_correct_exclusion_then_confirm(self):
        first, before, clarify, after, final = transcript("sales")
        self.assertIn("영업 담당자", first[1])
        self.assertIn("팀장", first[1])
        original = self.check_summary(before[1])
        self.assertEqual(clarify[0], "4")
        self.assertEqual(len(options(clarify[1])), 2)
        changed = self.check_summary(after[1])
        self.assertNotIn("매출 예측", original["하지 않을 일"])
        self.assertRegex(changed["하지 않을 일"], "개인별 순위.*매출 예측")
        self.assertEqual(changed, {**original, "하지 않을 일": changed["하지 않을 일"]})
        self.assertEqual(final[0], "1")
        self.assertEqual(dict(summary(final[1])), changed)
        for heading in ("확정한 내용", "제가 대신 정한 것", "아직 열린 항목"):
            self.assertIn(heading, final[1])

    def test_replace_reason_qualify_yes_then_stop(self):
        first, clarify, after, qualified, stop = transcript("library")
        original = self.check_summary(first[1])
        self.assertEqual(clarify[0], "2")
        self.assertEqual(len(options(clarify[1])), 2)
        changed = self.check_summary(after[1])
        self.assertNotIn("장부가 두 개", changed["이유"])
        self.assertIn("이동 도서관", changed["이유"])
        self.assertEqual(changed, {**original, "이유": changed["이유"]})
        self.assertIn("응, 그런데", qualified[0])
        pending = self.check_summary(qualified[1])
        self.assertRegex(pending["한계"], "읽기 전용.*인터넷")
        self.assertEqual(pending, {**changed, "한계": pending["한계"]})
        self.assertIn("중단", stop[0])
        self.assertIn("저장하지 않았습니다", stop[1])
        self.assertEqual(summary(stop[1]), [])

    def test_live_check_rejects_a_six_choice_menu_or_stale_confirmation(self):
        reply = transcript("library")[0][1]
        item = {"question": reply, "options": [{"label": label} for _, label in options(reply)]}
        self.assertEqual(answer(0, [item]), "성공 기준 바꾸기")
        for invalid in ([item, item], [{**item, "multiSelect": True}],
                        [{**item, "options": item["options"] + [{"label": "제외"}] * 2}]):
            with self.assertRaises(ValueError):
                answer(0, invalid)
        with self.assertRaisesRegex(ValueError, "revised"):
            answer(2, [item])
