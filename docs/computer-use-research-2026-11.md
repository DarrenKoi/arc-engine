# Computer-use 자동화 최신 동향 조사

2026-11-27 · Claude + Codex 공동 조사 · 2026-11-28 원문 대조 후 수정(논문별 해설은 `docs/reference/`)

## 요약

- **운영 자동화의 정답은 하이브리드다.** 검증된 경로는 결정론적으로 재생하고(GPA 는 약 10배 빠름, EchoPath 는 토큰 90% 이상 감소), 모델은 화면이 달라진 단계에서만 부른다.
- **분기점은 규칙/CV → 닫힌 VLM 질문 → 독립 verifier → 사람 순으로 처리한다.** 모델 자기보고 자신도는 약한 신호다. GUI agent 는 실패한 과제의 대부분을 "완료했다"고 선언하며 끝낸다(VLAA-GUI, 100 스텝 예산에서 86% 이상).
- **try-and-error 최적점 탐색은 자동화된다. 단, LLM 혼자서는 아니다.** 성공 사례(TEM Agent, 자율 실험실, GPTuner)는 모두 LLM 이 제안하고 결정론적 함수가 채점하며 제한된 도구가 실행하는 식으로 일을 나눈다. 모델은 스스로 다시 시도하지 않으므로 루프는 코드가 돌린다. GUI 만으로 장비를 장기간 무인 튜닝한 공개 사례는 찾지 못했다.
- **Anthropic:** 베타 도구(2024-10)에서 17개 member tool 로 된 표준 toolset(2026-08)으로 왔다. zoom 이 기본이고 고해상도 입력을 받는다. 제품(Cowork/Claude Code)은 connector 를 먼저 쓰고 화면은 마지막에 쓴다.
- **OpenAI:** 전용 CUA/Operator 에서 범용 모델의 기본 능력(GPT-5.4 이후)으로 옮겨 갔고, 사용 표면은 Codex/Work 로 모았다. 벤치에 작업당 비용을 같이 공개하기 시작했다.
- 두 회사 모두 벤치를 OSWorld 2.x 로 옮기면서 2026년 수치는 평가 설정이 같은 것끼리만 비교할 수 있다.
- **오픈소스 도구는 접근성 트리(ref)를 먼저 쓴다.** Vercel agent-browser·agent-desktop, Playwright MCP 는 요소에 ref 를 붙여 모델 없이 클릭한다. OpenAdapt 는 녹화를 결정적 프로그램으로 컴파일해 정상 경로의 모델 호출을 0회로 만든다. arc-engine 과 가장 가까운 설계다.
- **사내 조건(vLLM, 소형 VLM, 낮은 latency)에서는 계획을 workflow.json 이 맡고 모델은 단계 하나의 grounding 과 분기 판정만 맡는다.** 후보는 MAI-UI·UI-Venus-1.5·GUI-Owl-1.5 의 2B~8B Instruct 다. latency 는 호출 수 줄이기, thinking 끄기, ROI 입력, 짧은 히스토리 순으로 줄인다.
- **한계:** 장기 자율 수행, 성공 착각, 비결정성, 구조 없는 화면, 물리 장비 안전은 현재 기술로 풀리지 않았다. 루프·검증·안전은 코드가 맡아야 한다.
- 단서: 상당수가 2026년 하반기 프리프린트이고 수치는 저자·공급사 보고값이다. 독립 재현은 하지 않았다.

## 1. 최신 사례: 실제 자동화에서는 어떻게 최적화하나

아래 사례는 모두 매 실행마다 VLM 이 화면을 처음부터 보고 판단하는 방식을 운영에서 쓰지 않는다. 한 번 검증된 경로는 결정론적으로 재생하고 모델은 처음 보는 상황에서만 부른다.

| 사례 | 방식 | 측정값 | 성격 |
| --- | --- | --- | --- |
| GPA (Salesforce AI Research, 2026-04) | 시연 1회로 workflow 를 만들고, 실행 시 현재 화면의 UI graph 에서 시연 때의 대상 요소를 찾아 로컬에서 결정론적으로 실행 | 데스크톱 16개 과제 파일럿에서 성공률 100%, Gemini computer-use 기준선보다 평균 약 10배 빠름 | 소규모 파일럿 |
| EchoPath (arXiv 2609.16635, 프리프린트) | 검증된 궤적을 전제조건이 붙은 호출 가능한 메모리로 저장. 재생할 때 저장된 클릭 좌표를 현재 화면에 다시 맞추고 선언된 입력만 바꿔 넣음. 애매한 단계만 제한된 grounding 복구나 새 계획으로 넘김 | median token 비용 90% 이상 감소, 실행 시간 약 60% 감소. 기준선은 논문에 명시돼 있지 않다(Table 1 로 계산하면 Synapse 대비 토큰 약 96.5%, 시간 약 59.6%). 재생에도 median 2만\~3만 토큰을 쓴다 | 학술 |
| Activity Frames (arXiv 2608.05784) | 로컬 레코더의 입력 이벤트, 접근성 트리, OCR 텍스트를 결정론적으로 컴파일해 agent 메모리로 쓴다. 반복 루틴 재생은 PoC 수준이다(입력이 프레임이 아니어서 arc-engine 과 전제가 다름) | 하루치 컨텍스트 86배 축소(126,812 → 1,469 토큰), QA 정확도 98.4%. 라이브 재생은 2단계 루틴 1건 | 학술, 저자 1명 코퍼스 |
| Stagehand / Browserbase 캐싱 | 첫 실행만 LLM 을 부르고 이후는 캐시 결과를 재사용 | 이후 실행의 추가 LLM 비용 0 | 상용, 브라우저 한정 |
| RPA + agent 하이브리드 (UiPath, 업계 정리 글) | 안정적이고 반복량이 많은 경로는 RPA 가 맡음. 모르는 화면을 만나면 사람 대기열 대신 agent 로 넘김 | 업체 자체 발표 수치만 있음 | 실무 |
| Claude Cowork 의 computer use (2026-03-23) | "가장 정밀한 도구부터" 쓴다. connector(Slack, Calendar 등)가 있으면 그걸 쓰고, 없을 때만 화면을 조작함. 공식 글도 "화면을 통한 작업은 직접 연동보다 느리다"고 적음 | - | 제품 |

