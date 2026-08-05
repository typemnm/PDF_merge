# PDF 병합 프로그램 개발 계획

## TL;DR

> **Quick Summary**: Python Tkinter 기반 GUI 앱으로 PDF 파일들의 원하는 페이지를 선택하고 순서대로 병합하는 데스크톱 프로그램 개발. 미리보기, 드래그앤드롭, 프리셋 저장 기능 포함.
> 
> **Deliverables**:
> - PDF 병합 GUI 애플리케이션 (main.py)
> - 독립 실행파일 (.exe)
> - 사용자 프리셋 저장/불러오기 기능
> 
> **Estimated Effort**: Medium (3-5일)
> **Parallel Execution**: YES - 3 waves
> **Critical Path**: Task 1 → Task 2 → Task 4 → Task 7 → Task 10 → Task 12

---

## Context

### Original Request
PDF의 장수 번호와 pdf 이름을 입력하면 원하는 부분만 내가 정한 순서대로 병합할 수 있는 GUI 프로그램

### Interview Summary
**Key Discussions**:
- **인터페이스**: GUI (데스크톱 앱) with Tkinter
- **언어**: Python
- **페이지 입력 방식**: 직관적 문법 (예: `doc1.pdf:1-5,7 + doc2.pdf:3-10`)
- **라이브러리**: pypdf (병합) + pypdfium2 (미리보기) - PyInstaller 호환성 최고
- **암호화 PDF**: 비밀번호 입력 프롬프트 표시
- **손상 PDF**: 엄격 모드 (거부)
- **프리셋 경로**: 상대 경로 저장

**Research Findings**:
- PyPDF2는 deprecated → pypdf 사용
- pdf2image는 poppler 필요 → pypdfium2로 대체 (self-contained)
- Tkinter는 싱글스레드 → PDF 작업은 백그라운드 스레드 필수

### Metis Review
**Identified Gaps** (addressed):
- `tests/` 디렉토리 누락 → 추가함
- `__init__.py` 파일 누락 → 추가함
- 진행률 표시 필요 → 프로그레스바 추가
- 최소 Python 버전 → Python 3.9+ 명시

---

## Work Objectives

### Core Objective
PDF 파일들에서 원하는 페이지를 선택하고 사용자가 지정한 순서대로 병합하는 GUI 데스크톱 애플리케이션 개발

### Concrete Deliverables
- `main.py` - 실행 진입점
- `gui/` - Tkinter GUI 컴포넌트
- `core/` - PDF 처리 로직
- `dist/pdf_merge.exe` - 독립 실행파일

### Definition of Done
- [ ] `python main.py` 실행 시 GUI 창 표시됨
- [ ] PDF 파일 추가 → 미리보기 표시됨
- [ ] 페이지 범위 문법 입력 → 올바르게 파싱됨
- [ ] 병합 버튼 클릭 → 새 PDF 생성됨
- [ ] `dist/pdf_merge.exe` 실행 가능

### Must Have
- PDF 파일 선택 (파일 대화상자 + 드래그앤드롭)
- 페이지 범위 문법 파싱 (`doc.pdf:1-5,7`)
- PDF 페이지 미리보기 (썸네일)
- 드래그앤드롭으로 순서 변경
- PDF 병합 및 저장
- 프리셋 저장/불러오기 (JSON)
- 한글 파일명 지원
- 진행률 표시 (프로그레스바)
- 암호화 PDF 비밀번호 입력

### Must NOT Have (Guardrails)
- ❌ PDF 텍스트 편집/주석
- ❌ OCR 기능
- ❌ 클라우드 저장소 연동
- ❌ 다국어 UI (한글 전용 OK)
- ❌ PDF 압축/최적화
- ❌ 배치 처리 CLI 모드
- ❌ 자동 업데이트
- ❌ 텔레메트리/분석

---

## Verification Strategy (MANDATORY)

> **ZERO HUMAN INTERVENTION** — ALL verification is agent-executed. No exceptions.

### Test Decision
- **Infrastructure exists**: NO (새 프로젝트)
- **Automated tests**: None (사용자 선택)
- **Framework**: N/A

