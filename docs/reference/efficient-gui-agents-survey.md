# Efficient GUI Agents 서베이: Efficient GUI Agents: A Systems Survey of Observation, Memory, Action, and Runtime Optimization

| 항목 | 내용 |
| --- | --- |
| 저자 / 소속 | Bizhe Bai, Jiakang Yuan, Hongming Wu, Xinyue Wang, Jie Ren, Siyao Chen, Yuchen Ya, Fan Bai, Pai Peng, Huafeng Qin, Tao Chen / Fudan University(College of Future Information Technology), Shanghai Innovation Institute, Chongqing Technology and Business University, 독립 연구자 |
| 발표 | arXiv 2609.02309v1 [cs.CL], 2026-09-02. arXiv 코멘트: EMNLP 2026 의 워크숍 "Grounding Language Models: Learning Faithfully and Efficiently" 채택 |
| 링크 | https://arxiv.org/abs/2609.02309 |
| 성격 | 서베이(워크숍 논문). 자체 실험 없음. 4개 축, 10개 하위 분류에 걸쳐 수십 편(Figure 2 기준 중복 포함 75개 항목)을 정리하고, 수치는 전부 각 원 논문의 자기 보고값을 옮긴 것 |
| 읽은 범위 | PDF 전문(본문 1\~7절, 부록 A\~D 의 Table 1\~5)과 arXiv abs 페이지. 2.3절은 HTML 판으로 대조. 인용된 개별 논문은 읽지 않음 |

## 한 줄 요약

GUI agent 연구가 성공률만 보고하는 관행을 문제 삼는 서베이다. 한 번의 관측 - 기억 - 계획 - 행동 - 검증 루프에서 비용이 새는 지점을 관측 / 컨텍스트·메모리 / 행동 / planner·시스템 네 축으로 나눠 기법을 정리한다. 각 기법이 줄였다는 비용 옆에는 "보고되지 않았거나 다른 곳으로 옮겨 간 비용"을 함께 적었다.

## 풀려는 문제

- GUI agent 벤치는 과제 성공 여부를 중심으로 보고한다. 그런데 과제를 끝냈더라도 너무 느리거나, 비싸거나, 컨텍스트를 많이 먹거나, 쓸데없는 행동이 많으면 배포할 수 없다.
- GUI 는 효율 문제가 특히 심한 환경이라고 본다. 이유로 드는 것:
  - 지각 - 추론 - 행동이 매 단계 엇갈려 일어나 한 번의 질의로 비용이 분산되지 않는다.
  - 웹의 DOM / 접근성 트리는 중복 구조 때문에 컨텍스트를 부풀린다.
  - 스크린샷 기반에서는 화면이 조밀하고 대상이 작아 grounding 이 비싸고 틀리기 쉽다.
  - 과제가 길고 오류에 민감해 실패한 행동과 화면 변화에서 복구해야 한다.
  - 노출되는 UI 내용, 클라우드 트래픽을 줄여야 하는 프라이버시 제약이 있다.
- 서베이의 입장: 효율은 모델 하나의 추론 속도가 아니라 루프 전체의 시스템 문제다. 한 층에서 아낀 비용이 파서, 검증기, 검색기, 오케스트레이션 비용으로 되돌아오는 경우까지 같이 봐야 한다.

## 방법론

서베이이므로 "방법"은 세 가지다. 문헌을 모은 절차, 비용을 보는 틀(루프 모델과 지표 어휘), 그리고 분류 체계와 축별 기법.

### 1. 문헌 수집 절차 (부록 B, C)

1. 초안에 이미 인용된 논문을 하위 절별 seed 로 둔다. 검색을 한 번의 평면 검색으로 하지 않고 하위 절마다 따로 한다.
2. arXiv, ACL Anthology, OpenReview 에서 대상 검색을 하고, backward / forward 인용 추적으로 가까운 논문을 더 찾는다.
3. 해당 하위 절의 효율을 직접 다룬 논문만 남긴다. 기준은 관측 길이 또는 실행 가능성, 메모리 크기 또는 검색 비용, 행동 수 또는 복구 가능성, planner / runtime 오버헤드다.
4. 일반 GUI grounding 논문, 벤치 생성만 하는 논문, 무관한 장기 과제 agent 연구는 효율 기제에 직접 닿지 않으면 뺀다.
5. 프리프린트와 학회 판이 둘 다 있으면 하나의 표준 항목으로 합친다.
6. 부록 D 의 표(Table 2\~5)에 논문마다 발표처, 플랫폼 + UI 표현, 핵심 기제, 보고된 효율 신호, **보고되지 않았거나 옮겨 간 비용**, 코드 공개 여부를 적는다. 비교 가능한 수치가 없으면 NR(not reported).

저자는 이 표를 "메타 분석이 아니라 증거 원장"으로 읽으라고 적는다. 퍼센트, 속도 배수, 토큰 수는 각 논문이 자기 기준선과 비교한 값을 옮긴 것이다.

### 2. 비용을 보는 틀

**루프 모델.** 한 단계는 `a_t ~ π(g, o_t, m_t)` 로 쓴다(g 목표, o_t 현재 관측, m_t 유지한 컨텍스트 / 메모리, a_t 다음 행동). 부록 A 는 이를 한 에피소드의 궤적으로 편다.

- `o_t = Ω(s_t)`: 지각. 스크린샷, DOM, HTML, 접근성 트리(AxTree), 파서, 혼합 지각 모듈.
- `m_t = U_m(m_{t-1}, o_t, a_{t-1}, v_{t-1})`: 메모리 갱신. 이력 요약, 검색, 압축, KV-cache 재사용.
- `a_t ~ π_θ(g, o_t, m_t)`: planner, grounding 모델, 오케스트레이터.
- `s_{t+1} ~ T(s_t, a_t)`: GUI 환경 전이.
- `v_t = V(g, s_t, o_t, a_t, s_{t+1})`: 검증. 명시적 검증기, 자기 반성, 사후 조건 검사, 암묵적 진행 피드백.

