# Travel_rian 릴스 썸네일 템플릿

대표님이 확정한 Travel_rian 썸네일 스타일입니다. 모든 여행 릴스 커버는 이 규칙을 따릅니다.
기준 예시: 「파리에서 가장 낭만적인 5분」, 「다낭 공항에서 무료로 픽업받는 법」

## 레이아웃 (1080×1920 기준)

| 요소 | 규칙 |
|---|---|
| 정렬 | **왼쪽 정렬**. 가운데 정렬 아님 |
| 왼쪽 여백 | 80~140px (피사체를 피해서 조정) |
| 1. 빨간 바 | 가로 62px × 세로 8px, 색 `#BB3A36` 계열(살짝 톤다운된 빨강) |
| 2. 라벨 | `TRAVEL_RIAN`, 대문자, 자간 넓게(약 0.4em), 작은 크기(22px 안팎), 크림색 |
| 3. 한글 제목 | 굵은 고딕(Bold), 약 72px, 크림색 `#F3ECDF`, 2~3줄로 수동 줄바꿈 |
| 4. 영어 부제 | 일반 굵기(Regular), 약 34px, 크림색, 1~2줄 |
| 순서 | 빨간 바 → 라벨 → 한글 제목 → 영어 부제 (위에서 아래로) |
| 세로 위치 | 화면 상단 1/4~1/3 지점. 인스타 그리드 4:5 크롭 안쪽(y 285~1635) |

## 스타일 규칙

- 텍스트는 **흰색이 아닌 크림색**(`#F3ECDF`)
- **외곽선(stroke) 없음**. 아주 옅은 그림자만 사용
- 배경에 띠·박스·진한 그라데이션 없음. 사진을 그대로 살림
- 제목은 피사체(에펠탑, 인물 등)를 가리지 않게 빈 하늘이나 여백에 배치
- 영어 부제는 짧고 감성적으로 (예: `Five magical minutes in Paris`, `Free Airport Pickup in Da Nang`)
- 배경 사진은 원본 색감을 살리되 살짝 깊고 선명하게

## 생성 방법

```bash
python3 travel_rian/make_thumbnail.py \
  --image 배경.jpg --out cover.jpg \
  --title "파리에서 가장|낭만적인|5분" \
  --en "Five magical|minutes in Paris" \
  --x 80 --y 500
```

- `|`는 줄바꿈입니다.
- 폰트: Noto Sans KR (`npm pack @expo-google-fonts/noto-sans-kr`로 받은 `package/` 폴더를 `--font-dir`로 지정)

## 기준 예시 이미지

- `examples/paris_5min.png`: 파리에서 가장 낭만적인 5분
- `examples/danang_airport_pickup.png`: 다낭 공항에서 무료로 픽업받는 법

파리 예시 재현 옵션: `--x 80 --y 498 --focus-x 0.47 --brightness 0.8`