시스템 서베이(arXiv 2609.02309)는 최적화 축을 넷으로 나눈다. 관측 비용(텍스트 관측 축소, 영역 집중 지각, 파싱 보강), 메모리와 컨텍스트 갱신 비용, 행동 수와 복구 가능성, planner/runtime 오버헤드다.

**arc-engine 에 대응시키면** `녹화 -> workflow.json -> 재생` 구조는 GPA·EchoPath 계열에 해당한다. 빠진 것은 EchoPath 의 "재생 시 좌표 재조준, 애매하면 모델로" 단계다. 들어갈 자리는 지금의 confirm 게이트지만 그대로 가져올 수는 없다. EchoPath 의 단계 복구는 VLM 이 낸 좌표를 바로 클릭하므로, arc-engine 에서는 그 뒤에 CV 확정과 OCR 확인을 붙여야 한다.

## 2. 판단이 필요한 분기점에서는 어떻게 쓰나

운영 제품과 최근 연구가 쓰는 분기 처리는 네 가지 패턴으로 정리된다.

**(1) 명시적 트리거로 멈추고 사람에게 넘긴다.** Microsoft Copilot Studio 의 computer-use agent 는 확인이나 추가 정보가 필요하면 지정된 감독자에게 escalation 한다. UiPath 도 민감한 행동 전에는 승인을 받고 자신도가 낮은 예외는 사람에게 보낸다. Anthropic 문서도 "실제 결과가 따르는 결정"에는 사람 확인을 권한다. 다만 Microsoft 문서는 이 검사가 비가역 행동을 놓칠 수도 있고 필요 없는 검토를 요청할 수도 있으니, **사람 검토를 안전장치로 믿지 말라고** 적어 둔다.

**(2) 모델 자신도보다 화면 증거로 검증한다.** VLAA-GUI(arXiv 2604.21375)는 실패한 과제 중 틀린 완료 선언으로 끝난 비율(FDF)을 잰다. OSWorld 100 스텝에서는 완료 검증을 켜고도 86.2\~91.9% 였고, 15 스텝에서는 13.7\~53.7% 였다. 그래서 완료 주장을 보이는 UI 증거와 대조하는 Completeness-Aware Planner(매 스텝 자기 점검 + 완료 선언 때만 도는 별도 Judge 호출)를 둔다. 다만 Judge 가 Manager 와 같은 백본이어서 독립 검증은 아니고, 켠 뒤에도 완료 선언의 정확도는 70\~74% 다. 그러니 자기 보고 자신도는 약한 신호다. Microsoft Research 와 UW 의 사용자 연구(arXiv 2602.16844, n=12)는 사람 쪽에서 비슷한 문제를 보였다. 진행 상황을 잘 보여 주는 인터페이스를 쓴 참가자는, 틀린 출력을 맞다고 판정했을 때의 확신이 기본 인터페이스보다 높았다(7점 척도 3.64 대 4.82). 판정 정확도는 의미 있게 오르지 않았다.

**(3) 루프를 감지해 전략을 바꾼다.** 같은 VLAA-GUI 의 Loop Breaker 는 3단이다. 같은 행동이 2회 변화 없으면 상호작용 방식을 바꾸고, 같은 화면이 3회 나오면 전략을 바꾸며, 매 행동 뒤 Reflection Agent 가 유지/전환을 정한다. 루프에 빠지기 쉬운 모델에서 낭비 단계가 거의 절반으로 줄었다(4.9% → 2.8%). 다만 15 스텝 예산에서는 성공률이 오히려 6.15%p 내려갔다.

**(4) 가장 정밀한 도구를 먼저 쓴다.** Claude Cowork 는 connector → 브라우저 → 화면 순으로 내려간다. 새 앱에 들어갈 때는 항상 허락을 묻고, 일부 앱은 기본값으로 막혀 있다. 이를 분기점에 적용하면 "화면을 보고 추론"하기 전에 API·상태 파일·규칙으로 판단할 수 있는지부터 보게 된다.

분기점은 아래 순서로 처리한다.

1. 규칙·CV 로 상태를 읽을 수 있으면 모델 없이 분기한다(템플릿, OCR 텍스트, 화면 차이).
2. 읽을 수 없으면 VLM 에 "현재 상태가 어느 분기인가"만 묻는다. 닫힌 선택지 안에서 고르게 하고 자유 행동 생성은 맡기지 않는다.
3. 행동 뒤에는 독립된 verifier 가 화면 증거로 확인한다.
4. 비가역이거나 애매하면 멈추고 사람에게 넘긴다. 이 경우 사람에게는 "무엇을 보고 왜 멈추었는지"를 같이 보여준다.

## 3. 작업자의 try-and-error 최적점 탐색을 자동화할 수 있나

자동화할 수 있다. 다만 성공한 사례는 거의 모두 같은 분업을 쓴다. LLM 은 다음 후보를 제안하고 점수는 결정론적인 측정 함수가 매기며 설정 변경은 제한된 도구(API·MCP)가 한다. GUI 만으로 장비 설정을 바꾸고 측정하고 다시 탐색하는 일을 양산에서 장기간 무인으로 돌린 공개 검증은 찾지 못했다.

### 실제 장비 사례

- **TEM Agent (Berkeley Lab, npj Comput. Mater. 2026, arXiv 2511.08819).** Claude Sonnet 4.5 가 MCP 로 현미경을 제어한다. defocus 를 바꾸고 새 이미지를 찍어 밝기 표준편차를 비교하고, 지표가 나빠지면 직전 설정으로 되돌린다. BO 로 자동 초점을 잡는 도구도 따로 주었다. LLM 은 미리 정해진 도구만 쓸 수 있고 코드는 직접 쓰지 못한다. 저자들은 같은 프롬프트에서도 조작 순서가 달라졌다고 적었고, 전체 이미지를 넘기는 것보다 계산한 통계를 텍스트로 돌려주는 편이 다루기 쉬웠다고 보고했다.
- **AILA (원자힘현미경, Nat. Commun. 2025).** 정해진 설정값을 순회하며 스캔하고 자동 교정을 시연했다. 100개 과제를 3회씩 시도한 300건에서 GPT-4o 종합 오류율은 29%였고, 허용 범위를 넘어 탐침을 움직인 사례도 기록됐다.
- **LLM-3D Print (Addit. Manuf. 2025).** 카메라 영상으로 결함을 판별한 뒤 온도·속도·유량을 바꾸고 다시 관측한다. 레이어당 15\~45초가 걸렸다.
- **자율 실험실 염료 조합 (arXiv 2611.11690).** 목표 스펙트럼 3개에서 LLM agent 는 10·23·11회 만에 허용오차에 들어갔고, BO 는 목표 1·2 에 21·34회 만에 도달했고 목표 3 은 48회 안에 도달하지 못했다. 다만 조합마다 캠페인을 한 번만 돌렸고 초기 후보를 정하는 방식도 달랐다.
- **SEM 빔 조정 (arXiv 2610.11414).** 같은 문제를 LLM 없이 풀었다. 이미지 자기상관으로 지표를 만들고 BO 로 최적화했다. 측정 함수만 있으면 모델이 필수가 아니라는 반례다.