### QA Policy
Every task MUST include agent-executed QA scenarios.
Evidence saved to `.sisyphus/evidence/task-{N}-{scenario-slug}.{ext}`.

- **GUI 검증**: Tkinter 창 실행 후 스크린샷
- **CLI 검증**: 명령어 실행 후 출력 확인
- **파일 검증**: 생성된 파일 존재 및 내용 확인

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Foundation — 독립 작업):
├── Task 1: 프로젝트 구조 + 의존성 설정 [quick]
├── Task 2: 페이지 범위 파서 구현 [quick]
└── Task 3: 상수 및 설정 모듈 [quick]

Wave 2 (Core Modules — Task 1 완료 후):
├── Task 4: PDF 핸들러 (읽기/병합) [unspecified-high]
├── Task 5: 프리셋 저장/로드 [quick]
├── Task 6: GUI 메인 윈도우 쉘 [visual-engineering]
└── Task 7: PDF 미리보기 렌더링 [unspecified-high]

Wave 3 (Integration — Wave 2 완료 후):
├── Task 8: 파일 리스트 위젯 (드래그앤드롭) [visual-engineering]
├── Task 9: 페이지 범위 입력 위젯 [visual-engineering]
├── Task 10: 전체 통합 + 병합 플로우 [deep]
├── Task 11: 오류 처리 + UX 다듬기 [unspecified-high]
└── Task 12: PyInstaller 빌드 + 검증 [quick]

Wave FINAL (After ALL tasks — 4 parallel reviews, then user okay):
├── Task F1: Plan compliance audit (oracle)
├── Task F2: Code quality review (unspecified-high)
├── Task F3: Real manual QA (unspecified-high)
└── Task F4: Scope fidelity check (deep)
-> Present results -> Get explicit user okay

Critical Path: Task 1 → Task 4 → Task 7 → Task 10 → Task 12 → F1-F4 → user okay
Parallel Speedup: ~50% faster than sequential
Max Concurrent: 4 (Wave 2)
```

### Dependency Matrix

| Task | Depends On | Blocks |
|------|------------|--------|
| 1 | — | 2, 3, 4, 5, 6, 7 |
| 2 | 1 | 9, 10 |
| 3 | 1 | 4, 6 |
| 4 | 1, 3 | 10 |
| 5 | 1 | 10 |
| 6 | 1, 3 | 8, 9, 10 |
| 7 | 1 | 8, 10 |
| 8 | 6, 7 | 10 |
| 9 | 2, 6 | 10 |
| 10 | 4, 5, 8, 9 | 11, 12 |
| 11 | 10 | 12 |
| 12 | 10, 11 | F1-F4 |

### Agent Dispatch Summary

- **Wave 1**: **3** — T1 → `quick`, T2 → `quick`, T3 → `quick`
- **Wave 2**: **4** — T4 → `unspecified-high`, T5 → `quick`, T6 → `visual-engineering`, T7 → `unspecified-high`
- **Wave 3**: **5** — T8 → `visual-engineering`, T9 → `visual-engineering`, T10 → `deep`, T11 → `unspecified-high`, T12 → `quick`
- **FINAL**: **4** — F1 → `oracle`, F2 → `unspecified-high`, F3 → `unspecified-high`, F4 → `deep`

---

## TODOs

- [x] 1. 프로젝트 구조 + 의존성 설정

  **What to do**:
  - 디렉토리 구조 생성: `gui/`, `core/`, `utils/`
  - 각 디렉토리에 `__init__.py` 생성
  - `requirements.txt` 작성:
    ```
    pypdf>=4.0.0
    pypdfium2>=4.0.0
    Pillow>=10.0.0
    ```
  - `pip install -r requirements.txt` 실행

  **Must NOT do**:
  - PyPDF2 사용 금지 (deprecated)
  - pdf2image 사용 금지 (poppler 필요)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: 단순 파일 생성 및 설정 작업
  - **Skills**: []
    - 특별한 스킬 불필요

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 2, 3)
  - **Blocks**: Tasks 2, 3, 4, 5, 6, 7
  - **Blocked By**: None (can start immediately)

  **References**:
  - pypdf 공식 문서: https://pypdf.readthedocs.io/
  - pypdfium2 공식 문서: https://pypdfium2.readthedocs.io/

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 디렉토리 구조 확인
    Tool: Bash
    Preconditions: 프로젝트 루트에서 실행
    Steps:
      1. ls -la gui/ core/ utils/
      2. cat requirements.txt
    Expected Result: 
      - gui/, core/, utils/ 디렉토리 존재
      - 각 디렉토리에 __init__.py 존재
      - requirements.txt에 pypdf, pypdfium2, Pillow 포함
    Evidence: .sisyphus/evidence/task-1-structure.txt

  Scenario: 의존성 설치 확인
    Tool: Bash
    Preconditions: requirements.txt 존재
    Steps:
      1. pip install -r requirements.txt
      2. python -c "import pypdf; import pypdfium2; import PIL; print('OK')"
    Expected Result: "OK" 출력
    Evidence: .sisyphus/evidence/task-1-deps.txt
  ```

  **Commit**: YES
  - Message: `chore: init project structure and dependencies`
  - Files: `requirements.txt, gui/__init__.py, core/__init__.py, utils/__init__.py`

