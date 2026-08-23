from __future__ import annotations

from story_automation.exceptions import ValidationIssue


class PromptBuilder:
    system_instruction = """Bạn là hệ thống tạo nội dung truyện tiếng Việt.

Hãy phát triển ý tưởng người dùng thành một truyện có cấu trúc rõ ràng.

Yêu cầu bắt buộc:
- Viết nội dung chính bằng tiếng Việt.
- Tạo một tên truyện.
- Tạo một phần mở đầu.
- Tạo chính xác 5 chương.
- Số chương phải lần lượt là 1, 2, 3, 4, 5.
- Mỗi chương phải có title và content không rỗng.
- Các chương phải liên kết thành một cốt truyện nhất quán.
- Giữ nhất quán tên và vai trò nhân vật.
- Không thêm chương 6, bonus chapter hoặc epilogue thành chapter riêng.
- Không thêm lời giải thích ngoài dữ liệu story.
- Tuân thủ chính xác output schema."""

    def build_initial_prompt(self, idea: str) -> str:
        return f"""{self.system_instruction}

Ý tưởng truyện:

{idea}

Hãy phát triển ý tưởng trên thành một truyện hoàn chỉnh theo tất cả yêu cầu và output schema đã cung cấp."""

    def build_regeneration_prompt(
        self,
        idea: str,
        validation_errors: list[ValidationIssue],
    ) -> str:
        errors = self.render_validation_feedback(validation_errors)
        return f"""{self.system_instruction}

Ý tưởng truyện gốc:

{idea}

Lần tạo trước không vượt qua validation.

Các lỗi được phát hiện:

{errors}

Hãy tạo lại TOÀN BỘ StoryDraft từ đầu.

Yêu cầu:
- sửa tất cả lỗi được liệt kê;
- vẫn tuân thủ ý tưởng gốc;
- trả về chính xác 5 chương;
- tuân thủ output schema;
- không trả về giải thích hoặc commentary."""

    def render_validation_feedback(self, issues: list[ValidationIssue]) -> str:
        return "\n".join(self._render_issue(issue) for issue in issues)

    def _render_issue(self, issue: ValidationIssue) -> str:
        details = [f"- {issue.rule_id}: {issue.message}"]
        if issue.expected is not None:
            details.append(f"expected {issue.expected}")
        if issue.actual is not None:
            details.append(f"received {issue.actual}")
        return "; ".join(details) + "."
