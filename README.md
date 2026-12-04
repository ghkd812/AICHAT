# 🤖 내 AI 챗봇 (Hazel)

사내 IT 담당자를 위한 개인용 AI 어시스턴트입니다.
OpenAI API 기반으로 구축되었으며 Streamlit으로 웹 UI를 제공합니다.

---

## 주요 기능

### 대화 관리
- 대화 세션 생성 / 삭제 / 목록 조회 (첫 메시지를 보낼 때 대화가 저장됨)
- 첫 메시지로 대화 제목 자동 생성
- 사용자별 대화 기록 분리 저장
- 대화 검색: 제목과 내용으로 모든 대화(프로젝트 포함) 검색

### 프로젝트
- 사이드바에서 프로젝트를 만들고 관련 대화를 프로젝트별로 모아 관리
- 프로젝트 지침: 해당 프로젝트의 모든 대화에 배경·규칙이 자동 적용
- 프로젝트 삭제 시 대화는 '최근 대화'로 이동 (삭제되지 않음)

### 홈 화면 작업 카드
- 문서 작성 / 데이터 분석 / 딥리서치 / 이미지 생성 / 회의록 작성 / 코드 작성
- 카드를 고르면 해당 작업에 맞는 답변 형식과 처리 방식(검색, 이미지 생성 등)이 적용됨

### 메모리 · 도구
- 메모리: 내 역할·선호 형식 등을 저장하면 모든 대화에서 참고
- 입력창 도구: 🌐 웹 검색 / 🧠 깊게 생각(추론 강도 high) / 📚 문서 참고(파일 보관함 RAG)
- 상단 ⚙ 설정: 모델, 추론 강도, 답변 길이, 검색 옵션, 대화별 Agent 역할

### 인증
- 아이디/비밀번호 로그인 (SHA-256 해시 저장)
- `users.json` 기반 계정 관리
- 로그인 상태 세션 유지 및 로그아웃

### AI 모델 선택
| 모델 | 특징 |
|------|------|
| `gpt-4o-mini` | 빠르고 저렴한 범용 모델 |
| `gpt-4.1-mini` | 균형잡힌 성능 (기본값) |
| `gpt-4.1` | 고성능 범용 모델 |
| `gpt-5.4` | GPT-5 계열 범용 모델 |
| `gpt-6.2-sol` | 최신 모델, 성능·비용 균형 (추론 강도 조절, 스트리밍) |
| `gpt-6.2-astra` | 최신 최고 성능 모델 (추론 강도 조절, 스트리밍) |
| `o4-mini` / `o3` | 복잡한 추론이 필요한 작업용 (추론 모델) |

- 답변 길이 조절: 짧게 / 보통 / 자세히
- 스트리밍 응답 (실시간 타이핑 효과)

### 파일 첨부 및 분석
지원 파일 형식:

| 유형 | 확장자 |
|------|--------|
| 문서 | PDF, DOCX, TXT |
| 스프레드시트 | XLSX, XLS, CSV |
| 프레젠테이션 | PPTX |
| 이미지 | PNG, JPG, JPEG, WebP |

- Excel / CSV 파일 미리보기 (시트별)
- 이미지 파일 미리보기

### 이미지 분석 (Vision)
- 이미지를 직접 AI에 전달하여 판독
- 여권, 비자, 신분증, 계약서, 문서 캡처 분석 특화
- 주요 추출 정보: 이름, 여권번호, 국적, 생년월일, 발급일, 만료일, 비자 종류, 체류기간

### 구조화 결과 자동 처리
- AI 답변에서 JSON 블록 또는 마크다운 표 자동 감지
- DataFrame으로 변환 후 테이블 표시
- Excel 파일로 즉시 다운로드 가능

### 코드 블록 처리
- 답변 내 코드 블록 자동 추출 및 하이라이팅
- 코드 파일 저장 다운로드 버튼 제공

### 검색 기능
- **네이버 검색 API**: 로컬 정보 검색, 이미지 검색
- **OpenAI 웹 검색**: 최신 정보 실시간 검색

### 이미지 생성
- DALL-E 기반 이미지 생성 기능

### MongoDB 연동
- MongoDB Atlas를 통한 대화 기록 영구 저장
- **RAG (Retrieval-Augmented Generation)**: MongoDB Atlas Vector Search 기반 문서 Q&A

### 기타
- 토큰 사용량 및 비용 표시
- 대화 내용 검색 기능
- 모바일 대응 UI (사이드바 토글)

---

## 기술 스택

| 항목 | 내용 |
|------|------|
| UI 프레임워크 | Streamlit |
| AI API | OpenAI (GPT-6.2, GPT-4.1, o4-mini, o3, gpt-image-1) |
| 검색 | Naver Search API, OpenAI Web Search |
| DB | MongoDB Atlas (Vector Search 포함) |
| 인증 | SHA-256 해시 / users.json |
| 주요 라이브러리 | pandas, pypdf, python-pptx, python-docx, pymongo |

---

## 설치 및 실행

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정
```bash
OPENAI_API_KEY=sk-...
NAVER_CLIENT_ID=...
NAVER_CLIENT_SECRET=...
MONGODB_URI=mongodb+srv://...
```

### 3. 계정 등록
`users.json` 파일에 사용자 추가:
```json
[
  {
    "username": "admin",
    "password_hash": "<SHA-256 해시값>"
  }
]
```

### 4. 실행
```bash
streamlit run app.py
```

---

## 주의사항
- 사내 전용 프라이빗 서비스입니다.
- `users.json`은 절대 공개 저장소에 커밋하지 마세요.
- API 키는 반드시 환경변수 또는 Streamlit secrets로 관리하세요.

## 샘플이미지

### 기본 채팅 화면
<img width="1646" height="1148" alt="image" src="https://github.com/user-attachments/assets/e2227442-9103-490f-86ac-6654dacf711e" />
###  html + css 시안 전달 화면
<img width="1091" height="1107" alt="image" src="https://github.com/user-attachments/assets/dd60d398-8546-410d-9e9a-630bc0d0ab3b" />
### RAG 모드 - 문서 인덱싱 후 문서 기반 답
<img width="1603" height="1087" alt="image" src="https://github.com/user-attachments/assets/387ece39-4cab-4e9c-9d30-1ca73828fde2" />
### NAVER API & OPENAI WEB SEARCH API 활용
<img width="1008" height="1142" alt="image" src="https://github.com/user-attachments/assets/47489705-076a-490b-ae33-0b9896840fea" />