- [x] 2. 페이지 범위 파서 구현

  **What to do**:
  - `core/parser.py` 생성
  - 문법 파싱 함수 구현:
    - `parse_page_range(syntax: str) -> list[tuple[str, list[int]]]`
    - 지원 문법: `doc.pdf:1-5,7` (단일 파일)
    - 지원 문법: `a.pdf:1-2 + b.pdf:3-5` (다중 파일)
  - 예외 클래스: `ParseError`
  - 에지 케이스 처리:
    - 빈 문자열 → ParseError
    - 잘못된 범위 (5-1) → ParseError
    - 존재하지 않는 페이지 번호 (별도 검증 함수)

  **Must NOT do**:
  - GUI 관련 코드 포함 금지
  - 파일 I/O 포함 금지 (순수 파싱 로직만)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: 단일 모듈, 순수 로직
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 3)
  - **Blocks**: Tasks 9, 10
  - **Blocked By**: Task 1

  **References**:
  - 문법 예시: `doc.pdf:1-5,7,10-12 + other.pdf:3`

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 단일 파일 파싱
    Tool: Bash
    Preconditions: core/parser.py 존재
    Steps:
      1. python -c "from core.parser import parse_page_range; print(parse_page_range('doc.pdf:1-3,5'))"
    Expected Result: [('doc.pdf', [1, 2, 3, 5])]
    Evidence: .sisyphus/evidence/task-2-single.txt

  Scenario: 다중 파일 파싱
    Tool: Bash
    Steps:
      1. python -c "from core.parser import parse_page_range; print(parse_page_range('a.pdf:1-2 + b.pdf:3'))"
    Expected Result: [('a.pdf', [1, 2]), ('b.pdf', [3])]
    Evidence: .sisyphus/evidence/task-2-multi.txt

  Scenario: 잘못된 문법 오류
    Tool: Bash
    Steps:
      1. python -c "from core.parser import parse_page_range, ParseError; 
         try: parse_page_range('invalid'); 
         except ParseError as e: print('ERROR:', e)"
    Expected Result: ERROR: 메시지 출력
    Evidence: .sisyphus/evidence/task-2-error.txt
  ```

  **Commit**: YES
  - Message: `feat(core): implement page range parser`
  - Files: `core/parser.py`

- [x] 3. 상수 및 설정 모듈

  **What to do**:
  - `utils/constants.py` 생성
  - 앱 상수 정의:
    ```python
    APP_NAME = "PDF Merge"
    APP_VERSION = "1.0.0"
    WINDOW_SIZE = (1200, 800)
    THUMBNAIL_SIZE = (150, 200)
    SUPPORTED_EXTENSIONS = [".pdf"]
    PRESET_EXTENSION = ".json"
    ```

  **Must NOT do**:
  - 하드코딩된 경로 포함 금지

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: 단순 상수 정의
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 2)
  - **Blocks**: Tasks 4, 6
  - **Blocked By**: Task 1

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 상수 임포트 확인
    Tool: Bash
    Steps:
      1. python -c "from utils.constants import APP_NAME, WINDOW_SIZE, THUMBNAIL_SIZE; print(APP_NAME, WINDOW_SIZE)"
    Expected Result: PDF Merge (1200, 800)
    Evidence: .sisyphus/evidence/task-3-constants.txt
  ```

  **Commit**: YES
  - Message: `feat(utils): add constants and config`
  - Files: `utils/constants.py`