### 최적화 기법 계보

| 기법 | LLM 역할 | 점수를 매기는 주체 |
| --- | --- | --- |
| OPRO (ICLR 2024) | 지금까지의 (후보, 점수) 기록을 보고 다음 후보를 생성 | 외부 평가기 |
| LLAMBO (ICLR 2024) | BO 의 초기 후보, 대리모형, 샘플링 | BO + 실측 |
| GPTuner (PVLDB 2024) | 문서에서 설정 의미와 범위를 추출해 탐색 공간을 좁힘 | BO + DB 벤치. 최강 비교군 대비 성능 최대 약 30% 개선, 튜닝 시간 평균 16배 단축 |
| FDM 설정 LLM+BO (arXiv 2603.22118) | 진단을 보고 조정 방향 제안 | BO 가 다음 후보를 고름 |
| CAD/FEA 스텐트 (arXiv 2611.26003) | 약 1,650개 변수 중 다음 후보를 제안 | FEA. 15회 예산에서 목적 지표 32% 감소(Tosca 약 10%) |

### GUI 자체의 시행착오 능력

- **GoldiBench (arXiv 2611.31590).** 숨긴 설정값으로 만든 목표 이미지를 맞추는 과제다. 기본 GUI 경로의 L2 최고 성적은 32.7% 였다. 모델은 재시도를 네 번까지 허용해도 거의 전부 첫 렌더 뒤에 멈췄다(GPT-6.1 100%, Opus 5.5 99.8%). 프로그램 경로에서 네 라운드를 강제하고 매회 결과 이미지를 주자 통과율이 19.0% 에서 50.4% 로, 목표 대비 색차 수치까지 주자 62.2% 로 올랐다. 이 개입 수치는 GUI 경로가 아니라 프로그램 경로의 것이다. 모델이 스스로 반복하지 않으니 루프와 점수는 바깥에서 주어야 한다.
- **CADWorld (arXiv 2609.16251).** FreeCAD 200개 과제를 GUI 로 풀게 하고 결과를 실행 가능한 검사로 채점했다. 논문 본실험의 최고 agent 는 17.5%, 전문가 기준은 87.0%였다(저자 사이트의 후속 평가 최고치는 41.5%). 잘못 열린 창에서 같은 클릭을 반복하는 현상도 관찰됐다.
- **Agent Q / ExACT (2024).** MCTS 에 자기평가를 결합하고 막히면 되돌아간다. Agent Q 는 OpenTable 예약 과제에서 18.6%(미세조정 전, 탐색 없음)에서 95.4%(미세조정 + 추론 시 MCTS)까지 올랐다. 탐색 없이 미세조정만 하면 81.7% 이고, 성공 판정은 GPT-4-V 평가기가 했다. 다만 이건 행동 경로를 찾는 탐색이어서 연속 파라미터 최적화와는 성격이 다르다.

### 한계

- **비결정성.** 같은 지시에도 조작 순서가 달라진다(TEM). 현미경 agent 구성 105개로 실행 1,949건을 돌린 연구(arXiv 2608.05266)는 기존 과제 성능으로 새 과제 성능을 예측하기 어렵다고 보고했다.
- **비용과 시간.** CAD 스텐트 기준 실험은 약 35시간에 LLM 비용 약 US$19, 염료 실험은 캠페인 3개에 API 비용 US$20.83 이 들었다. 비용의 대부분은 모델보다 측정 1회의 시간과 장비 점유에서 나온다.
- **안전.** 안전은 실행 쪽 제약(설정 범위 검증, 쓰기 승인, 중단)으로 지키고 모델 지시에는 기대지 않는다(TEM, AILA 의 범위 초과 사례).

## 4. Anthropic 은 computer use 를 어떻게 발전시켜 왔나

① API 도구를 베타 단일 도구에서 표준 toolset 으로 옮겨 왔고 ② 작은 글자를 읽는 zoom 과 고해상도 입력으로 정밀도를 올렸으며 ③ 제품에서는 connector 를 화면보다 앞세우는 우선순위를 두고 있다.

| 시점 | 내용 |
| --- | --- |
| 2024-10 | Claude 3.5 Sonnet 과 함께 computer use 베타 공개. OSWorld 14.9%(차선 모델 7.7%) |
| 2025 | `computer_20250124` (베타 헤더 `computer-use-2025-01-24`). Sonnet 4.5 는 OSWorld-Verified 61.4% |
| 2025-11 | `computer_20251124` (베타 헤더 `computer-use-2025-11-24`). `zoom` 동작 추가(`enable_zoom`, 기본값 꺼짐). Opus 4.5 \~ 4.8, Sonnet 4.6, Sonnet 5 등이 사용 |
| 2026-02 | Opus 4.6 OSWorld-Verified 72.7%, Sonnet 4.6 72.5%(첫 시도 성공률, 5회 평균, 시스템 카드) |
| 2026-03-23 | Cowork / Claude Code 에 computer use 연구 프리뷰와 Dispatch(폰에서 작업 지시). connector → 브라우저 → 화면 순으로 내려가고, 새 앱에는 허락을 묻는다. Claude Code CLI 는 macOS 전용이고 대화형 세션에서만 돈다(`-p` 불가) |
| 2026-06-30 | Sonnet 5. 평가 방식을 바꾸었다(batched action 에서의 zoom 버그 수정, 턴당 토큰 16K→128K). Sonnet 4.6 점수도 78.5% 로 재산정됐다. Sonnet 5 자체 수치는 시스템 카드 81.2% |
| 2026-08 | `computer_toolset_20260801`. 베타 헤더가 없는 표준 Messages API 다. 도구 하나가 17개 member tool 로 나뉘었고(screenshot, zoom, 각종 click, drag, scroll, type, key, wait 등) zoom 이 기본으로 켜진다. batch action 은 순서대로 실행하다가 첫 실패에서 멈춘다. Claude 5.5 계열은 이 toolset 만 받는다 |
| 2026 후반 | 5.5 계열은 OSWorld 2.1 로 보고한다. OSWorld-Verified 수치와는 비교할 수 없다 |