네 축은 이 궤적 비용을 줄이는 네 가지 길로 정의된다: 더 싼 관측(Ω), 더 싼 메모리·컨텍스트 갱신(U_m), 더 적거나 더 복구하기 쉬운 행동(a, T, V), 더 낮은 planner / runtime 오버헤드(π 와 그 주변).

```mermaid
flowchart LR
    G["목표 g"] --> P
    S["환경 상태 s_t"] --> O["관측 o_t<br/>스크린샷, DOM, AxTree, 파서"]
    O --> M["메모리 m_t<br/>요약, 검색, 압축, KV-cache"]
    O --> P["planner / grounding"]
    M --> P
    P --> A["행동 a_t<br/>클릭, 입력, 스크롤, 단축키"]
    A --> T["환경 전이 s_t+1"]
    T --> V["검증 v_t<br/>검증기, 반성, 사후 조건"]
    V --> M
    T --> S

    O -.- X1["축 1 관측 효율 - 3절"]
    M -.- X2["축 2 컨텍스트·메모리 효율 - 4절"]
    A -.- X3["축 3 행동 효율 - 5절"]
    V -.- X3
    P -.- X4["축 4 planner·시스템 효율 - 6절"]
```

실선은 한 단계의 데이터 흐름이고 한 바퀴 돌아 다음 단계의 상태와 메모리로 되돌아온다. 점선은 네 축이 루프의 어느 단계에 걸리는지를 표시한다. 검증은 행동 효율 축에 속하지만 그 비용(검증기 호출)은 planner·시스템 축의 지연으로 나타난다. 서베이가 거듭 짚는 주의점이다.

**지표 어휘(2.3절).** 효과(effectiveness)와 효율(efficiency)을 분리해 보고하라고 하고, 효율 쪽 어휘를 다음과 같이 정한다. 본문에 나열된 범주는 이 셋뿐이다.

| 범주 | 지표 | 뜻 |
| --- | --- | --- |
| 지연 | TTFT | 요청 전송부터 첫 생성 토큰까지 |
| | TPOT | 첫 토큰 이후 생성 토큰당 평균 시간 |
| | inference latency | 모델 호출 전체 시간 |
| | per-step latency | 관측 - 계획 - 행동 - 검증 한 바퀴 |
| | end-to-end latency | 과제 시작부터 성공 또는 실패까지 |
| 관측 | perception calls | 스크린샷, crop, OCR, VLM, DOM, HTML, AxTree 파싱 호출 수 |
| | DOM/HTML/AxTree length | 직렬화된 인터페이스 크기 |
| | image crops | 국소 시각 입력 수 |
| 컨텍스트·메모리 | history length, retrieved memory size, KV-cache size, memory footprint | 유지한 컨텍스트, 검색된 상태, 서빙 메모리 비용 |

### 3. 분류 체계

```mermaid
flowchart LR
    ROOT["Efficient GUI Agent"]
    ROOT --> OBS["관측 효율"]
    ROOT --> MEM["컨텍스트·메모리 효율"]
    ROOT --> ACT["행동 효율"]
    ROOT --> SYS["planner·시스템 효율"]

    OBS --> O1["텍스트 관측 축소<br/>Agent-E, Beyond Pixels, LineRetriever,<br/>FocusAgent, Prune4Web"]
    OBS --> O2["영역 집중 시각 지각<br/>SeeClick, Ferret-UI, R-VLM, RegionFocus,<br/>ShowUI, DiMo-GUI, ScreenSpot-Pro, SimpAgent"]
    OBS --> O3["파싱·혼합으로 관측 보강<br/>Set-of-Mark, ScreenAI, OmniParser, Tree-of-Lens,<br/>GUI-Actor, Agent-S, UGround, Aguvis, UI-TARS"]

    MEM --> M1["요약 기반 압축과 선택적 look-back<br/>Agent-S, ColorBrowserAgent, GUI-Rise,<br/>PAL-UI, HiconAgent, SimpAgent"]
    MEM --> M2["런타임 수준 표현 압축<br/>GUI-KV, ST-Lite, Continuous Memory, SecAgent"]

    ACT --> A1["행동 추상화<br/>SkillWeaver, PolySkill, Mobile-Agent-E,<br/>ActionEngine, CoAct-1"]
    ACT --> A2["행동 가지치기·검증·복구<br/>Prune4Web, V-Droid, VeriSafe Agent, GUI-Shepherd,<br/>SenseAct, BacktrackAgent, LongHorizonUI"]
    ACT --> A3["탐색 제어<br/>LASER, Auto-Intent, OpenWebVoyager,<br/>GUI-explorer, WebOperator, MobileUse"]

    SYS --> S1["planner 쪽 효율<br/>OSWorld-Human, MMBench-GUI, UI-R1, Think Twice Click Once,<br/>GUI-G1, AdaGUI-R1, MobileUse, AgentCPM-GUI, Agent S2"]
    SYS --> S2["planner 밖 시스템 효율<br/>ActionEngine, CORE, GUIGuard, CoAct-1,<br/>IntentCUA, OS-Symphony, LongHorizonUI, UltraCUA"]
```

논문 Figure 2 의 트리를 다시 그린 것이다. 가운데 열이 10개 하위 분류이고 각 상자 아래 줄이 그 분류에 넣은 대표 논문이다(일부 생략). 같은 논문이 두 축에 걸쳐 나오는 경우(Prune4Web, SimpAgent, ActionEngine, CoAct-1, MobileUse, LongHorizonUI 등)는 한 기법이 두 종류의 비용을 동시에 건드린다는 뜻이다.