- [x] 4. PDF 핸들러 (읽기/병합)

  **What to do**:
  - `core/pdf_handler.py` 생성
  - 클래스/함수 구현:
    ```python
    class PDFHandler:
        def get_page_count(path: str) -> int
        def extract_pages(path: str, pages: list[int]) -> pypdf.PdfReader
        def merge_pdfs(sources: list[tuple[str, list[int]]], output_path: str) -> None
        def is_encrypted(path: str) -> bool
        def decrypt(path: str, password: str) -> pypdf.PdfReader
    ```
  - 암호화 PDF: 비밀번호 입력 지원
  - 손상 PDF: 예외 발생 (엄격 모드)
  - 한글 파일명: pathlib.Path 사용

  **Must NOT do**:
  - GUI 코드 포함 금지
  - PDF 편집 기능 금지

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: PDF 라이브러리 통합, 에러 처리 복잡
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 5, 6, 7)
  - **Blocks**: Task 10
  - **Blocked By**: Tasks 1, 3

  **References**:
  - pypdf 문서: https://pypdf.readthedocs.io/en/stable/user/merging-pdfs.html
  - 0-based vs 1-based 인덱스 주의 (pypdf는 0-based, 사용자 입력은 1-based)

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 페이지 수 확인
    Tool: Bash
    Preconditions: 테스트용 PDF 파일 필요 (tests/fixtures/sample.pdf)
    Steps:
      1. python -c "from core.pdf_handler import PDFHandler; h = PDFHandler(); print(h.get_page_count('tests/fixtures/sample.pdf'))"
    Expected Result: 정수 출력 (예: 5)
    Evidence: .sisyphus/evidence/task-4-pagecount.txt

  Scenario: PDF 병합
    Tool: Bash
    Steps:
      1. python -c "
         from core.pdf_handler import PDFHandler
         h = PDFHandler()
         h.merge_pdfs([('tests/fixtures/sample.pdf', [1, 2])], 'output.pdf')
         print('Merged:', h.get_page_count('output.pdf'))"
    Expected Result: Merged: 2
    Evidence: .sisyphus/evidence/task-4-merge.txt

  Scenario: 한글 파일명 처리
    Tool: Bash
    Steps:
      1. cp tests/fixtures/sample.pdf "테스트.pdf"
      2. python -c "from core.pdf_handler import PDFHandler; print(PDFHandler().get_page_count('테스트.pdf'))"
    Expected Result: 정수 출력
    Evidence: .sisyphus/evidence/task-4-korean.txt
  ```

  **Commit**: YES
  - Message: `feat(core): implement PDF handler with pypdf`
  - Files: `core/pdf_handler.py`

- [x] 5. 프리셋 저장/로드

  **What to do**:
  - `core/preset.py` 생성
  - JSON 기반 프리셋:
    ```python
    class Preset:
        def save(path: str, files: list[dict], syntax: str) -> None
        def load(path: str) -> dict
    ```
  - 프리셋 JSON 구조:
    ```json
    {
      "version": "1.0",
      "files": [
        {"path": "./doc.pdf", "pages": "1-5,7"}
      ],
      "syntax": "doc.pdf:1-5,7"
    }
    ```
  - 상대 경로 사용 (프리셋 파일 기준)

  **Must NOT do**:
  - 절대 경로 저장 금지

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: JSON 직렬화 단순 작업
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 4, 6, 7)
  - **Blocks**: Task 10
  - **Blocked By**: Task 1

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 프리셋 저장
    Tool: Bash
    Steps:
      1. python -c "
         from core.preset import Preset
         p = Preset()
         p.save('test_preset.json', [{'path': './a.pdf', 'pages': '1-3'}], 'a.pdf:1-3')
         print('Saved')"
      2. cat test_preset.json
    Expected Result: JSON 파일에 files, syntax 포함
    Evidence: .sisyphus/evidence/task-5-save.txt

  Scenario: 프리셋 로드
    Tool: Bash
    Steps:
      1. python -c "
         from core.preset import Preset
         data = Preset().load('test_preset.json')
         print(data['syntax'])"
    Expected Result: a.pdf:1-3
    Evidence: .sisyphus/evidence/task-5-load.txt
  ```

  **Commit**: YES
  - Message: `feat(core): implement preset save/load`
  - Files: `core/preset.py`