**문서가 권하는 운영 수칙 (arc-engine 과 직접 닿는 것).**

- 해상도: 예전 모델은 긴 변 1,568px 정도, Opus 4.7 이후는 2,576px(약 3.75MP) 까지 받는다. 기준선은 1280x720 이고 1920x1080 을 넘기지 말 것. 고배율 디스플레이에서는 축소하거나 좌표를 환산해야 한다. zoom 후에도 좌표는 스크린샷 픽셀 공간 그대로다. 우리의 DPI scale 보정 계약이 다루는 문제다.
- 프롬프트: 매 단계 뒤에 스크린샷을 찍어 검증한다. 드롭다운과 스크롤은 키보드 단축키로 처리한다. 지시문을 이미지 앞에 둔다(클릭 정확도).
- effort: UI 작업에 `max` 는 피하고, 비용이 중요한 작업은 `low` 를 쓴다. thinking 을 끄는 문제는 CLAUDE.md 의 "다음 할 일"에도 올라 있다.
- 안전: 전용 VM 이나 컨테이너에서 돌리고, 도메인 허용 목록을 두며, 실제 결과가 따르는 결정에는 사람 확인을 받는다. 스크린샷에 대해서는 prompt injection 분류기가 자동으로 돈다.

※ 연도별 OSWorld 수치는 평가 방식이 두 번 바뀌었다(Verified 재산정, 2.x). 같은 표 안의 숫자만 비교해야 한다.

## 5. OpenAI 는 computer use 를 어떻게 발전시켜 왔나 (Codex 조사)

OpenAI 는 전용 모델(CUA)과 전용 제품(Operator, Atlas)으로 시작했다. 2026년에는 범용 모델(GPT-5.4 이후)의 기본 능력으로 흡수했고, 사용 표면은 Codex와 Work 로 모았다. Operator·ChatGPT agent·Atlas 는 종료됐다.

| 시점 | 내용 |
| --- | --- |
| 2025-01-23 | CUA + Operator(원격 브라우저). OSWorld 38.1%, WebArena 58.1%, WebVoyager 87.0% |
| 2025-03-11 | Responses API `computer-use-preview`. 클라이언트가 `computer_call` 을 실행하고 스크린샷을 돌려준다. 안전 점검은 `acknowledged_safety_checks` 로 승인한다 |
| 2025-05-23 | Operator 가 o3 기반 CUA 로 바뀌었다. 승인·거절이 필요한 시점을 별도 데이터로 학습했다 |
| 2025-07-17 | ChatGPT agent(Operator + deep research). 시각 브라우저, 텍스트 브라우저, 터미널, 연결 앱 중에서 골라 쓴다. WebArena 65.4% |
| 2025-10-21 | Atlas 브라우저 agent mode(macOS). 2026-08 종료 |
| 2026-02-05 | GPT-5.3-Codex OSWorld-Verified 64.7% |
| 2026-03-05 | GPT-5.4: 범용 모델 최초의 기본 computer use. 마우스·키보드 동작을 내거나 Playwright 코드를 생성한다. OSWorld-Verified 75.0% |
| 2026-04 | GPT-5.5 OSWorld-Verified 78.7%. Codex 데스크톱 백그라운드 computer use(macOS, 5월 Windows) |
| 2026-05\~08 | Codex Chrome 확장(로그인된 탭 사용), 클라우드 작업의 Take over / Return control, 내장 브라우저의 WebMCP 지원 |
| 2026-07-23 | `computer-use-preview` 종료. 이후 `tools: [{type: "computer"}]` 를 쓰고, `computer_call.actions[]` 로 묶음 동작을 낸다. 호스팅 브라우저 세션(Agents API `openai_hosted`)도 있다 |
| 2026-07\~11 | GPT-5.6 / GPT-6.x. OSWorld 2.0/2.1 로 보고한다. 예를 들어 GPT-6.1 Terra 는 OSWorld 2.1 에서 66.7%(작업당 US$0.50) / 74.2%(US$1.19)다. **작업당 비용을 함께 공개하기 시작한 점**이 새롭다 |
| 2026-11-17 | GPT-6.2 Astra/Sol. CAD 부품 수정·시뮬레이션 시연. 이 버전의 벤치 수치는 미확인 |

**안전장치의 계보.** 확인 요청(구매 등), watch mode(민감한 사이트는 사용자가 보고 있을 때만 진행), takeover(로그인·CAPTCHA 는 사람이 직접), prompt injection 모니터 순으로 쌓여 왔다. 지금의 Work 클라우드 브라우저도 새 사이트 접근과 되돌리기 어려운 동작에서 확인을 받는다. API 가이드는 격리, 허용 목록, 확인을 **실행 측(개발자 코드)에도** 적용하라고 안내한다.

**Anthropic 과 겹치는 점:** 두 회사 모두 ① 동작을 묶어 보내고(batch / actions\[\]), ② API·connector·DOM 을 화면보다 먼저 쓰고(하이브리드), ③ 확인 게이트를 제품과 실행 측 양쪽에 둔다. 벤치는 둘 다 OSWorld 2.x 로 옮겨 갔고 2026년 중반 이후로는 평가 설정이 같은 직접 비교 수치를 찾기 어렵다.

## 6. arc-engine 에 대한 시사점과 다음 실험

녹화를 근거로 만든 workflow 를 결정론적으로 재생하고 모델은 애매한 단계에만 쓰며 실행 전에 confirm 하는 지금 구조는 방향이 맞다. GPA·EchoPath 와 양대 벤더 제품도 이 구조에 이르렀다.

**분기점 설계에 바로 넣을 것**

