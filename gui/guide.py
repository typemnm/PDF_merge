"""Usage guide dialog, shown automatically the first time the app starts."""

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import (
    QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from utils.constants import APP_NAME

_SEEN_KEY = "guide_seen"
_WIDTH = 540
_MARGIN = 28
_NUMBER_SIZE = 24
_GAP = 14

# (title, description, optional example shown in monospace)
_STEPS = [
    (
        "파일 추가",
        "왼쪽의 '+ 파일 추가' 버튼(Ctrl+O)을 누르거나, PDF·이미지 파일을 창으로 끌어다 놓습니다.",
        None,
    ),
    (
        "미리보기로 확인",
        "목록에서 파일을 선택하면 오른쪽에 미리보기가 나타납니다. "
        "‹ › 버튼으로 페이지를 넘겨 필요한 페이지 번호를 확인하세요.",
        None,
    ),
    (
        "페이지 범위 입력",
        "아래 입력창에 '파일명:페이지' 형식으로 적고 + 로 이어 붙입니다. "
        "적은 순서대로 합쳐집니다. 목록의 파일을 미리보기로 끌어다 놓거나, "
        "체크하고 '범위에 추가'를 누르면 전체 페이지가 바로 입력됩니다.",
        "doc.pdf:1-5,7 + other.pdf:3-10",
    ),
    (
        "병합하기",
        "필요하면 페이지 크기를 고른 뒤 '병합하기'(Ctrl+S 또는 Enter)를 누르고 "
        "저장 위치를 정합니다.",
        None,
    ),
]
_TIP = "자주 쓰는 파일 목록과 범위는 '프리셋 저장'으로 보관해 두었다가 다시 불러올 수 있습니다."


def _wrapped_label(text: str, role: str, width: int) -> QLabel:
    """Word-wrapped label with its height pinned, so layouts never clip it."""
    label = QLabel(text)
    label.setProperty("role", role)
    label.setWordWrap(True)
    label.setFixedWidth(width)
    label.ensurePolished()
    label.setMinimumHeight(label.heightForWidth(width))
    return label


def _settings() -> QSettings:
    return QSettings(APP_NAME, APP_NAME)


def is_first_run(settings: QSettings | None = None) -> bool:
    settings = settings or _settings()
    return not settings.value(_SEEN_KEY, False, type=bool)


def mark_seen(settings: QSettings | None = None) -> None:
    settings = settings or _settings()
    settings.setValue(_SEEN_KEY, True)
    settings.sync()


class GuideDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("사용 가이드")
        self.setModal(True)
        self.setFixedWidth(_WIDTH)
        content_width = _WIDTH - 2 * _MARGIN
        self._step_width = content_width - _NUMBER_SIZE - _GAP

        title = QLabel(f"{APP_NAME} 사용 가이드")
        title.setObjectName("guideTitle")
        intro = _wrapped_label(
            "여러 PDF와 이미지에서 원하는 페이지만 골라 하나의 PDF로 합칩니다.",
            "muted", content_width,
        )

        steps = QGridLayout()
        steps.setHorizontalSpacing(_GAP)
        steps.setVerticalSpacing(16)
        steps.setColumnStretch(1, 1)
        for row, (step_title, description, example) in enumerate(_STEPS):
            number = QLabel(str(row + 1))
            number.setProperty("role", "stepNumber")
            number.setFixedSize(_NUMBER_SIZE, _NUMBER_SIZE)
            number.setAlignment(Qt.AlignmentFlag.AlignCenter)
            steps.addWidget(number, row, 0, Qt.AlignmentFlag.AlignTop)
            steps.addLayout(self._step_body(step_title, description, example), row, 1)

        tip = _wrapped_label(f"팁 · {_TIP}", "small", content_width)

        self.btn_close = QPushButton("시작하기")
        self.btn_close.setProperty("variant", "primary")
        self.btn_close.setDefault(True)
        self.btn_close.clicked.connect(self.accept)
        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(self.btn_close)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(_MARGIN, 26, _MARGIN, 22)
        layout.setSpacing(8)
        layout.addWidget(title)
        layout.addWidget(intro)
        layout.addSpacing(14)
        layout.addLayout(steps)
        layout.addSpacing(14)
        layout.addWidget(tip)
        layout.addSpacing(8)
        layout.addLayout(button_row)

    def _step_body(self, title: str, description: str, example: str | None) -> QVBoxLayout:
        title_label = QLabel(title)
        title_label.setProperty("role", "stepTitle")
        description_label = _wrapped_label(description, "muted", self._step_width)

        body = QVBoxLayout()
        body.setSpacing(4)
        body.addWidget(title_label)
        body.addWidget(description_label)
        if example:
            example_label = QLabel(example)
            example_label.setProperty("role", "code")
            example_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            example_label.ensurePolished()
            example_label.setMinimumHeight(example_label.sizeHint().height())
            body.addSpacing(2)
            body.addWidget(example_label, 0, Qt.AlignmentFlag.AlignLeft)
        return body