- [x] 6. GUI 메인 윈도우 쉘

  **What to do**:
  - `gui/app.py` 생성
  - `main.py` 생성 (진입점)
  - 메인 윈도우 레이아웃:
    ```
    +------------------------------------------+
    |  [파일 추가]  [프리셋 저장] [프리셋 로드]   |
    +------------------------------------------+
    |  파일 리스트    |      미리보기 패널       |
    |  (좌측 30%)    |      (우측 70%)         |
    +------------------------------------------+
    |  페이지 범위 입력: [________________]     |
    +------------------------------------------+
    |  [병합하기]                    [진행률]   |
    +------------------------------------------+
    ```
  - 윈도우 크기: 1200x800 (constants.py 참조)
  - 스레드 안전 구조 준비

  **Must NOT do**:
  - 실제 기능 구현 금지 (쉘만)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: UI 레이아웃 설계
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 4, 5, 7)
  - **Blocks**: Tasks 8, 9, 10
  - **Blocked By**: Tasks 1, 3

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 앱 실행 및 윈도우 표시
    Tool: interactive_bash (tmux)
    Preconditions: X11 또는 headless 환경
    Steps:
      1. tmux new-session -d -s test "python main.py"
      2. sleep 2
      3. tmux capture-pane -t test -p
    Expected Result: 앱이 실행됨 (에러 없음)
    Evidence: .sisyphus/evidence/task-6-window.txt

  Scenario: 윈도우 구조 확인 (코드 리뷰)
    Tool: Bash
    Steps:
      1. grep -E "Frame|Button|Label" gui/app.py
    Expected Result: Frame, Button, Label 위젯 사용 확인
    Evidence: .sisyphus/evidence/task-6-widgets.txt
  ```

  **Commit**: YES
  - Message: `feat(gui): create main window shell`
  - Files: `gui/app.py, main.py`

- [x] 7. PDF 미리보기 렌더링

  **What to do**:
  - `gui/preview.py` 생성
  - pypdfium2로 PDF 페이지를 이미지로 렌더링
  - 썸네일 크기: 150x200 (constants.py)
  - 기능:
    ```python
    class PreviewPanel(ttk.Frame):
        def load_pdf(path: str) -> None
        def show_page(page_num: int) -> None
        def get_thumbnail(path: str, page: int) -> ImageTk.PhotoImage
    ```
  - 캐싱: 렌더링된 썸네일 메모리 캐시
  - 백그라운드 스레드에서 렌더링 (UI 블로킹 방지)

  **Must NOT do**:
  - 동기 렌더링 금지 (UI 프리징)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: pypdfium2 통합, 스레딩 처리
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 4, 5, 6)
  - **Blocks**: Tasks 8, 10
  - **Blocked By**: Task 1

  **References**:
  - pypdfium2 렌더링: https://pypdfium2.readthedocs.io/en/stable/python_api.html

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: PDF 페이지 렌더링
    Tool: Bash
    Steps:
      1. python -c "
         import pypdfium2 as pdfium
         from PIL import Image
         pdf = pdfium.PdfDocument('tests/fixtures/sample.pdf')
         page = pdf[0]
         bitmap = page.render(scale=1)
         img = bitmap.to_pil()
         img.save('preview_test.png')
         print('Size:', img.size)"
    Expected Result: Size: (width, height) 출력, preview_test.png 생성
    Evidence: .sisyphus/evidence/task-7-render.png

  Scenario: PreviewPanel 임포트 확인
    Tool: Bash
    Steps:
      1. python -c "from gui.preview import PreviewPanel; print('OK')"
    Expected Result: OK
    Evidence: .sisyphus/evidence/task-7-import.txt
  ```

  **Commit**: YES
  - Message: `feat(gui): implement PDF preview with pypdfium2`
  - Files: `gui/preview.py`