### 4. 축별 기법

#### 축 1. 관측 효율 (3절)

정의: 결정에 충분한 화면 표현을 얻으면서 중복, grounding 모호성, 뒤따르는 추론 비용은 최소로 하는 것. 비효율의 원천은 지나치게 긴 텍스트 표현, 잡다한 스크린샷, 구조가 약한 멀티모달 관측 세 가지다.

**1-1. 텍스트 관측 축소 (DOM / AxTree 를 읽는 agent).** 장식 노드, 반복 텍스트, 레이아웃 부산물, 과제와 무관한 가지가 비용만 키운다.

- DOM 정제 / 다운샘플링: Agent-E(계층형 브라우저 agent 안의 유연한 DOM distillation), Beyond Pixels(강하게 압축해도 계층 신호가 남는다는 것을 보임).
- 축소를 균일 절단이 아닌 검색으로: LineRetriever(목표 문장과 의미가 비슷한 줄이 아니라 앞으로의 탐색 결정을 돕는 줄을 고름), FocusAgent(단계마다 과제 관련 AxTree 줄만 검색).
- 가지치기를 실행 가능한 프로그램으로: Prune4Web(추론 시 읽기 대신 명시적 필터 프로그램을 생성해 후보 요소를 줄임. 관측 길이와 grounding 탐색 공간을 함께 줄인다).

**1-2. 영역 집중 시각 지각 (스크린샷이 주 관측).** 여기서 비효율은 "배분 문제"다. 화면에는 작은 대상, 반복 위젯, 무관한 배경이 섞여 있다.

- 해상도 재배분: Ferret-UI(화면을 하위 이미지로 분할), R-VLM(확대한 영역 제안 + 영역 인식 grounding 목적).
- 추론 시 적응형 확대: RegionFocus, DiMo-GUI(화면 전체를 균일하게 인코딩하지 않고 과제 관련 또는 모호한 영역으로 점진적으로 zoom).
- 토큰 수준 선택: ShowUI(UI 와 관련된 시각 토큰만 골라 중복 토큰 제거).
- 이력 이미지 압축: SimpAgent.
- 왜 필요한가의 근거: ScreenSpot-Pro(전문가용 고해상도 화면).

서베이의 단서: 영역 제안과 zoom 은 지각 비용을 추가 추론 호출로 옮길 수 있다.

**1-3. 파싱과 혼합으로 관측 보강.** 관측 효율은 입력을 얼마나 줄이느냐에 더해 관측이 곧바로 행동 가능한 형태인가에도 달려 있다. 스크린샷은 렌더링된 맥락은 보존하지만 구조가 없고, DOM / AxTree 는 간결하지만 불완전하거나 실제 화면과 어긋난다.

- 가벼운 주석 덧붙이기: Set-of-Mark(요소에 참조 표식), ScreenAI(텍스트 주석).
- 스크린샷을 반구조 표현으로 변환: OmniParser(파서 모델로 영역 / 기능 표현), Tree-of-Lens(가리킨 영역의 레이아웃 트리).
- 좌표 없는 행동 영역: GUI-Actor(행동 헤드가 후보 영역을 한 번의 forward 로 내고 grounding verifier 를 붙여 좌표 디코딩의 취약함을 줄임).
- 혼합 지각: Agent-S, Ferret-UI 2(렌더링된 화면 + 접근성 또는 플랫폼 간 구조 신호).
- 스크린샷 우선 파이프라인: UGround, Aria-UI, Aguvis, UI-TARS(DOM / AxTree 전체 없이 grounding, 계획, 행동 예측).

#### 축 2. 컨텍스트·메모리 효율 (4절)

정의: 긴 상호작용에서 이력 정보를 보존, 접근, 갱신하되 컨텍스트 증가가 실행 시간과 메모리를 지배하지 않게 하는 것.

**2-1. 요약 기반 압축과 선택적 look-back.** 과거 스크린샷, 행동, 추론 흔적을 그대로 재생하면 비싸고 잡음이 많다.

- 원시 궤적 대신 간결한 진행 메모리 / 점진 요약: Agent-S, ColorBrowserAgent, GUI-Rise.
- 압축을 손실 일변도가 아니라 선택적으로: PAL-UI(이중 수준 요약 + 필요할 때 능동적으로 되돌아보기), HiconAgent 와 SimpAgent(동적 컨텍스트 샘플링, 앵커 기반 압축, 일관성 기반 가지치기).
- diff 기반 이력: Read More, Think More(과거 관측 전체를 다시 넣는 것보다 변화분만 넣는 편이 토큰 효율적일 수 있음).

**2-2. 런타임 수준 표현 압축.** 무엇을 기억할지(정책)는 그대로 두고, 기억한 것을 추론 시 어떻게 표현하고 재사용할지를 최적화한다.

- KV-cache 압축: GUI-KV(GUI 궤적의 공간·시간 중복을 이용해 GUI 특유의 attention 패턴에 맞춘 압축 정책), ST-Lite(학습 없는 KV 압축).
- 기호 이력을 조밀한 내부 표현으로: Continuous Memory(긴 텍스트 요약 대신 고정 길이 연속 임베딩), SecAgent(이전 스크린샷과 행동을 간결한 의미 컨텍스트로 증류).

#### 축 3. 행동 효율 (5절)

정의: 모델 추론이 빨라도 상호작용 단계를 낭비하면 실용적이지 않다. 더 적은 행동, 더 적은 비가역 실수, 더 적은 비생산적 탐색으로 과제를 끝내는 것.

