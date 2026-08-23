from __future__ import annotations

from pathlib import Path

import streamlit as st

from story_automation.bootstrap import create_story_service_for_backend
from story_automation.config import Settings
from story_automation.exceptions import StoryAutomationError, WorkflowStatus
from story_automation.logging_config import configure_logging


ERROR_MESSAGES = {
    WorkflowStatus.INPUT_INVALID: (
        "Ý tưởng truyện không hợp lệ.\n\n"
        "Vui lòng nhập một ý tưởng có nội dung."
    ),
    WorkflowStatus.GENERATION_FAILED: (
        "Không thể tạo nội dung đúng cấu trúc sau số lần thử cho phép.\n\n"
        "Dữ liệu chưa được lưu."
    ),
    WorkflowStatus.LLM_API_FAILED: (
        "Không thể kết nối dịch vụ tạo nội dung.\n\n"
        "Vui lòng thử lại."
    ),
    WorkflowStatus.SAVE_FAILED: (
        "Không thể sử dụng nơi lưu đã chọn.\n\n"
        "Vui lòng kiểm tra cấu hình Google Sheets hoặc Excel."
    ),
    WorkflowStatus.INTERNAL_ERROR: (
        "Đã xảy ra lỗi trong quá trình xử lý.\n\n"
        "Vui lòng kiểm tra log ứng dụng."
    ),
}


def main() -> None:
    settings = Settings()
    configure_logging(settings.log_level)

    st.set_page_config(page_title="Tạo Nội Dung Truyện Tự Động")
    st.title("Tạo Nội Dung Truyện Tự Động")
    st.write(
        "Nhập ý tưởng truyện, hệ thống sẽ tạo nội dung 5 chương, "
        "kiểm tra cấu trúc và tự động lưu vào bảng dữ liệu."
    )

    idea = st.text_area(
        "Ý tưởng truyện",
        height=220,
        placeholder=(
            "Ví dụ: Một thiếu niên không có linh căn nhưng phát hiện "
            "mình có thể hấp thụ sức mạnh từ yêu thú."
        ),
    )
    storage_label = st.radio(
        "Nơi lưu kết quả",
        options=["Google Sheets", "Excel"],
        horizontal=True,
        index=0,
    )
    storage_backend = _backend_value(storage_label)

    if st.button("Tạo truyện & Lưu", type="primary"):
        with st.status("Đang tạo và xử lý nội dung...", expanded=True) as status:
            try:
                service = create_story_service_for_backend(storage_backend, settings)
                result = service.create_story(idea, storage_backend=storage_backend)
            except StoryAutomationError as exc:
                status.update(label="Xử lý thất bại", state="error")
                st.error(_user_error_message(exc))
                return

            status.update(label="Hoàn tất", state="complete")
            record = result.record
            if record is None:
                st.error(ERROR_MESSAGES[WorkflowStatus.INTERNAL_ERROR])
                return

            st.success("✅ Tạo và lưu truyện thành công")
            col_one, col_two = st.columns(2)
            col_one.metric("Mã truyện", record.story_id)
            col_two.metric("Nơi lưu", _backend_label(result.storage_backend or ""))

            st.subheader(record.title)
            st.write(f"**Thời gian tạo:** {record.created_at}")
            st.write(f"**Vị trí lưu:** {result.saved_location}")
            _render_backend_action(result.save_result)

            with st.expander("Mở đầu", expanded=True):
                st.write(record.opening)

            chapters = [
                ("Chương 1", record.chapter_1),
                ("Chương 2", record.chapter_2),
                ("Chương 3", record.chapter_3),
                ("Chương 4", record.chapter_4),
                ("Chương 5", record.chapter_5),
            ]
            for label, content in chapters:
                with st.expander(label):
                    st.write(content)


def _backend_label(backend: str) -> str:
    labels = {
        "google_sheets": "Google Sheets",
        "excel": "Excel",
    }
    return labels.get(backend.strip().lower(), backend)


def _user_error_message(exc: StoryAutomationError) -> str:
    message = ERROR_MESSAGES.get(exc.status, str(exc))
    if exc.status == WorkflowStatus.SAVE_FAILED:
        return f"{message}\n\nChi tiết: {exc}"
    return message


def _backend_value(label: str) -> str:
    values = {
        "Google Sheets": "google_sheets",
        "Excel": "excel",
    }
    return values[label]


def _render_backend_action(save_result) -> None:
    if save_result is None:
        return
    if save_result.backend == "google_sheets" and save_result.resource_url:
        st.link_button("Mở Google Sheet", save_result.resource_url)
        return
    if save_result.backend == "excel":
        file_path = Path(save_result.location)
        if file_path.exists():
            st.download_button(
                "Tải file Excel",
                data=file_path.read_bytes(),
                file_name=file_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.warning("Không tìm thấy file Excel để tải xuống.")


if __name__ == "__main__":
    main()