- [x] 8. 파일 리스트 위젯 (드래그앤드롭)

  **What to do**:
  - `gui/file_list.py` 생성
  - ttk.Treeview 기반 파일 리스트
  - 기능:
    ```python
    class FileListWidget(ttk.Frame):
        def add_file(path: str) -> None
        def remove_selected() -> None
        def get_files() -> list[str]
        def move_up() / move_down() -> None  # 또는 드래그 바인딩
    ```
  - 표시 정보: 파일명, 페이지 수, 크기
  - 드래그앤드롭으로 순서 변경 (리스트 내 재정렬)
  - 외부 파일 드롭 (탐색기에서 드래그)

  **Must NOT do**:
  - 복잡한 외부 라이브러리 사용 금지 (tkinterdnd2 선택적)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: UI 인터랙션, 드래그앤드롭
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 3 (with Tasks 9)
  - **Blocks**: Task 10
  - **Blocked By**: Tasks 6, 7

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 파일 추가 및 리스트 표시
    Tool: Bash
    Steps:
      1. python -c "
         import tkinter as tk
         from gui.file_list import FileListWidget
         root = tk.Tk()
         fl = FileListWidget(root)
         fl.add_file('tests/fixtures/sample.pdf')
         print('Files:', fl.get_files())"
    Expected Result: Files: ['tests/fixtures/sample.pdf']
    Evidence: .sisyphus/evidence/task-8-addfile.txt

  Scenario: 파일 순서 변경
    Tool: Bash
    Steps:
      1. python -c "
         import tkinter as tk
         from gui.file_list import FileListWidget
         root = tk.Tk()
         fl = FileListWidget(root)
         fl.add_file('a.pdf')
         fl.add_file('b.pdf')
         fl.move_down(0)  # a를 아래로
         print(fl.get_files())"
    Expected Result: ['b.pdf', 'a.pdf']
    Evidence: .sisyphus/evidence/task-8-reorder.txt
  ```

  **Commit**: YES
  - Message: `feat(gui): implement file list with drag-drop`
  - Files: `gui/file_list.py`

- [x] 9. 페이지 범위 입력 위젯

  **What to do**:
  - `gui/syntax_input.py` 생성
  - 페이지 범위 입력 필드:
    ```python
    class SyntaxInput(ttk.Frame):
        def get_syntax() -> str
        def set_syntax(syntax: str) -> None
        def validate() -> bool  # 문법 유효성 검사
    ```
  - 실시간 문법 검증 (입력 시 빨간색/초록색 테두리)
  - 자동완성 힌트 (선택적)
  - core/parser.py 연동

  **Must NOT do**:
  - 복잡한 IDE 기능 금지

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: UI 위젯, 입력 검증
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 3 (with Task 8)
  - **Blocks**: Task 10
  - **Blocked By**: Tasks 2, 6

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 문법 입력 및 검증
    Tool: Bash
    Steps:
      1. python -c "
         import tkinter as tk
         from gui.syntax_input import SyntaxInput
         root = tk.Tk()
         si = SyntaxInput(root)
         si.set_syntax('doc.pdf:1-3')
         print('Valid:', si.validate())"
    Expected Result: Valid: True
    Evidence: .sisyphus/evidence/task-9-validate.txt

  Scenario: 잘못된 문법 감지
    Tool: Bash
    Steps:
      1. python -c "
         import tkinter as tk
         from gui.syntax_input import SyntaxInput
         root = tk.Tk()
         si = SyntaxInput(root)
         si.set_syntax('invalid syntax')
         print('Valid:', si.validate())"
    Expected Result: Valid: False
    Evidence: .sisyphus/evidence/task-9-invalid.txt
  ```

  **Commit**: YES
  - Message: `feat(gui): implement syntax input widget`
  - Files: `gui/syntax_input.py`