**3-1. 행동 추상화.** 반복되는 원시 조작을 재사용 가능한 skill, 루틴, 프로그램으로 끌어올려 단계 수를 줄인다.

- 웹: SkillWeaver(사이트 절차를 발견해 호출 가능한 API 로 증류), PolySkill(skill 의 추상 목표와 사이트별 구현을 분리해 처음 보는 사이트로 전이).
- 모바일: Mobile-Agent-E(명시적 전제조건이 붙은 재사용 Shortcut).
- 프로그램화의 극단: ActionEngine(반복되는 반응형 계획을 상태 기계 메모리와 실행 가능한 프로그램으로 대체. 자주 나오는 상호작용 패턴을 재사용 가능한 제어 구조로 컴파일).
- 실행 양식 확장: CoAct-1(하위 과제를 GUI 조작자와 코드를 쓰고 실행하는 programmer agent 중 한쪽으로 동적 위임. 파일 조작이나 데이터 처리는 GUI 만으로 하면 궤적이 길어진다).

서베이가 뽑은 공통 직관: 제어 패턴이 되풀이된다면 나타날 때마다 계획 비용 전액을 다시 내서는 안 된다.

**3-2. 행동 가지치기, 검증, 복구.** 비싼 추론이나 비가역 실행 전에 후보 행동을 줄이거나 검증한다.

- 후보 가지치기: Prune4Web(DOM 후보를 일찍 쳐냄).
- 실행 전 채점 / 검증: V-Droid(후보 행동에 점수), VeriSafe Agent(의도 정합성을 논리 기반으로 검사), GUI-Shepherd(과정 수준 보상을 학습해 추론 시 verifier 신호로 재사용).
- 타입 있는 약속과 사후 조건: SenseAct(행동을 typed commitment 와 post-condition check 로 구조화해 저수준 실행 결정마다 큰 VLM 을 다시 부르지 않게 함).
- 실행 후 복구: BacktrackAgent(verifier, judger, reflector 모듈과 명시적 backtracking 으로 초기 실수의 연쇄 실패 완화), LongHorizonUI(반성적 결정 + 롤백 지향 실행).

서베이의 정리: 행동 효율은 행동을 덜 고르는 데서 끝나지 않는다. 실패하더라도 탐지할 수 있고 되돌릴 수 있고 싸게 고쳐지는 식으로 실패하는 것까지 포함한다.

**3-3. 탐색 제어.** 낯선 인터페이스에서 구조 없이 헤매는 탐색을 줄인다.

- 상태 공간 탐색 + 명시적 backtracking: LASER.
- 시연에서 간결한 intent 를 증류해 자기 탐색을 유도: Auto-Intent.
- 탐색 - 피드백 - 최적화 반복: OpenWebVoyager.
- 전이 지식 자동 채굴: GUI-explorer.
- 실행 전 필터링 + best-first 탐색 + 안전한 backtracking: WebOperator.
- 콜드 스타트에서만 켜는 선제 탐색: MobileUse.

정리: 탐색은 재사용 가능한 구조, 예측된 의도, 학습된 전이 논리로 유도될 때만 행동 효율적이다.

#### 축 4. planner·시스템 효율 (6절)

**4-1. planner 쪽 효율.** 결정 루프 안의 계산 부담.

- 진단용 벤치: MMBench-GUI(여러 플랫폼에 걸친 효율 인식 평가), OSWorld-Human(사람 궤적 대비 단계 수와 지연 구성 분석).
- 추론 깊이를 균일하게 쓰지 않기: Think Twice, Click Once(난이도에 따라 fast / slow 모드 선택), GUI-G1(R1 식 grounding 파이프라인에서 긴 chain-of-thought 가 오히려 해가 될 수 있음을 분석), AdaGUI-R1(적응형 추론 스케줄).
- 작은 모델의 효율적 학습: UI-R1(규칙 기반 보상의 강화학습), MobileWizard(구조화 추론 + 점진적 강화학습), AgentCPM-GUI(grounding 인식 학습 + 간결한 행동 공간).
- 계획을 줄이는 대신 쪼개기: MobileUse(반성을 매 단계가 아니라 필요할 때만 호출하는 계층형 반성), Agent S2(generalist 와 specialist 모듈에 인지 역할을 나눔), InfiGUIAgent(작은 generalist 모델에 추론과 반성을 내장).

**4-2. planner 밖 시스템 효율.** planner 를 둘러싼 런타임. 메모리 재사용, 프라이버시 인식 라우팅, 이종 구성요소 오케스트레이션.

- 반복되는 온라인 추론의 상각: ActionEngine(상태 기계 메모리 + 프로그램 합성).
- 백엔드 라우팅: CoAct-1(GUI 조작과 코드 실행 중 더 싼 쪽으로).
- 배포 토폴로지: CORE(로컬 / 클라우드 모델로 작업을 나눠 노출 UI 를 줄임), GUIGuard(프라이버시 인식 / 보호 단계 추가).
- 계획 재사용: IntentCUA(intent 수준 추상화와 공유 계획 메모리로 중복 재계획을 줄임).
- 장기 과제 견고성: OS-Symphony, LongHorizonUI(반성, 메모리, 튜토리얼 검색, 요소 인덱스 지각, 롤백 실행).

핵심 교훈으로 적은 것: 효율적인 GUI agent 는 관측 설계, 메모리 배치, 실행 라우팅, 검증, 오케스트레이션 비용을 런타임 전체에서 합산해 따져야 한다.

### 5. 서베이가 뽑은 수렴점과 열린 문제

초록이 요약한 다섯 가지 수렴 방향:

1. 전체 컨텍스트를 삼키지 않고 선택적으로 읽는다.
2. 시각 자원을 전역에서 국소로 배분한다.
3. 원시 이력 재생 대신 복구 가능한 메모리를 둔다.
4. 검증을 의식한 제어를 한다.
5. GUI 실행과 비-GUI 실행을 오갈 수 있는 혼합 런타임을 쓴다.

