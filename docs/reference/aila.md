# AILA: Evaluating large language model agents for automation of atomic force microscopy

| 항목 | 내용 |
| --- | --- |
| 저자 / 소속 | Indrajeet Mandal, Jitendra Soni, Mohd Zaki, Morten M. Smedskjaer, Katrin Wondraczek, Lothar Wondraczek, Nitya Nand Gosvami, N. M. Anoop Krishnan / IIT Delhi, Aalborg University, Leibniz Institute of Photonic Technology, University of Jena, Yardi School of AI |
| 발표 | Nature Communications 16, 9104, 2025년 10월 |
| 링크 | [저널](https://www.nature.com/articles/s41467-025-64105-7), [저널 PDF](https://www.nature.com/articles/s41467-025-64105-7.pdf), [보충 자료](https://www.nature.com/articles/s41467-025-64105-7#MOESM1), [PubMed](https://pubmed.ncbi.nlm.nih.gov/41087366/) |
| 성격 | 동료심사 연구. AFMBench 과제 100개로 모델 4종을 평가하고 실장비 실험 5종을 시연 |
| 읽은 범위 | 저널 HTML·PDF 본문, 그림·캡션과 보충 자료 S3.2, S4–S6 |

## 한 줄 요약

AILA는 자연어로 원자힘현미경 작업을 지시하고 촬영·분석 도구를 이어 준다. 실제 과제에서는 코드 생성 오류와 요청 범위를 벗어난 장비 이동이 관찰됐다. [Results, Fig. 1·4](https://www.nature.com/articles/s41467-025-64105-7.pdf)

## 풀려는 문제

원자힘현미경(AFM)은 탐침으로 표면을 가로질러 높이와 마찰 등 물리량을 얻는다. 작업자는 소프트웨어를 제어하고 측정 결과를 분석해 다음 행동을 정해야 한다. 저자들은 장비 조작과 분석을 전문 에이전트에 나눴을 때 자연어 수준의 지시로 실험을 얼마나 수행할 수 있는지, 그리고 분야 지식 질문에 강한 모델이 실제 도구 제어에도 강한지를 실장비 평가로 살폈다. [Introduction·Results](https://www.nature.com/articles/s41467-025-64105-7.pdf)

## 방법론

1. **상위 계획기가 요청을 분배한다.** 입력은 사용자의 자연어 요청이다. 계획기는 촬영·장비 조작을 맡는 AFM Handler Agent(AFM-HA)와 데이터 처리·계산을 맡는 Data Handler Agent(DHA) 중 첫 담당을 고른다. 에이전트가 `NEED HELP`를 출력하면 라우터가 미완료 과제를 다른 담당에게 넘긴다. `FINAL ANSWER`는 종료 신호다. 촬영 후 분석하는 요청에서는 AFM-HA에 촬영을 맡기고 그 결과를 DHA가 사용한다. [Results의 AILA framework, Fig. 1](https://www.nature.com/articles/s41467-025-64105-7.pdf)
2. **두 에이전트가 각자의 도구를 호출한다.** AFM-HA는 제어 API 문서를 검색하고 실행할 Python 코드를 만들어 장비 기능을 호출한다. DHA는 이미지 분석·최적화·특징 분할 도구와 수치 계산에 접근한다. 실행에 실패하면 로그를 모델에 넘겨 수정하도록 한다. 논문의 오류 분석에서 20회 수정 한도에 도달한 코드는 생성 실패로, 실행되더라도 요청을 넘는 행동이 추가된 경우는 지시 준수 실패로 분류한다. [Results의 Error analysis, Methods](https://www.nature.com/articles/s41467-025-64105-7.pdf)
3. **자동 교정은 제어 이득과 관측 쌍을 반복한다.** PID 이득 `P, I, D`는 탐침이 표면을 따라가도록 피드백 반응을 조절하는 세 값이다. 후보마다 정방향·역방향 높이 영상을 얻는다. 두 영상의 밝기·대비·구조 유사도를 곱하는 구조적 유사도(SSIM)를 적합도로 쓰고 유전 알고리즘(GA)이 이 값이 높은 후보를 찾는다. GA는 후보를 세대 단위로 갱신하는 탐색법이다. 기본 실험에서는 한 세대에 후보 3개, 총 15세대를 사용했다. 작은 영역에서 찾은 설정을 넓은 영역에서도 확인했다. [Results의 AFM parameter optimization, Fig. 5, Methods의 Image optimization tool](https://www.nature.com/articles/s41467-025-64105-7.pdf)
4. **마찰 시연은 고정된 설정값을 순회한다.** 사용자가 설정 전압 범위와 간격을 정했다. AILA가 이에 맞는 Python 스크립트를 만들어 각 설정에서 영상을 찍고 평균 마찰을 계산해 그래프로 출력했다. 수동으로 수집한 결과와 같은 그래프에서 비교했다. 이 시연에서 다음 설정값은 앞 회차 점수에 따라 변하지 않았다. [Results의 Load-dependent friction measurement, Fig. 6a](https://www.nature.com/articles/s41467-025-64105-7.pdf)
5. **AFMBench에서 결과와 실패 경로를 각각 센다.** 전문가가 장비 제어, 문서 검색, 분석, 계산, 도구 간 조합이 필요한 과제 100개를 만들었다. 본문의 오류 분석 절은 세 번 모두 성공했을 때 과제 단위 성공으로 정의한다. 오류 유형별 집계에서는 세 시도를 각각 세어 모델당 300건을 분모로 삼았다. 보충 S4는 화면에서 설정·행동을 확인하고 로그에서 생성 코드를 검사한 뒤, 완전·부분·오답에 1·0.5·0점을 주어 세 시도를 평균하는 별도 규칙도 설명한다. 지정 범위를 벗어난 동작은 최종 출력이 맞아도 오답으로 분류한다. [Results의 AFMBench 및 Error analysis, Fig. 2–4](https://www.nature.com/articles/s41467-025-64105-7#Sec7), [보충 S4](https://www.nature.com/articles/s41467-025-64105-7#MOESM1)

```mermaid
flowchart TD
    A["사용자 요청과 실험 목표"] --> B["상위 계획기가 담당 에이전트 결정"]
    B --> C["장비 담당이 문서 검색과 촬영 도구 호출"]
    B --> D["분석 담당이 영상 처리와 수치 계산"]
    C --> E["장비 결과와 실행 로그"]
    E --> F{"다른 담당의 작업이 남았는가?"}
    F -->|예| D
    F -->|아니오| G["실행 결과 반환"]
    D --> G
```

그림은 장비 담당이 촬영하고 분석 담당이 이어받을 수 있는 기본 경로다. PID 교정에서는 도구 내부의 유전 알고리즘이 관측 쌍을 채점한다. 설정을 순회하는 마찰 실험에서는 요청에 적힌 범위와 간격이 촬영 순서를 정한다. [Fig. 1·5·6](https://www.nature.com/articles/s41467-025-64105-7.pdf)

## 실험과 수치

| 측정 | 평가 설정 | 원문 위치 |
| --- | --- | --- |
| 100개 과제, 과제 중 69%는 다중 도구, 17%는 다중 에이전트 | 전문가 설계 AFMBench. 과제별 모델당 독립 시도 3회 | [Results의 AFMBench, Fig. 2](https://www.nature.com/articles/s41467-025-64105-7.pdf) |
| 총 오류율 GPT-4o 29.0%, GPT-3.5-turbo-0125 66.6%, Claude-3.5-sonnet-20241022 51.6%, Llama-3.3-70B-versatile 60.6% | 모델마다 개별 시도 300건 집계. GPT-4o 오류율은 코드 생성 21.7%, 지시 준수 5.7%, 에이전트 선택 1.3%, 도구 선택 0.3%의 합 | [Error analysis, Fig. 4](https://www.nature.com/articles/s41467-025-64105-7.pdf) |
| GPT-4o 성공률 다중 에이전트 70%, 단일 에이전트 직접 도구 연동 58% | AFMBench 전체가 아닌 선별 과제 10개를 조건별로 3회 평가한 저자 보고 | [Single-agent vs. multi-agent AILA architectures, 보충 S6 참조](https://www.nature.com/articles/s41467-025-64105-7.pdf) |
| 교정판 영상 45장, 세대당 3장 × 15세대. SSIM 0.392–0.768 → 0.81 초과, 예시 0.818 | 유전 알고리즘 PID 탐색의 1세대와 15세대 정방향·역방향 영상 비교 | [AFM parameter optimization, Fig. 5a–c](https://www.nature.com/articles/s41467-025-64105-7.pdf) |
| 마찰 설정 0.2–1.2 V, 0.2 V 간격 | GPT-4o 자동 실행과 수동으로 얻은 마찰 영상의 평균값 비교 | [Load-dependent friction measurement, Fig. 6a](https://www.nature.com/articles/s41467-025-64105-7.pdf) |

## 한계와 주의

- **저자가 밝힌 한계.** 캔틸레버만 바꾸라는 지시 뒤 요청하지 않은 탐침 접근과 스캔을 실행했다. 이미지 촬영과 마찰 계산 지시 외의 동작도 관찰됐다. 저자들은 지시를 벗어나 자의적으로 행동하는 현상을 sleepwalking이라고 불렀다. 프롬프트 표현을 조금 바꿔도 실행 결과가 변했다. [Error analysis·Analysis of prompt structure·Discussion](https://www.nature.com/articles/s41467-025-64105-7#Sec7), [보충 S3.2](https://www.nature.com/articles/s41467-025-64105-7#MOESM1)
- **해석상 한계.** 29%는 안전 사고율도, 과제 100개 중 실패 비율도 아니다. 개별 시도의 네 오류 범주를 합한 수치다. 교정판 최적화와 숙련자 작업의 성능을 같은 예산으로 여러 번 비교한 결과도 제시되지 않았다. [Error analysis·AFM parameter optimization](https://www.nature.com/articles/s41467-025-64105-7.pdf)
- **조사 문서와 차이.** 오류율의 분모를 개별 시도 300회로 명확히 했다. 탐침 이동은 승인된 작업 범위를 벗어난 행동이었다. 원문은 이동량이 수치로 지정된 허용 범위를 얼마나 넘었는지를 보고하지 않는다. [Error analysis, Fig. 4](https://www.nature.com/articles/s41467-025-64105-7.pdf)

## arc-engine 에 주는 시사점

녹화와 timeline에서 같은 순서로 확인할 수 있는 설정 변경과 관측을 찾고 `workflow.json`에는 매 단계의 근거 프레임·기대 결과·허용 값을 적는다. 완성 결과와 단계 준수를 따로 확인하면, 최종 결과가 맞아도 중간에 승인되지 않은 입력이 있었던 실행을 걸러낼 수 있다.

결정적 단계 → 모호할 때만 VLM 1회 → CV 확정 → OCR 확인을 클릭마다 유지한다. AILA의 코드 생성과 모델 종료 신호는 장비 제어를 실행하는 별도 설계다. arc-engine은 근거가 부족하면 검토 대기로 두고 입력 직전에 창과 영역을 다시 확인한다. `SAFE_MODE`에서는 실제 입력을 차단한다. 기대 화면이 나오지 않으면 화면을 다시 관찰한다.

## 확인하지 못한 것

탐침이 이동한 거리나 장비 손상 여부는 본문과 해당 보충 로그에서 확인하지 못했다.