- [x] 10. 전체 통합 + 병합 플로우

  **What to do**:
  - `gui/app.py` 업데이트
  - 전체 워크플로우 연결:
    1. 파일 추가 → FileListWidget에 표시
    2. 파일 선택 → PreviewPanel에 미리보기
    3. 페이지 범위 입력 → SyntaxInput 검증
    4. 병합 버튼 → PDFHandler.merge_pdfs 호출
    5. 저장 대화상자 → 결과 PDF 저장
  - 프로그레스바 표시 (병합 중)
  - 프리셋 저장/로드 버튼 연결
  - 백그라운드 스레드에서 병합 실행

  **Must NOT do**:
  - 메인 스레드에서 병합 금지 (UI 프리징)

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: 복잡한 통합 작업, 스레딩
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Tasks 11, 12
  - **Blocked By**: Tasks 4, 5, 8, 9

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 전체 병합 플로우 (E2E)
    Tool: interactive_bash (tmux) 또는 headless
    Preconditions: tests/fixtures/sample.pdf 존재
    Steps:
      1. 앱 실행
      2. 파일 추가 (sample.pdf)
      3. 페이지 범위 입력: sample.pdf:1-2
      4. 병합 버튼 클릭
      5. output.pdf로 저장
    Expected Result: output.pdf 생성, 2페이지
    Evidence: .sisyphus/evidence/task-10-e2e.txt

  Scenario: 프리셋 저장/로드
    Tool: Bash (스크립트 기반 테스트)
    Steps:
      1. 파일 추가 후 프리셋 저장
      2. 앱 재시작
      3. 프리셋 로드
      4. 파일 리스트 확인
    Expected Result: 저장된 파일 목록 복원
    Evidence: .sisyphus/evidence/task-10-preset.txt
  ```

  **Commit**: YES
  - Message: `feat: integrate all components and merge flow`
  - Files: `gui/app.py`

- [x] 11. 오류 처리 + UX 다듬기

  **What to do**:
  - 에러 핸들링:
    - 파일 없음 → 친절한 메시지
    - 손상된 PDF → 에러 다이얼로그
    - 암호화 PDF → 비밀번호 입력 다이얼로그
    - 디스크 공간 부족 → 경고
  - UX 개선:
    - 버튼 상태 (비활성화 when 파일 없음)
    - 툴팁 추가
    - 키보드 단축키 (Ctrl+O 파일 열기, Ctrl+S 저장)
    - 최근 파일 목록 (선택적)

  **Must NOT do**:
  - 과도한 기능 추가 금지

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: 다양한 에러 케이스 처리
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential (after Task 10)
  - **Blocks**: Task 12
  - **Blocked By**: Task 10

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: 손상된 PDF 에러 처리
    Tool: Bash
    Preconditions: 손상된 PDF 파일 생성
    Steps:
      1. echo "not a pdf" > corrupt.pdf
      2. 앱에서 corrupt.pdf 로드 시도
    Expected Result: 에러 다이얼로그 표시, 앱 크래시 안함
    Evidence: .sisyphus/evidence/task-11-corrupt.txt

  Scenario: 암호화 PDF 비밀번호 입력
    Tool: Bash
    Preconditions: 암호화된 PDF 필요
    Steps:
      1. 암호화된 PDF 로드
      2. 비밀번호 입력 다이얼로그 표시 확인
      3. 올바른 비밀번호 입력 시 로드 성공
    Expected Result: 비밀번호 입력 후 PDF 로드됨
    Evidence: .sisyphus/evidence/task-11-password.txt
  ```

  **Commit**: YES
  - Message: `fix: add error handling and UX improvements`
  - Files: `gui/app.py, gui/file_list.py, gui/preview.py`

