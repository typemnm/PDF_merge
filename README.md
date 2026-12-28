<p align="center">
  <img src="assets/icon.png" alt="PDF Merge 아이콘" width="96">
</p>

<h1 align="center">PDF Merge</h1>

<p align="center">
  여러 PDF와 이미지에서 <b>원하는 페이지만 골라</b> 하나의 PDF로 합치는 데스크톱 앱
</p>

<p align="center">
  <img alt="version" src="https://img.shields.io/badge/version-2.0.0-D97757">
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="ui" src="https://img.shields.io/badge/UI-PySide6%20(Qt)-41CD52?logo=qt&logoColor=white">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey">
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="PDF Merge 메인 화면" width="860">
</p>

## 목차

- [주요 기능](#주요-기능)
- [시작하기](#시작하기)
- [사용법](#사용법)
- [페이지 범위 문법](#페이지-범위-문법)
- [Windows 실행 파일 만들기](#windows-실행-파일-만들기)
- [개발](#개발)
- [라이선스](#라이선스)

## 주요 기능

- **페이지 단위 병합** — `보고서.pdf:1-5,7 + 부록.pdf:2-4`처럼 한 줄로 적으면 적은 순서대로 합쳐집니다.
- **이미지도 한 페이지로** — JPG, PNG, BMP, TIFF, GIF, WebP 이미지를 PDF 페이지로 변환해 함께 합칩니다.
- **미리보기** — 파일을 선택하면 페이지를 크게 보여 주고, `‹ ›` 버튼으로 넘겨 가며 페이지 번호를 확인할 수 있습니다.
- **입력 즉시 문법 검사** — 범위를 입력하는 동안 올바른지 바로 표시합니다.
- **범위 자동 입력** — 파일을 선택하면 전체 범위가 채워집니다. 목록의 파일을 미리보기로 끌어다 놓거나, 체크한 뒤 "범위에 추가"를 누르면 범위 끝에 이어 붙습니다.
- **페이지 크기 통일** — 원본 유지, A4·A3·A5·Letter·Legal, 또는 첫 페이지 크기에 맞춤.
- **프리셋** — 자주 쓰는 파일 목록과 범위를 JSON으로 저장하고 불러옵니다.
- **끌어다 놓기** — 탐색기에서 파일을 창으로 끌어다 놓아 추가합니다.
- **첫 실행 가이드** — 처음 켜면 사용법을 안내하고, `?` 버튼으로 언제든 다시 볼 수 있습니다.

## 시작하기

Python 3.10 이상이 필요합니다.

```bash
git clone https://github.com/typemnm/PDF_merge.git
cd PDF_merge

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python main.py
```

> **Linux / WSL**: 한글 글꼴이 설치돼 있지 않으면 글자가 깨져 보입니다. Noto Sans CJK 같은 한글 글꼴을 먼저 설치하세요.

Python 없이 쓰려면 [Windows 실행 파일](#windows-실행-파일-만들기)을 만들어 사용하세요.

## 사용법

<img src="docs/guide.png" alt="사용 가이드" width="420" align="right">

1. **파일 추가** — `+ 파일 추가`(<kbd>Ctrl</kbd>+<kbd>O</kbd>)를 누르거나 파일을 창으로 끌어다 놓습니다.
2. **미리보기로 확인** — 목록에서 파일을 선택하고 필요한 페이지 번호를 확인합니다.
3. **페이지 범위 입력** — 아래 입력창에 [문법](#페이지-범위-문법)에 맞춰 적습니다.
4. **병합하기** — 페이지 크기를 고르고 `병합하기`를 누른 뒤 저장 위치를 정합니다.

### 단축키

| 키 | 동작 |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | 파일 추가 |
| <kbd>Ctrl</kbd>+<kbd>S</kbd> | 병합하기 |
| <kbd>Enter</kbd> (입력창) | 병합하기 |
| <kbd>Delete</kbd> (파일 목록) | 선택한 파일을 목록에서 제거 |

목록의 파일은 끌어서, 또는 `↑` `↓` 버튼으로 순서를 바꿀 수 있습니다.

<br clear="right">

## 페이지 범위 문법

`파일명:페이지` 묶음을 `+`로 이어 붙입니다. 결과 PDF는 **적은 순서대로** 만들어집니다.

```text
표지.png:1 + 보고서.pdf:1-5,7 + 부록.pdf:2-4
```

| 표기 | 의미 | 예 |
| --- | --- | --- |
| `N` | 한 페이지 | `doc.pdf:3` |
| `A-B` | A쪽부터 B쪽까지 | `doc.pdf:1-5` |
| `,` | 여러 개 나열 | `doc.pdf:1-5,7,10-12` |
| `+` | 다음 파일 이어 붙이기 | `a.pdf:1-2 + b.pdf:3` |

- 페이지 번호는 1부터 시작합니다.
- 파일명은 목록에 표시된 이름과 같아야 합니다.
- 이미지 파일은 `이미지.png:1`처럼 1쪽으로 적습니다.
- `5-1`처럼 거꾸로 된 범위는 오류입니다.
- 파일명에 `+`나 `:`가 들어 있으면 구분 기호로 해석되므로 사용할 수 없습니다.

## Windows 실행 파일 만들기

Windows에서 저장소 폴더의 `build.bat`을 실행하면 PyInstaller로 단일 실행 파일을 만듭니다.

```bat
build.bat
```

결과물은 `dist\pdf_merge.exe`(약 50MB)이며, Python이 없는 PC에서도 실행됩니다. 서명되지 않은 파일이라 처음 실행할 때 SmartScreen 경고가 나타날 수 있습니다.

> 빌드 설정([build.spec](build.spec))은 Pillow의 WebP·AVIF 모듈을 제외합니다. 실행 파일에서는 WebP 이미지를 읽지 못할 수 있습니다.

## 개발

### 테스트

```bash
pip install pytest
python -m pytest tests
```

GUI 테스트는 화면 없이(`QT_QPA_PLATFORM=offscreen`) 실행됩니다.

### 프로젝트 구조

```text
PDF_merge/
├── main.py              # 진입점
├── core/                # UI와 무관한 로직
│   ├── parser.py        #   페이지 범위 문법 해석
│   ├── pdf_handler.py   #   병합, 이미지 변환, 암호화 확인
│   └── preset.py        #   프리셋 저장·불러오기
├── gui/                 # PySide6 화면
│   ├── app.py           #   메인 창
│   ├── file_list.py     #   파일 목록
│   ├── preview.py       #   페이지 미리보기
│   ├── composer.py      #   범위 입력·병합 카드
│   ├── guide.py         #   사용 가이드
│   └── theme.py         #   색상·글꼴·스타일
├── utils/constants.py   # 버전, 지원 확장자, 용지 크기
├── assets/              # 앱 아이콘 (svg 원본, png, ico)
├── tests/               # pytest 테스트
├── build.bat            # Windows 빌드 스크립트
└── build.spec           # PyInstaller 설정
```

### 사용한 라이브러리

| 라이브러리 | 용도 |
| --- | --- |
| [PySide6](https://doc.qt.io/qtforpython-6/) | 사용자 인터페이스 |
| [pypdf](https://github.com/py-pdf/pypdf) | PDF 읽기·병합 |
| [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) | 미리보기 렌더링 |
| [Pillow](https://github.com/python-pillow/Pillow) | 이미지 처리 |

## 라이선스

아직 라이선스가 지정되지 않았습니다.
