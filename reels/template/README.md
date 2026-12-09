# 트래블리안 릴스 자막 템플릿 (v1, 그랜드브리오 다낭에서 확정)

| 항목 | 값 |
|---|---|
| 기본 글씨 | 따뜻한 화이트 `#FFF9F0` (ASS `&H00F0F9FF`) |
| 강조 글씨 | 소프트 코랄 `#E88B7D` (ASS `&H007D8BE8`) |
| 한글 | Pretendard SemiBold 76, 테두리 3, 팝인 효과 |
| 영어 | Pretendard Regular 46, 테두리 1.8 |
| 엔딩 장소명 | Pretendard Bold 150 웜화이트 + 부제 SemiBold 64 코랄 |
| 시그니처 문구 | 직접 다녀온 여행지, 또 가고 싶은 곳들. / Follow for more travel inspiration. |
| 화면 | 1080x1920, 30fps, 컷 0.6~2.5초, 총 20초 내외 |

- `travelrian_subtitle_template.ass`: 스타일 + 예시 이벤트. 시간/문구만 바꿔 사용
- `build_reel.py`: 영상·사진 컷 편집 스크립트 (plan 목록만 수정)
- `grandvrio_subs.ass`: 그랜드브리오 편 실제 자막
- 렌더: `ffmpeg -i cut.mp4 -vf "ass=subs.ass" ...` (Pretendard 폰트 설치 필요)