1. **단계마다 precondition 을 기록한다(EchoPath 방식).** 재생 시 CV 로 전제조건을 확인해 맞으면 모델 없이 진행하고, 어긋나면 그 단계만 1-call locator 로 보낸다. 호출 수가 "화면이 바뀐 단계 수"에 비례하게 된다.
2. **VLM 에는 닫힌 질문만 한다.** "어느 분기인가(A/B/모름)" 형태로 묻고, "모름"이면 사람에게 넘긴다. 자유 행동 생성은 하지 않는다.
3. **완료 판정은 독립 verifier 가 한다.** 실패한 과제의 대부분이 틀린 완료 선언으로 끝났고, 같은 모델에게 판정을 맡긴 검증기로는 다 걸러지지 않았으니(VLAA-GUI) 판정은 모델 밖의 코드·CV 가 맡는다. 클릭 전 confirm 뿐 아니라 클릭 후 상태 비교도 필요하다. 화면 변화가 없는 단계가 N회 이어지면 멈춘다(Loop Breaker).

**try-and-error 단계는 이렇게 자동화한다**

- 작업자가 녹화 안에서 값을 바꾸며 반복하는 구간을 "탐색 단계"로 따로 표시한다. 입력 칸, 범위, 결과를 읽는 ROI 가 들어간다.
- 점수는 **결정론적 함수**가 매긴다(OCR 로 읽은 수치, 이미지 통계). VLM 에게 "좋아 보이는가"를 묻지 않는다. CV 가 점수를 매긴다는 기존 계약과 맞물린다.
- 다음 후보는 먼저 BO 나 단순 격자·이분 탐색으로 정한다(SEM 사례처럼 모델 없이). LLM 은 탐색 공간을 좁히거나 초기 후보를 고를 때만 더한다(GPTuner, LLAMBO). 반복 루프는 코드가 돌린다(GoldiBench).
- 값 범위와 시도 횟수 상한은 실행 측에서 강제하고, 범위 밖 제안은 거부한다(AILA 의 범위 초과 사례). 이 강제는 SAFE\_MODE 층에 둔다.

**다음 실험 제안 (집에서 가능, 합성 화면)**

1. 합성 폼 앱 하나에 숨은 최적값을 둔다(입력값 → 화면에 점수 표시). 격자 탐색 / BO / LLM 제안 / LLM+BO 네 가지가 목표에 도달하기까지 걸린 시도 수, 호출 수, 토큰을 `logs/vlm_calls.jsonl` 로 비교한다.
2. 같은 합성 앱의 레이아웃을 조금씩 바꿔 가며 precondition 재생이 모델을 몇 번 부르는지 잰다.
3. 사내 확인 필요: 실제 장비 화면에서 점수를 OCR/CV 로 읽을 수 있는지, 작업자의 탐색 구간이 녹화에서 구분되는지.

**현재 계약과의 관계.** CLAUDE.md 의 클릭 계약은 "결정적 단계 → (모호할 때만) VLM 1회로 영역 좁히기 → CV 확정 → OCR 확인"으로 정리됐다. 조사한 사례(EchoPath, GPA, OpenAdapt Flow, UFO2)도 같은 순서를 쓴다. 기록된 대상을 구조나 CV 로 재조준하고, 실패할 때만 모델 grounding 으로 넘긴다.

## 7. GitHub 오픈소스 도구 (Vercel agent-browser / agent-desktop 포함)

인기 도구들은 대부분 **픽셀보다 접근성 트리(ref)를 먼저 쓴다.** 도구가 요소에 `@e1` 같은 ref 를 붙이면, 상위 모델은 ref 를 고르기만 하고 클릭은 도구가 모델 없이 실행한다. 스크린샷과 좌표는 구조가 없을 때 쓰는 마지막 수단이다. 스타 수와 릴리스는 2026-11-27 조회 기준이다.

### 데스크톱 · 녹화 기반 (arc-engine 과 가장 가까움)

| 도구 | 관찰 | 모델 호출을 줄이는 장치 | 비고 |
| --- | --- | --- | --- |
| **Vercel agent-desktop** (약 2.7만★, v1.3.1, Apache-2.0) | macOS AX, **Windows UI Automation**, Linux AT-SPI 트리를 JSON 으로 내보낸다. ref 에는 스냅샷 ID 가 포함된다 | 자체 LLM 이 없다. `--skeleton`·`--root` 로 필요한 영역만 읽는다. 오래됐거나 모호한 ref 는 오류로 끝난다 | 접근성 트리를 내보내지 않는 앱은 다루지 못한다. 동작별 승인 기능은 미확인 |
| **OpenAdapt** (MIT) / openadapt-flow | 녹화한 시연을 결정적 프로그램으로 컴파일한다. Windows 에서는 각 동작 옆에 UIA 관찰을 함께 저장한다 | **정상 경로에서는 모델 호출이 0회다.** 대상을 찾는 사다리는 로컬 매칭 → 전역 매칭 → OCR → 랜드마크 기하 → (선택) grounding 모델 순이다. 확인이 안 되면 보고서를 남기고 멈춘다 | **arc-engine 과 거의 같은 설계.** Windows 재생은 "초기", Citrix 는 "탐색" 단계다 |
| **Microsoft UFO2** | UIA 와 비전 파싱(OmniParser)을 합친다 | GUI 와 네이티브 API(Excel COM 등)를 섞은 하이브리드 동작 계층, speculative multi-action | Windows 전용 멀티 agent |
| **OmniParser V2** (Microsoft) | YOLOv8 아이콘 검출 + Florence-2 캡션을 쓴다. LLM 은 쓰지 않는다 | 파싱에 A100 기준 0.6초/프레임, 4090 기준 0.8초 | 접근성 트리가 없는 화면의 CV 대체재 |
| **Agent S** (Simular, 약 1.2만★) | 스크린샷 | - | 프레임워크. S3 는 OSWorld 72.6% 를 주장한다(대형 모델 기준) |
| **UI-TARS-desktop** (ByteDance, 약 3.9만★) | 스크린샷 + UI-TARS 모델 | - | **2026-11-09 아카이브**됐다. 의존하지 말 것 |
| **Cua** (trycua, 약 2.2만★, MIT) | - | - | agent 가 아니라 VM 샌드박스 인프라다. 벤치 환경으로 쓸 수 있다 |

### 브라우저 계열 (Codex 조사)