7절의 열린 문제:

- **정직한 효율 회계가 없다.** 많은 논문이 토큰, 행동, 모듈 지연의 국소 절감만 보고하고 벤치는 성공률에서 멈춘다. 특히 verifier 호출, 파서 오버헤드, 멀티 agent 오케스트레이션에는 공통된 가격 책정 틀이 없다.
- **효율을 재는 벤치가 적다.** 앞으로의 벤치는 peak GPU 메모리, prefill / decode 지연, 디코드 토큰당 MFLOPs, 학습 / 탐색 GPU 시간, 성공으로 정규화한 GPU 비용을 보고해야 한다.

## 실험과 수치

자체 실험은 없다. 아래는 부록 D(Table 2\~5)와 본문에서 arc-engine 과 관련이 큰 항목만 뽑은 것이다. **모든 수치는 각 원 논문이 자기 기준선과 비교해 보고한 값을 서베이가 옮긴 것이고, 이 문서는 원 논문을 확인하지 않았다.** 서로 다른 행끼리 비교할 수 없다.

### 관측

| 논문 | 플랫폼 / 기제 | 보고된 효율 신호 | 보고 안 됨 / 옮겨 간 비용 | 위치 |
| --- | --- | --- | --- | --- |
| Agent-E | 웹 DOM 필터링 | 과제당 150\~220초, LLM 호출 약 25회, 원시 DOM 최대 800k 토큰 | 필터로 줄인 토큰과 필터 지연 NR | Table 2, 3.1 |
| LineRetriever | 웹 AxTree 줄 검색 | 관측 61% / 72% / 73% 축소, 100 토큰 청크 최대 10개 | 검색기 지연과 추가 모델 비용 NR | Table 2 |
| FocusAgent | 웹 AxTree 필터 | 평균 50% 초과(자주 80% 초과) 축소, 컨텍스트 상한 2k 토큰 | 검색 wall-clock NR | Table 2 |
| Prune4Web | 웹 DOM 가지치기 프로그램 | DOM 10k\~100k 토큰, 예시에서 요소 500개 초과 → 20개 미만 | 필터 프로그램 생성 / 실행 시간 NR | Table 2 |
| R-VLM | 스크린샷 영역 제안 | 샘플당 약 5.6초, 추론 지연 최대 2배 | 영역 제안이 비용을 추가 추론으로 옮김 | Table 2 |
| RegionFocus | 스크린샷 zoom 탐색 | 평균 궤적 오버헤드 66.8%, 단계 수 19.74% 증가 | zoom 탐색 지연 일부만 보고 | Table 2 |
| DiMo-GUI | 적응형 zoom | zoom 최대 7회 반복 | 추가 호출 지연 NR | Table 2 |
| ShowUI | 시각 토큰 가지치기 | 중복 시각 토큰 33% 제거, 학습 1.4배 가속 | end-to-end agent 지연 NR | Table 2 |
| ScreenSpot-Pro | 고해상도 벤치 | 화면이 흔히 3k×2k 초과 | 벤치 전용, 런타임 지표 NR | Table 2 |
| SimpAgent | 화면 마스킹 + 이력 가지치기 | 이력 이미지 64 토큰, 행동 출력 10\~20 토큰, LLM 분기 FLOP 27% 감소 | 단순화기 오버헤드와 전체 과제 지연 NR | Table 2, 3 |
| OmniParser | 스크린샷 파싱 | 파서 모델 2개 추가, 한 설정에서 관련 요소 상위 50개만 유지 | 파서 지연과 추가 호출 NR | Table 2 |
| GUI-Actor | 좌표 없는 행동 영역 | 행동 헤드가 2B 모델에 약 20M, 7B 모델에 약 100M 파라미터 추가, 후보를 forward 1회로 | wall-clock 지연 NR | Table 2 |
| UGround | 시각 grounding | 적응 해상도로 고정 1344×1344 대비 시각 토큰 약 2/3 | end-to-end 지연 NR | Table 2 |
| Aguvis | 순수 시각 루프 | 텍스트 agent 단계당 4k\~6k 토큰 → 1,196 토큰, 입력 토큰 70% 감소 | 비전 인코더 지연 NR | Table 2 |

### 컨텍스트·메모리

| 논문 | 플랫폼 / 기제 | 보고된 효율 신호 | 보고 안 됨 / 옮겨 간 비용 | 위치 |
| --- | --- | --- | --- | --- |
| HiconAgent | 컨텍스트 샘플링 | 압축 이력 25.21T FLOPs vs 비압축 3B 35.75T, 7B 62.31T | wall-clock 지연, 실측 메모리 NR | Table 3 |
| Read More, Think More | 이력 diff | WorkArena HTML 페이지 40k\~500k 토큰(4 / 9 단계 look-back) | diff 압축률과 지연 NR | Table 3, 4.1 |
| GUI-KV | KV 가지치기 | 스크린샷 5장에서 디코드 토큰당 MFLOPs 38.9% 감소, cache 예산 5\~20%, 스크린샷 5장이 GPU 메모리 80GB 를 넘을 수 있음 | prefill 과 end-to-end 지연은 부분적으로 미해결 | Table 3 |
| ST-Lite | 학습 없는 KV 압축 | cache 예산 10\~20%, 디코딩 2.45배, end-to-end 1.40배, prefill 약 1.0배 | 가속이 대부분 decode 쪽 | Table 3 |
| Continuous Memory | 잠재 메모리 | 궤적 하나를 임베딩 8개로(원시 궤적 15k 토큰 초과 가능), 데이터 수집 약 $4k, 파라미터 1.2% 튜닝 | 잠재 검색과 임베딩 오버헤드 NR | Table 3 |
| SecAgent | 의미 요약 | 이력 N=1 → N=5 에서 ITC 2,239 → 3,642 (+62.7%), TTFT 0.11 → 0.22, TPS 140 → 122 | 전체 과제 실행 시간과 학습 비용이 통일돼 있지 않음 | Table 3 |