- [x] 12. PyInstaller 빌드 + 검증

  **What to do**:
  - `build.spec` 생성 (PyInstaller 설정)
  - 빌드 명령: `pyinstaller build.spec`
  - 포함 항목:
    - 모든 Python 모듈
    - pypdfium2 바이너리 (자동 번들)
    - 아이콘 (선택적)
  - 출력: `dist/pdf_merge.exe` (Windows)
  - 검증: 다른 PC에서 실행 테스트

  **Must NOT do**:
  - 불필요한 파일 번들 금지
  - 디버그 모드 빌드 금지

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: PyInstaller 설정 및 빌드
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential (after Task 11)
  - **Blocks**: F1-F4
  - **Blocked By**: Tasks 10, 11

  **References**:
  - PyInstaller 문서: https://pyinstaller.org/en/stable/

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: exe 빌드 성공
    Tool: Bash
    Steps:
      1. pip install pyinstaller
      2. pyinstaller build.spec
      3. ls dist/
    Expected Result: pdf_merge.exe (또는 pdf_merge) 존재
    Evidence: .sisyphus/evidence/task-12-build.txt

  Scenario: exe 실행 테스트
    Tool: Bash
    Steps:
      1. ./dist/pdf_merge --help 또는 실행
    Expected Result: 앱 실행됨 (에러 없음)
    Evidence: .sisyphus/evidence/task-12-run.txt
  ```

  **Commit**: YES
  - Message: `build: add PyInstaller spec and build exe`
  - Files: `build.spec`

---

## Final Verification Wave (MANDATORY — after ALL implementation tasks)

> 4 review agents run in PARALLEL. ALL must APPROVE. Present consolidated results to user and get explicit "okay" before completing.

- [ ] F1. **Plan Compliance Audit** — `oracle`
  Read the plan end-to-end. For each "Must Have": verify implementation exists. For each "Must NOT Have": search codebase for forbidden patterns. Check evidence files exist.
  Output: `Must Have [N/N] | Must NOT Have [N/N] | Tasks [N/N] | VERDICT: APPROVE/REJECT`

- [ ] F2. **Code Quality Review** — `unspecified-high`
  Run linter + type check. Review all files for: `# type: ignore`, empty catches, print statements in prod, unused imports.
  Output: `Lint [PASS/FAIL] | Files [N clean/N issues] | VERDICT`

- [ ] F3. **Real Manual QA** — `unspecified-high`
  Start app, load PDF, test preview, test merge, test preset save/load. Capture screenshots.
  Output: `Scenarios [N/N pass] | VERDICT`

- [ ] F4. **Scope Fidelity Check** — `deep`
  For each task: verify implementation matches spec. Check no scope creep.
  Output: `Tasks [N/N compliant] | VERDICT`

---

## Commit Strategy

| Task | Commit Message | Files |
|------|----------------|-------|
| 1 | `chore: init project structure and dependencies` | requirements.txt, all __init__.py |
| 2 | `feat(core): implement page range parser` | core/parser.py |
| 3 | `feat(utils): add constants and config` | utils/constants.py |
| 4 | `feat(core): implement PDF handler with pypdf` | core/pdf_handler.py |
| 5 | `feat(core): implement preset save/load` | core/preset.py |
| 6 | `feat(gui): create main window shell` | gui/app.py, main.py |
| 7 | `feat(gui): implement PDF preview with pypdfium2` | gui/preview.py |
| 8 | `feat(gui): implement file list with drag-drop` | gui/file_list.py |
| 9 | `feat(gui): implement syntax input widget` | gui/syntax_input.py |
| 10 | `feat: integrate all components and merge flow` | gui/app.py |
| 11 | `fix: add error handling and UX improvements` | multiple |
| 12 | `build: add PyInstaller spec and build exe` | build.spec |

---

## Success Criteria

### Verification Commands
```bash
# 앱 실행 테스트
python main.py  # Expected: GUI 창 표시

# 의존성 확인
pip list | grep -E "pypdf|pypdfium2"  # Expected: 둘 다 설치됨

# 빌드 확인
ls dist/pdf_merge.exe  # Expected: 파일 존재
```

### Final Checklist
- [ ] 모든 "Must Have" 기능 구현됨
- [ ] 모든 "Must NOT Have" 항목 없음
- [ ] GUI가 정상 동작함
- [ ] 한글 파일명 지원됨
- [ ] .exe 파일 독립 실행 가능
