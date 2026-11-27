# TEM Agent: TEM Agent: enhancing transmission electron microscopy with modern AI tools

| 항목 | 내용 |
| --- | --- |
| 저자 / 소속 | Morgan K. Wall, Alexander J. Pattison, Edward S. Barnard, Stephanie M. Ribet, Peter Ercius / Molecular Foundry, Lawrence Berkeley National Laboratory |
| 발표 | arXiv:2511.08819, 2025년 11월. npj Computational Materials 12, 316, 2026년 6월 공개 및 9월 최종본 |
| 링크 | [저널](https://www.nature.com/articles/s41524-026-02103-z), [저널 PDF](https://www.nature.com/articles/s41524-026-02103-z.pdf), [arXiv 초록](https://arxiv.org/abs/2511.08819), [arXiv PDF](https://arxiv.org/pdf/2511.08819v1) |
| 성격 | 동료심사 실장비 사례 연구. 단일 투과전자현미경에서 초점, 단층 촬영, 이력 활용, 4D-STEM 실험을 시연 |
| 읽은 범위 | arXiv 초록과 v1 전문, 저널 최종 PDF의 본문 및 그림·캡션. 시사점과 수치 표는 저널판 기준 |

## 한 줄 요약

사용자가 자연어로 관측 목표를 지정하면 LLM이 정해진 도구를 조합하고 장비 쪽 코드는 촬영과 영상 통계 계산을 맡는다. [저널 Results·Methods](https://www.nature.com/articles/s41524-026-02103-z)

## 풀려는 문제

투과전자현미경(TEM) 실험에는 초점 조정, 검출기 제어, 데이터 조회처럼 서로 다른 도구를 오가는 일이 많다. 고정 스크립트는 정형 작업의 반복에 적합하다. 연구자는 시료와 목표에 따라 그 작업을 다시 조합해야 한다. 논문은 기본 기능을 도구로 제공하면 전용 학습을 거치지 않은 LLM도 자연어 목표를 실행 순서로 바꿀 수 있다고 보고 시연했다. [저널 Introduction](https://www.nature.com/articles/s41524-026-02103-z)

## 방법론

1. **조작의 범위를 도구로 정의한다.** MCP(Model Context Protocol)는 모델 클라이언트가 도구와 리소스를 호출하는 인터페이스다. 연구진은 현미경 설정 조회·변경과 촬영, 검출기, 현미경 데이터 목록, 4D-STEM 데이터 관리·처리를 네 서버로 제공했다. 모델에 제공한 조작은 미리 작성한 기능에 한정했다. 모델은 도구가 돌려주는 현재 값과 읽기 전용 리소스의 용어 정의를 대화 문맥으로 사용한다. 예를 들어 단층 촬영에서 말하는 기울임이 어떤 축인지 리소스가 알려 준다. [저널 Fig. 1, Results의 Simple microscope operations, Methods](https://www.nature.com/articles/s41524-026-02103-z)
2. **촬영 코드가 원본과 측정값을 나눠 반환한다.** 입력은 검출기, 스캔 픽셀 수, 체류 시간 같은 설정이다. 촬영 도구가 설정과 검출기 연결을 정해진 순서로 처리한다. 원본은 고유 파일명으로 저장하며 모델에는 파일명과 밝기의 최솟값·최댓값·표준편차를 보낸다. 표준편차는 픽셀 밝기가 평균에서 얼마나 퍼지는지 나타내며 이 시연의 초점 품질 대리 지표다. 전체 영상을 모델에 넘긴 실험에서는 토큰이 늘고 해석 결과가 고르지 않았다. [저널 Results·Discussion·Methods](https://www.nature.com/articles/s41524-026-02103-z)
3. **단순 초점 시연은 최근 두 관측값을 비교했다.** Claude Sonnet 4.5가 20 nm 간격으로 디포커스(초점 위치에서 벗어난 정도)를 바꾸고 매번 촬영했다. 새 영상의 표준편차가 직전 값보다 낮아지면 한 단계 전 설정으로 되돌린 뒤 사진을 다시 찍었다. 입력은 자연어 목표와 영상 통계, 출력은 되돌린 설정과 저장 영상이다. 첫 하락에서 멈추는 순차 탐색이라 잡음이나 복수의 봉우리를 처리하는 전역 최적화로 해석할 수 없다. 현미경에는 별도로 베이지안 최적화를 실행하는 자동 초점 도구도 있다. [저널 Simple microscope operations, Methods의 Data acquisition](https://www.nature.com/articles/s41524-026-02103-z#Sec14)
4. **단층 촬영은 각도별 작업을 목록으로 만들었다.** 모델은 현재 장비 상태를 조회하고 지정 각도마다 기울임 → 초점 → 촬영을 계획했다. 각 단계에서는 작은 중앙 영역을 사용해 초점을 조정하고 촬영 영상은 다음 단계로 넘기기 전에 저장했다. 이 시연에서는 앞의 표준편차 하락 규칙 대신 전용 자동 초점 도구를 사용했다. [저널 Fig. 2, Methods의 Data acquisition](https://www.nature.com/articles/s41524-026-02103-z#Sec14)
5. **4D-STEM은 이력 조회와 계산 도구를 조합했다.** 4D-STEM은 스캔 위치마다 2차원 회절상을 기록한다. 모델은 과거 스캔에 붙은 조건과 현재 측정 조건을 조회한다. 연구진이 제공한 함수가 역공간 샘플링과 빔 수렴각으로 필요한 디포커스를 추정하고 인접 스캔에서 빔이 목표 비율만큼 겹치도록 위치 간격을 계산한다. 이 경로에 필요한 기하 계산은 도구 안에 있다. [저널 Fig. 3–4, Methods의 Data acquisition](https://www.nature.com/articles/s41524-026-02103-z#Sec14)

```mermaid
flowchart TD
    A["사용자가 영상 통계가 가장 높은 초점 요청"] --> B["에이전트가 초점 후보를 선택하고 도구 호출"]
    B --> C["촬영 도구가 영상 저장과 밝기 표준편차 계산"]
    C --> D{"직전보다 표준편차가 낮은가?"}
    D -->|아니오| B
    D -->|예| E["직전 설정으로 복귀하고 다시 촬영"]
```

이 그림은 논문에서 모델이 도구를 조합한 단순 초점 시연을 나타낸다. 촬영 도구가 표준편차를 계산하고 모델이 측정값을 비교한다. 단층 촬영 시연은 이 반복을 별도 자동 초점 도구 안에서 수행했다. [저널 Results·Methods](https://www.nature.com/articles/s41524-026-02103-z)

## 실험과 수치

| 측정 | 평가 설정 | 원문 위치 |
| --- | --- | --- |
| 단계 20 nm, 시연 중 최고 표준편차 1811.02, 복귀 후 재촬영 1805.81 | Claude Sonnet 4.5의 단순 초점 시연, 512 × 512 px 영상의 밝기 통계. 대조군 없음 | [저널 Simple microscope operations, Methods, Supplementary Movie 1](https://www.nature.com/articles/s41524-026-02103-z) |
| 0°–20°를 5° 간격으로 촬영 | 5개 기울임 각도. 각도 변경 후 전용 BO 도구가 중앙 256 × 512 px 영역으로 초점 조정 | [저널 Fig. 2, Methods](https://www.nature.com/articles/s41524-026-02103-z) |
| 디포커스 30.6 nm, 스캔 간격 약 2.2 Å | 겹침 85%, 역공간 샘플링 0.0218 Å⁻¹을 사용한 4D-STEM 실험 설정. 비교 성능 수치와는 구분 | [저널 Fig. 4, Methods](https://www.nature.com/articles/s41524-026-02103-z) |

## 한계와 주의

- **저자가 밝힌 한계.** 같은 프롬프트라도 호출 순서가 달라졌다. 영상의 직접 해석도 제한적이고 도구에 연결된 하위 장치만 조작할 수 있다. 기울이는 동안 관심 영역이 화면 밖으로 이동하는 문제에는 추적 기능이 더 필요하다. 저자들은 사람의 감독을 여전히 중요하게 본다. [저널 Results·Discussion](https://www.nature.com/articles/s41524-026-02103-z)
- **해석상 한계.** 단순 초점 시연은 최적값을 찾는 보편적 알고리즘의 검증으로 볼 수 없다. 절차별 반복 성공률, 장비 간 비교, API 호출의 안전 위반율 같은 통계는 본문에 제시되지 않는다. [저널 Results·Discussion](https://www.nature.com/articles/s41524-026-02103-z)
- **조사 문서와 비교.** 밝기 표준편차를 쓴 사례에서는 모델이 반복 순서를 결정했다. 코드가 반복을 맡는 자동 초점 도구도 별개로 제공했다. 두 시연을 한 가지 구조로 묶으면 모델이 반복을 주도한 사례가 빠진다. [저널 Simple microscope operations·Enabling complex workflows](https://www.nature.com/articles/s41524-026-02103-z)

## arc-engine 에 주는 시사점

녹화에서 설정값 근거 프레임과 조작 뒤 기대 화면을 timeline으로 연결하고 확인 가능한 단계만 `workflow.json`에 옮기면 단층 촬영처럼 반복되는 절차를 재생할 수 있다. 이미지 통계 또는 CV 점수 같은 좁은 출력은 검증에 유용하다. 이전 값으로 돌아가는 일도 별도 조작이므로 화면에서 현재 상태와 적용 가능성을 다시 확인한다.

클릭은 결정적 해석 → 모호할 때만 VLM 1회 → CV 좌표 확정 → OCR 확인 순이다. 창과 영역을 입력 직전에 재검사하고 `SAFE_MODE`는 실제 입력 어댑터에서 막는다. MCP 시연에서 모델이 정한 도구 호출 순서를 곧바로 화면 재생에 쓰면 이 계약이 요구하는 근거 프레임과 기대 상태가 빠진다.

## 확인하지 못한 것

보충 영상은 직접 재생하지 않았다. 실험 원본 데이터는 저자에게 요청해야 하므로 원본 영상에서 밝기 통계를 다시 계산하지 못했다. [저널 Data availability](https://www.nature.com/articles/s41524-026-02103-z#data-availability)