### 행동

| 논문 | 플랫폼 / 기제 | 보고된 효율 신호 | 보고 안 됨 / 옮겨 간 비용 | 위치 |
| --- | --- | --- | --- | --- |
| ActionEngine | GUI 루틴을 프로그램으로 컴파일 | 비용 $0.71 → $0.06 (11.83배), 지연 237.5 → 118.3초, 입력 토큰 62.3k → 8.1k, 모델 호출 10.2 → 1.8회 | 컴파일러, 검증기, 첫 복구 지연이 옮겨 간 비용으로 남음 | Table 4, 5.1 |
| CoAct-1 | GUI + 코드 실행 라우팅 | 평균 단계 10.15 vs GTA-1 15.22, UI-TARS 14.90 | 코드 실행 오버헤드와 샌드박스 비용 NR | Table 4 |
| PolySkill | 다형 skill | 학습된 함수가 보통 GUI 2\~5 단계를 덮음 | 정확한 단계 감소와 skill 검색 비용 NR | Table 4 |
| V-Droid | 모바일 행동 채점 | 입력 2.6k\~8.9k 토큰, 결정당 0.7초, 단계당 4.3초(일반 agent 는 단계당 20초 초과로 보고) | 기기 / 컨트롤러 오버헤드 미분리 | Table 4 |
| VeriSafe Agent | 의도 검사 | 복구 예시가 1\~3 행동, 10 단계 넘는 과제는 $1 을 넘을 수 있음 | 검증기 지연과 비용 곡선 미정리 | Table 4 |
| SenseAct | 타입 있는 사후 조건 검사 | UI 노출 65.51% 감소 | 타입 검사와 복구 지연 NR | Table 4 |
| BacktrackAgent | backtracking | 속도 비율 0.451 / 0.517 / 0.482, 행동 실행 약 0.25초 | 복구가 비용을 더 느린 실행으로 옮김 | Table 4 |
| LongHorizonUI | 롤백 루프 | 평균 궤적 24.6 단계(최대 37), 검증기 선택에 따라 단계당 8.26초 → 5.74\~6.59초 | 롤백 검증기 호출 오버헤드 잔존 | Table 4 |
| GUI-explorer | 전이 채굴 | 상호작용 단계당 66초, ranker 28.5초, 채굴이 실행 시간의 42.9% | 전이 채굴이 주요 오버헤드 | Table 4 |
| WebOperator | 트리 탐색 | 행동 31.34회 vs 단순 방식 24.79회 (+6.55), 단계당 후보 최대 3개 | backtracking 이 행동 수를 늘림 | Table 4 |

### planner·시스템

| 논문 | 플랫폼 / 기제 | 보고된 효율 신호 | 보고 안 됨 / 옮겨 간 비용 | 위치 |
| --- | --- | --- | --- | --- |
| OSWorld-Human | 사람 궤적 대비 프로파일링 | agent 가 2.7\~4.3배 많은 단계, 반성이 과제 지연의 76\~96% | 프로파일링만, 최적화 없음 | Table 5, 6.1 |
| MMBench-GUI | 효율 인식 평가 | 50 단계 예산, 중복 단계 비용 7\~8, privacy noise 40%, specialist cost 16% | 비용을 드러낼 뿐 최적화하지 않음 | Table 5 |
| Think Twice, Click Once | 적응형 fast / slow 추론 | slow thinking 시 처리 시간 2.6 → 5.4초 | 추론 깊이가 약 2배 지연과 맞바꿈 | Table 5 |
| GUI-G1 | fast-thinking RL grounding | 출력 토큰 37 / 39 / 39(모바일 / 데스크톱 / 웹) vs InfiGUI-R1 107 / 107 / 114, 약 1/3 | wall-clock 지연 NR | Table 5 |
| AdaGUI-R1 | 추론 스케줄 | 불필요한 추론 토큰 40% 감소, 어려운 예시 스케줄에서 FLOPs 23.5% 추가 | 지연과 end-to-end 비용 NR | Table 5 |
| MobileUse | 필요 시 반성 | 반성 오버헤드를 10% 로 줄일 수 있음, 탐색은 앱당 최대 100 단계 × 단계당 19.5초 | 탐색 비용은 상각될 뿐 사라지지 않음 | Table 4, 5 |
| AgentCPM-GUI | 간결한 행동 공간 | 최근 4개 행동 / 이미지만 유지, max_new_tokens 2048 | 실제 출력 토큰 절감과 지연 NR | Table 5 |
| CORE | 로컬 - 클라우드 라우팅 | UI 노출 55.60% / 34.96% 감소, 지연은 기준선의 1.52\~1.66배, 클라우드 토큰 0.94\~1.15배 | 프라이버시 절감이 로컬 라우팅 지연과 맞바꿈 | Table 5 |
| UltraCUA | GUI / API 융합 | 전체 단계 11% 감소, 혼합 제어에서 14.9% 감소 | 도구 / API 라우팅 지연 NR | Table 5 |

표에서 반복되는 패턴: "보고 안 됨" 열에 가장 자주 나오는 것이 wall-clock 지연과 추가 모듈(검색기, 파서, 검증기) 비용이다. 절감 수치는 대개 토큰이나 FLOPs 이고, 과제 또는 단계 단위의 시간이 전후 비교로 같이 보고된 행은 소수다(ActionEngine, ST-Lite, V-Droid, LongHorizonUI, Think Twice Click Once, CORE).