| 도구 | 관찰 | 호출 절감·재생 | 분기·사람 개입 |
| --- | --- | --- | --- |
| **Vercel agent-browser** (약 5.4만★, v0.45.0, Apache-2.0) | `snapshot` 의 접근성 트리에 `@e1` ref 를 붙인다. 스크린샷은 별도로 찍고 `--annotate` 로 ref 를 표시할 수 있다 | `-i`·`--delta`·`--if-changed` 로 바뀐 부분만 돌려준다. 원시 DOM 대비 약 93% 토큰 절감을 주장하지만 재현은 미확인이다. `flow save/run` 재생은 실험 기능이다 | `--confirm-actions` 로 동작 범주별 승인을 받는다. `batch --bail` 은 오류가 나면 멈춘다. Electron 은 웹 렌더러만 다루고, 네이티브 쪽은 agent-desktop 에 넘긴다 |
| **Stagehand** v4 (약 2.6만★, MIT) | 혼합 접근성 트리. `observe()` 가 실행 가능한 Action 을 돌려준다 | Action 을 재사용하고 캐시가 맞으면 추론을 건너뛴다. selector 가 실패하면 LLM 으로 돌아간다(self-heal) | 호출자 코드가 검증하고 분기한다. 승인 후 제출하는 예제가 있다 |
| **browser-use** 1.0 (약 12.2만★, MIT) | DOM/CDP, 필요할 때 스크린샷. 접근성 트리를 ID·역할·이름으로 줄여 보낸다 | 한 셀에 여러 동작과 조건을 넣는다. OSS 재생 API 는 1.0 에서 제거됐고, Cloud 는 스크립트를 저장해 재사용한다 | Cloud 체크포인트와 Live View. OSS 는 브라우저 대화상자를 자동 수락하니 주의 |
| **Skyvern** (약 2.4만★, AGPL-3.0) | 스크린샷 + 간소화한 DOM | 성공한 실행을 코드로 캐싱해 `run_with="code"` 로 재생한다. 실패하면 AI fallback | Conditional / Loop / Human Interaction 블록, Take control |
| **Playwright MCP** (약 4.0만★) / **Chrome DevTools MCP** (약 6.0만★) | 접근성 스냅샷 ref/uid. 좌표 모드는 선택사항이다 | ref 동작은 추론 없이 실행된다. 반복은 스크립트로 돌린다 | 분기는 클라이언트가 한다. 동작별 승인은 없다 |

**arc-engine 에 주는 의미**

- **재생 PC 에서 UIA 를 먼저 시도할 가치가 크다.** 녹화의 증거는 프레임뿐이다(계약). 하지만 실행하는 Windows PC 에서는 agent-desktop·UFO2·OpenAdapt 처럼 UIA 로 컨트롤을 찾을 수 있다. 대상 앱이 UIA 를 노출하면 그 단계는 VLM 도 CV 도 필요 없는 결정적 단계가 된다. **사내 확인 필요:** 장비 앱이 UIA 를 노출하는지, 원격 화면(RDP/Citrix) 너머에 있는지.
- **OpenAdapt Flow 의 해석 사다리(로컬 → 전역 → OCR → 랜드마크 → 모델)는 현재 클릭 계약의 순서와 겹친다.** 코드를 가져오지는 않더라도 실패 보고서 형식과 CI 시나리오(테마 drift 에서 앵커 8/8 복구)는 벤치 설계에 참고할 만하다.
- 라이선스: agent-desktop·agent-browser 는 Apache-2.0, OpenAdapt·Stagehand·browser-use·Cua 는 MIT, Skyvern 은 AGPL-3.0 이다. 사내 배포에는 주의가 필요하다.

## 8. 사내 조건: vLLM + 소형 VLM + 낮은 latency

사내 GPU 서버에서는 vLLM 으로 서빙하고 클라우드 모델(Claude, GPT)은 쓸 수 없다. 작업이 길고 복잡해 단계당 지연이 그대로 누적된다.

앞에서 다룬 Claude/OpenAI 제품은 설계 패턴의 참고용이다. 실제 모델은 **2B\~8B GUI 특화 오픈 가중치**에서 고른다. 소형 모델은 긴 작업을 혼자 계획하지 못하므로(OSWorld 류의 장기 자율 수행은 대형 모델 영역), **계획은 workflow.json 이 맡고 모델은 단계 하나의 grounding 과 분기 판정만** 맡긴다. 이 분업이 소형 모델을 쓸 수 있게 만드는 전제다.

### 후보 모델 (보고값, ScreenSpot-Pro 는 grounding 정확도)

| 모델 | 크기 | 보고 수치 | vLLM | 비고 |
| --- | --- | --- | --- | --- |
| MAI-UI (Tongyi) | 2B / 8B | 8B 기준 ScreenSpot-Pro 67.9%(zoom-in 시 73.5%), AndroidWorld 2B 49.1% / 8B 70.7% | 사내 레지스트리에 이미 있다 | Apache-2.0 |
| UI-Venus-1.5 (inclusionAI) | 2B / 8B / 30B-A3B | grounding 평균 2B 55.6 / 8B 73.7 | 사내 후보(UI-Venus-2) | 30B-A3B MoE 는 활성 3B 라 빠른 편이다 |
| GUI-Owl-1.5 (Tongyi) | 2B / 4B / 8B \~ | Qwen3-VL 기반. Instruct 와 Thinking 변형이 있다 | 사내 후보 | latency 때문에 **Instruct 변형**을 쓴다 |
| Holo2 (H Company) | 8B / 30B-A3B | ScreenSpot-Pro 8B 58.9 / 30B-A3B 66.1 | - |  |
| Fara-7B (Microsoft) | 7B | WebVoyager 73.5%. 과제당 평균 약 16단계(UI-TARS-1.5-7B 는 약 41단계) | 공식 `vllm serve` 예제, VRAM 24GB 이상 | MIT. 웹 중심 |
| OpenCUA-7B / GTA1-7B / GroundNext-7B | 7B | ScreenSpot-Pro 약 50 / 50.1 / 52.9 | OpenCUA 는 vLLM 예제가 있다 | 2025 세대 기준선 |
| Qwen3-VL-4B/8B Instruct | 4B / 8B | ScreenSpot-Pro 4B 59.5 / 8B 52.7(집계 사이트) | 표준 지원 | 범용 기준선 |
| ShowUI (VLA) | 2B | GUI 용 vision-language-action 모델 | - | 화면 토큰을 UI 구조로 골라내 연산을 줄인다 |

**VLA 에 대해.** GUI 분야에서 "VLA"는 화면을 보고 클릭/입력 행동을 직접 내는 모델(ShowUI, UI-TARS, MAI-UI 류)을 가리킨다. 위 표의 GUI agent 모델과 실질적으로 같은 범주다. 로봇용 VLA(OpenVLA, π 계열)는 연속 제어용이라 화면 조작에는 맞지 않는다.