## 한계와 주의

저자가 밝힌 것:

- 표의 수치는 메타 분석이 아니라 증거 원장이다. 저자 기준선 대비 값을 옮긴 것이라 논문 간 비교가 되지 않는다.
- 일부 항목은 "신흥 증거" 또는 "출판 전 신호"로 표시해 넣었다(GUI-Shepherd, SenseAct, WebOperator). UltraCUA 는 지위가 불안정하다고 적는다(참고문헌에 ICLR 2026 desk reject 로 기재).
- IntentCUA 는 이번 추출에서 공개 PDF 를 구하지 못해 효율 수치가 NR 이다.
- 분야 전체에 검증기 / 파서 / 오케스트레이션 비용을 매기는 공통 틀이 없다. 저자 스스로 이를 열린 문제로 든다.

읽으면서 보인 것:

- 워크숍 분량의 짧은 서베이다. 본문은 축별로 논문을 한두 문장씩 나열하는 수준이고, 기법 간 정량 비교나 저자 자신의 재현은 없다.
- 초록은 열린 문제 세 가지를 예고한다. 검증기 비용 회계, 벤치 간 비교 가능성, 그리고 실제 지연과 프라이버시 제약 아래에서 관측·메모리·실행을 공동 설계하는 문제다. 그런데 7절 본문은 두 가지만 다루고 공동 설계 논의는 6.2절 마지막 문장 정도다.
- 2.3절의 지표 어휘는 지연, 관측, 컨텍스트·메모리 세 범주에서 끝난다. 행동 축과 비용(달러, 단계 수)에 대한 지표 정의가 없다.
- 본문과 표가 어긋나는 곳이 있다. 5.2절에 나오는 ALTP 는 Figure 2 와 Table 4 에 없고, 부록 C 는 UltraCUA 를 "열린 문제 절에만 남겼다"고 하지만 실제로는 Figure 2 와 Table 5 에 있고 7절에는 없다. 같은 논문(OSWorld-Human)이 참고문헌에 두 번 들어가 있다.
- MMBench-GUI 의 "privacy noise 40%", "specialist cost 16%" 처럼 설명 없이 옮겨진 수치가 있어 원 논문 없이는 뜻을 알 수 없다.
- 다루는 문헌이 웹(DOM)과 모바일에 치우쳐 있다. Windows 데스크톱에서 접근성 정보 없이 스크린샷만으로 동작하는 경우는 효율 근거가 ScreenSpot-Pro, OSWorld-Human 등 일부뿐이다.
- 녹화나 시연을 재생하는 계열은 ActionEngine, Mobile-Agent-E, Auto-Intent 정도만 "행동 추상화 / 탐색 제어" 아래에 들어가 있고, 독립된 분류로 다루지 않는다.

## arc-engine 에 주는 시사점

네 축을 arc-engine 의 구조에 대어 본다.

**축 1 관측 - "VLM 1회로 탐색 영역을 좁힌다"와 직접 닿는다.**

- 영역 집중으로 가는 방향은 서베이의 수렴점(전역에서 국소로)과 일치한다. 다만 서베이가 모은 수치는 zoom 을 반복하는 방식의 대가를 보여 준다. RegionFocus 는 궤적 오버헤드 66.8% 와 단계 수 19.74% 증가, DiMo-GUI 는 zoom 최대 7회, R-VLM 은 추론 지연 최대 2배다. 이 수치들은 2-stage locator 를 일부러 가져오지 않고 "1회 호출 + CV 확정"으로 간 결정과 같은 쪽을 가리킨다(원 논문 미확인).
- GUI-Actor 의 "좌표를 디코딩하지 않고 후보 영역을 낸다"는 발상은 "VLM 은 영역만 좁히고 좌표는 CV 가 정한다"는 계약과 구조가 닮았다. VLM 에게 점 대신 영역을 묻는 프롬프트 형태를 prototype 후보로 둘 만하다.
- 텍스트 관측 축소(DOM / AxTree)는 arc-engine 의 입력이 프레임이라 쓸 일이 거의 없다.
- 관측 지표 어휘의 `perception calls` 는 스크린샷, crop, OCR, VLM 호출을 따로 센다. arc-engine 벤치도 VLM 호출에 더해 OCR 확인 호출과 crop 수를 단계별로 남겨야 한다는 근거가 된다.

**축 2 컨텍스트·메모리 - 대부분 구조로 이미 피해 간다.**

- 계획을 workflow.json 이 들고 있고 모델은 단계 하나만 보므로, 이력 요약 / look-back 계열이 풀려는 "컨텍스트 증가" 문제가 생기지 않는다. 이 축의 기법을 새로 들일 이유가 지금은 없다.
- KV-cache 압축(GUI-KV, ST-Lite)은 서빙 쪽 최적화다. ST-Lite 가 보고한 가속은 decode 쪽에 몰려 있고 prefill 은 약 1.0배다. 그래서 출력이 짧은 grounding 호출에서는 효과가 작을 수 있다. 사내 서빙 구성에 달린 문제라 "사내 확인 필요".

**축 3 행동 - arc-engine 의 본체가 여기 속한다.**

- `녹화 -> workflow.json -> 재생`은 서베이 분류로 "행동 추상화"의 프로그램화 쪽(ActionEngine)이다. ActionEngine 의 보고값(모델 호출 10.2 → 1.8회, 지연 237.5 → 118.3초)은 같은 방향의 기대치를 주지만, 서베이는 컴파일러, 검증기, 첫 복구 지연이 "옮겨 간 비용"으로 남는다고 적는다. arc-engine 에서는 confirm 게이트의 OCR 호출과 검토 대기 처리가 그 옮겨 간 비용에 해당하므로 벤치에서 따로 세야 한다.
- Mobile-Agent-E 의 "전제조건이 붙은 shortcut", SenseAct 의 "typed commitment + 사후 조건 검사"는 "단계마다 근거 프레임과 기대 결과를 적는다", "클릭 후 기대 화면이 안 나오면" 계약에 대응하는 문헌 사례다. SenseAct 쪽의 주장은 이렇다. 기대 결과를 자유 문장 대신 검사 가능한 타입(특정 영역의 라벨, 화면 상태 비교)으로 적으면 사후 확인에 큰 모델을 부르지 않아도 된다.
- 실행 전 검증(V-Droid, VeriSafe Agent)은 "확인이 안 되면 클릭하지 않는다"와 같은 위치다. VLM 답이 낮은 CV 점수를 덮지 않는다는 규칙은 서베이에 대응 항목이 없다. arc-engine 고유의 제약이다.
- **안 맞는 것: backtracking 과 탐색.** BacktrackAgent, LongHorizonUI 의 롤백, LASER / WebOperator 의 탐색은 틀린 행동을 한 뒤 되돌리는 것을 전제로 한다. arc-engine 은 "같은 클릭을 자동 재시도하지 말고 화면을 다시 관찰한다"이고 잘못된 클릭 자체를 막는 쪽이다. 서베이 수치도 WebOperator 가 행동을 6.55회 더 쓰고 BacktrackAgent 가 실행을 느리게 한다고 적는다. 자유 탐색(GUI-explorer, MobileUse 의 앱당 최대 100 단계)은 녹화가 그 역할을 대신하므로 필요 없다.
- CoAct-1 식 "GUI 대신 코드 / API 로" 라우팅은 서베이의 다섯 번째 수렴점이지만, 대상 앱에 다른 접점이 있는지는 여기서 정할 수 없다("사내 확인 필요").

**축 4 planner·시스템 - thinking 과 검증 비용.**

- OSWorld-Human 의 "반성이 과제 지연의 76\~96%"는 검증을 모델의 반성 호출로 하면 그것이 지연을 지배한다는 관측이다. 확인을 OCR 과 CV 로 하고 VLM 반성 단계를 두지 않는 현재 계약의 근거로 쓸 수 있다.
- GUI-G1("긴 chain-of-thought 가 grounding 에 해가 될 수 있다", 출력 토큰 약 1/3), Think Twice, Click Once(slow thinking 이 2.6 → 5.4초), AdaGUI-R1 은 grounding 호출에서 thinking 을 끄는 것이 기본값이어야 한다는 쪽의 증거다. 다음 할 일에 적힌 "thinking 끄기 인자 추가"의 우선순위를 뒷받침한다. 모호한 단계에서만 추론을 켜는 선택적 방식을 쓰면 "모호할 때만 VLM 1회"와 같은 구조로 한 단계 더 나눌 수 있다. 다만 켰을 때 정확도가 오르는지는 직접 재야 한다.
- 출력 토큰이 지연을 좌우하므로 AgentCPM-GUI 의 간결한 행동 공간(짧은 출력)은 응답 형식을 좌표 / 영역 하나로 짧게 고정하는 설계와 맞는다.
- CORE 는 로컬 / 클라우드 분할로 UI 노출을 줄이는 대신 지연이 1.52\~1.66배가 됐다고 보고한다. "실제 업무 화면은 외부 라우터로 보내지 않는다" 규칙과 주제가 겹치지만, arc-engine 은 화면 종류에 따라 전송 자체를 막는 정책이라 라우팅 기법을 들일 대상은 아니다.

**벤치 설계로 옮길 것.**

- 효과와 효율을 분리해 보고하라는 원칙은 "모델 호출 성공과 단계 성공을 따로 센다"와 같다.
- `logs/vlm_calls.jsonl` 집계에 2.3절 어휘를 맞추면 외부 문헌과 대조하기 쉽다: 호출별 inference latency, 단계별 per-step latency(관측 - 판단 - 입력 - 확인 한 바퀴), 과제별 end-to-end latency, 단계별 perception call 수(스크린샷 / crop / OCR / VLM 구분). TTFT / TPOT 는 스트리밍을 켜야 잴 수 있다.
- 서베이의 가장 쓸모 있는 습관은 "옮겨 간 비용" 열이다. prototype 을 비교할 때 VLM 호출이 줄었다는 것만 적지 말고 그 대신 늘어난 것(OCR 호출, CV 시간, 검토 대기 비율)을 같은 표에 적는다.

**주의.** 이 서베이의 수치로 모델이나 기법을 고르면 안 된다. 원 논문의 자기 보고값이고 대부분 웹 / 모바일 환경이며, 합성 화면과 Windows 렌더링의 차이도 반영돼 있지 않다. 방향을 정하는 데만 쓰고 최적점은 자체 벤치 측정값으로 고른다.

## 확인하지 못한 것

- 인용된 개별 논문 전부. 위 표의 수치는 서베이 Table 2\~5 를 옮긴 것이며 원 논문에서 평가 설정(과제 수, 기준선, 모델)을 확인하지 않았다. 서베이도 대부분의 행에 평가 설정을 적지 않는다.
- MMBench-GUI 의 "redundant-step cost EQ2", "privacy noise", "specialist cost", SecAgent 의 "ITC", BacktrackAgent 의 "speed ratio" 가 정확히 무엇을 재는 지표인지. 서베이에 정의가 없다.
- 2.3절 지표 목록이 세 범주에서 끝나는 것이 의도인지 누락인지. PDF 와 HTML 판 모두 3번에서 끝난다.
- 워크숍 채택본과 arXiv v1 이 같은 판인지.