### latency 를 줄이는 방법 (효과가 큰 순)

1. **모델을 부르지 않는다.** UIA·템플릿·precondition 재생으로 끝나는 단계는 수 ms 에 끝난다. 긴 작업의 총 지연은 "모델을 부른 단계 수 × 호출 지연"이다. EchoPath(실행 시간 약 60% 감소)와 GPA(약 10배)가 이 항목의 효과다.
2. **thinking 을 끈다.** 사내 qwen3.8-27b 는 출력 토큰의 85% 가 reasoning 이었다(CLAUDE.md 관측). Instruct 변형을 쓰거나 chat template 의 thinking 옵션을 끄고, 출력은 좌표 JSON 만으로 제한한다(`max_tokens` 작게, 구조화 출력).
3. **입력 이미지를 줄인다.** 전체 화면 대신 "VLM 1회로 좁힌 ROI"나 창 영역만 보낸다. 해상도 상한을 고정한다(Qwen-VL 계열은 `max_pixels`). 다만 AQuaUI 는 2B 모델에서는 시각 토큰 절감의 속도 효과가 작다고 보고했다(언어 모델 부분이 지배적).
4. **히스토리를 짧게 유지한다.** 이전 스크린샷을 누적하지 않고 단계마다 현재 프레임과 텍스트 요약만 보낸다. Chronotope 는 압축 히스토리와 런타임 교체로 Agent S3 대비 종단 간 latency 를 85.5% 줄였다.
5. **vLLM 설정.** 작은 `--max-model-len`, `--limit-mm-per-prompt` 로 이미지를 1장으로 제한하고, FP8 양자화를 쓴다. prefix caching 은 고정 system prompt 에만 듣는다. GUI-JEPA 측정에서는 7B 단계당 약 207ms(캐시 끔)와 약 212ms(켬)로 차이가 없었다. 같은 GPU 에서 2B/4B/8B 를 재서 정확도와 지연의 교차점을 찾는다.
6. **묶음 실행.** 한 번 호출로 여러 동작을 내고(UFO2 의 speculative multi-action, Claude/OpenAI 의 batch), 동작 사이의 확인은 CV 가 한다.

**주의 (사내 확인 필요)**

- 한 블로그가 vLLM 0.11.1 이상에서 grounding 정확도가 떨어지는 버그를 언급했다(1차 출처로는 미확인). vLLM 을 올릴 때는 같은 벤치로 좌표 정확도를 다시 잰다. 이미지 전처리(리사이즈 규칙)가 HF 구현과 다르면 좌표가 어긋난다. `hf-ui-tars-1.5-7b` 의 x/y 가 약 1.09배 어긋난 것도 같은 종류의 문제일 수 있다.
- 위 수치는 모두 저자 보고값이다. 모바일·웹 벤치가 많아 Windows 장비 화면에서 나오는 정확도는 사내 벤치로만 알 수 있다.
- MAI-UI / GUI-Owl / UI-Venus 는 외부 라우터에 없어 집에서는 평가할 수 없다. 집에서는 같은 계열의 Qwen3-VL 소형으로 벤치 코드를 검증하고, 수치는 사내에서 잰다.

## 9. 현재 기술의 제약과 한계

지금 기술로 "안 되는 것"과 "되지만 비싼 것"을 나눠 적는다. 괄호 안은 근거다.

### 정확도와 신뢰성

- **장기 자율 수행은 대형 모델로도 아직 사람 수준이 아니다.** OSWorld 2.x 기준 최상위 모델이 60\~70% 대다. 전문 CAD 과제는 17.5% 로, 전문가 기준 87% 에 한참 못 미친다(CADWorld). 소형 7B 모델은 OSWorld-Verified 약 25\~27% 수준이다(UI-TARS-1.5-7B).
- **성공을 착각한다.** 100 스텝 예산에서 실패한 과제의 86% 이상이 틀린 완료 선언으로 끝났다(VLAA-GUI). 모델 자기보고로 완료를 판정하면 안 된다.
- **비결정적이다.** 같은 지시에도 조작 순서가 달라지고(TEM Agent), 단일 시도 67.6% 와 3회 중 1회 성공 75.0% 처럼 시도마다 결과가 흔들린다(CUA-SWE). 재현성이 필요한 공정에는 그대로 넣을 수 없다.
- **루프에 빠진다.** 잘못 열린 창에서 같은 클릭을 반복한다(CADWorld). 반대로 다시 시도해야 할 때는 첫 회에 멈춘다(GoldiBench). 반복과 중단은 바깥 코드가 정해야 한다.
- **작은 글자와 고해상도에 약하다.** 전문 소프트웨어 고해상도 화면의 grounding(ScreenSpot-Pro)은 소형 모델 기준 50\~70% 이다. Anthropic 이 zoom 을 기본으로 켜고 MAI-UI 가 zoom-in 으로 점수를 올린 것도 이 때문이다.

### 속도와 비용

- **화면을 통한 조작은 느리다.** Anthropic 스스로 "직접 연동보다 느리다"고 적는다. 대형 모델로는 OSWorld 과제 하나에 수십 분이 걸린다(OpenAI 의 지연 시뮬레이션은 약 40\~75분).
- **지연은 단계 수에 비례해 누적된다.** 소형 모델도 호출당 수백 ms 에서 수 초가 걸리고, 재시도와 확인 호출이 더해진다. 모든 단계를 모델에 맡기는 설계는 긴 작업에서 버티지 못한다.
- **상태가 바뀌는 화면은 캐시가 안 된다.** prefix caching 은 고정 프롬프트에만 효과가 있다(GUI-JEPA, AutoDroid-V2). 캐시는 "동작 재생" 수준에서 해야 한다.
- **try-and-error 의 비용은 측정 1회에서 나온다.** 모델 비용보다 장비 점유 시간과 측정 시간이 크다(CAD 스텐트 약 35시간). 시도 횟수를 줄이는 탐색기(BO)가 중요한 이유다.

### 환경과 플랫폼

- **접근성 트리가 없는 앱은 픽셀만 남는다.** agent-desktop·Playwright 류의 ref 방식은 구조를 노출하는 앱에서만 된다. 오래된 장비 소프트웨어, 커스텀 그리기 컨트롤, 원격 화면(RDP/Citrix)은 화면 이미지뿐이다. OpenAdapt 도 Citrix 는 "탐색" 단계다.
- **OS 변수.** DPI 125/150%, 혼합 DPI 다중 모니터, 창 이동, 포커스 문제가 있다. Claude Code CLI 의 computer use 는 macOS 전용이고 Windows 는 데스크톱 앱에서만 된다. 제품별 지원 범위가 제각각이다.
- **사내 폐쇄망.** 최신 상용 모델(Claude, GPT 계열)과 호스팅 브라우저는 쓸 수 없다. 오픈 소형 모델과 상용 최상위의 격차는 장기 작업에서 더 커진다.
- **vLLM 구현 차이.** 이미지 전처리가 학습 때와 다르면 좌표가 어긋난다. 버전을 올릴 때마다 회귀 벤치가 필요하다.

### 안전

- **사람 검토는 안전장치가 아니다.** 진행 상황을 잘 보여 주는 인터페이스에서, 틀린 출력을 맞다고 본 검토자의 확신이 오히려 높았다(MSR/UW, n=12). 비가역 동작 감지도 놓치거나 과하게 걸린다(Copilot Studio 문서).
- **물리 장비는 모델 지시로 지킬 수 없다.** AILA 는 허용 범위를 넘어 탐침을 움직였다. 값 범위, 쓰기 승인, 비상 중단은 실행 계층(SAFE\_MODE 와 같은 층)에서 강제해야 한다.
- **화면 속 텍스트를 지시로 따르면 안 된다.** prompt injection 분류기가 있어도 격리와 허용 목록은 여전히 필요하다(Anthropic·OpenAI 문서 공통).
- **GUI 만으로 장비 파라미터를 장기간 무인 튜닝한 공개 검증은 없다.** 성공 사례는 모두 API/MCP 로 장비를 제어했다.

### 한계가 설계에 주는 결론

| 한계 | 대응 |
| --- | --- |
| 장기 계획 능력 부족(특히 소형) | 계획은 녹화에서 만든 workflow.json 이 맡는다 |
| 성공 착각, 비결정성 | 단계마다 기대 결과를 적고 CV/OCR 로 독립 판정한다 |
| 느린 속도 | 결정적 단계에서는 모델을 부르지 않는다. 모델은 소형 Instruct + ROI 로 호출한다 |
| 루프 / 조기 중단 | 재시도와 탐색 루프는 코드가 돌리고 상한을 둔다 |
| 구조 없는 화면 | UIA 를 먼저 시도하고, 없으면 템플릿·CV, 그래도 안 되면 VLM |
| 안전 | SAFE\_MODE, 값 범위 검증, 비가역 단계 사람 승인, "검토 대기" 단계 재생 차단 |

## 출처와 분담

**분담.** Claude 는 업계 사례, 분기점 패턴, Anthropic 을 맡았다. Codex(herdr 판에서 실행)는 OpenAI 경로와 try-and-error/최적화 사례를 맡았다. Claude 가 Codex 항목 중 TEM Agent 를 교차확인했고, GoldiBench 는 2026-11-28 원문 대조에서 실존을 확인했다.

**Anthropic**

- https://www.anthropic.com/news/developing-computer-use
- https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool
- https://claude.com/blog/dispatch-and-computer-use
- https://code.claude.com/docs/en/computer-use
- https://www.anthropic.com/news/claude-sonnet-4-5
- https://www.anthropic.com/news/claude-sonnet-5
- Opus 4.6 시스템 카드: https://www-cdn.anthropic.com/6a5fa276ac68b9aeb0c8b6af5fa36326e0e166dd/Claude%20Opus%204.6%20System%20Card.pdf

**OpenAI (Codex 수집)**

- https://openai.com/index/computer-using-agent/
- https://openai.com/index/introducing-operator/
- https://openai.com/index/new-tools-for-building-agents/
- https://openai.com/index/introducing-chatgpt-agent/
- https://openai.com/index/introducing-chatgpt-atlas/
- https://openai.com/index/introducing-gpt-5-4/
- https://openai.com/index/introducing-gpt-5-5/
- https://openai.com/index/introducing-gpt-6-1-terra/
- https://openai.com/index/codex-for-almost-everything/
- https://developers.openai.com/api/docs/guides/tools-computer-use
- https://developers.openai.com/api/docs/deprecations

**재생·하이브리드·분기점**

- GPA: https://arxiv.org/abs/2604.01676
- EchoPath: https://arxiv.org/abs/2609.16635
- Activity Frames: https://arxiv.org/abs/2608.05784
- Efficient GUI Agents 서베이: https://arxiv.org/abs/2609.02309
- VLAA-GUI: https://arxiv.org/html/2604.21375
- Overseeing Agents: https://arxiv.org/abs/2602.16844
- Copilot Studio human supervision: https://learn.microsoft.com/en-us/microsoft-copilot-studio/human-supervision-computer-use
- UiPath: https://www.uipath.com/ai/what-is-computer-use
- Stagehand 캐싱: https://browserbase.com/templates/basic-caching

**try-and-error / 최적화 (Codex 수집)**

- TEM Agent: https://www.nature.com/articles/s41524-026-02103-z , https://arxiv.org/abs/2511.08819
- AILA: https://www.nature.com/articles/s41467-025-64105-7
- LLM-3D Print: https://doi.org/10.1016/j.addma.2025.105027
- 자율 실험실 염료: https://arxiv.org/abs/2611.11690
- SEM BO: https://arxiv.org/abs/2610.11414
- OPRO: https://proceedings.iclr.cc/paper\_files/paper/2024/hash/3339f19c5fcee3ad74502947a32be9e6-Abstract-Conference.html
- LLAMBO (ICLR 2024): https://openreview.net/pdf?id=OOxotBmGol
- GPTuner: https://www.vldb.org/pvldb/vol17/p1939-tang.pdf
- FDM LLM+BO: https://arxiv.org/abs/2603.22118
- CAD/FEA 스텐트: https://arxiv.org/abs/2611.26003
- GoldiBench: https://arxiv.org/abs/2611.31590
- CADWorld: https://arxiv.org/abs/2609.16251
- Agent Q: https://arxiv.org/abs/2408.07199 · ExACT: https://arxiv.org/abs/2410.02052
- 현미경 agent 대규모 평가: https://arxiv.org/abs/2608.05266
