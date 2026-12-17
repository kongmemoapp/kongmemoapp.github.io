"""
천자문 획순 데이터(assets/stroke_order.jsonl) 생성 스크립트.

원본: Make Me a Hanzi graphics.txt (https://github.com/skishore/makemeahanzi)
      Arphic Public License. 라이선스 원문은 assets/ARPHICPL.TXT 로 함께 배포한다.

원본의 각 줄(한 글자 JSON)을 고치지 않고 그대로 옮기되, 천자문 1,000자 중
  - 원본에 있고
  - 획 수가 chunjamun.json의 totalStrokes와 같은
글자만 남긴다. 획 수가 다른 글자는 중국 대륙식 글자 모양(辶, 阝 등)이라
국내 기준과 모양부터 달라서 앱에서 "획순 정보 없음"으로 처리한다.

사용법 (저장소 최상위에서):
    curl -L -o graphics.txt https://raw.githubusercontent.com/skishore/makemeahanzi/master/graphics.txt
    python tools/build_stroke_order.py graphics.txt
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "chunjamun_native" / "app" / "src" / "main" / "assets"
# 수정본 공개 위치 (Arphic Public License 2b항). kongmemoapp.github.io 저장소의 chunjamun/stroke-order/
PUBLIC_URL = "https://kongmemoapp.github.io/chunjamun/stroke-order/"


def main(graphics_path: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔에서도 한자를 출력
    chars = json.loads((ASSETS / "chunjamun.json").read_text(encoding="utf-8"))
    wanted = {c["hanja"]: c["totalStrokes"] for c in chars}

    kept = {}
    with open(graphics_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            ch = d["character"]
            if ch in wanted and len(d["strokes"]) == wanted[ch]:
                kept[ch] = line

    # 천자문 순서로 쓴다
    order = [c["hanja"] for c in chars if c["hanja"] in kept]
    notice = {
        "notice": (
            "Modified from Make Me a Hanzi graphics.txt "
            "(https://github.com/skishore/makemeahanzi), licensed under the Arphic Public License "
            "(see ARPHICPL.TXT). Modification: only characters of the Thousand Character Classic "
            "whose stroke count matches this app's data were kept; each kept line is unchanged. "
            f"Modified on {datetime.date.today().isoformat()} by tools/build_stroke_order.py. "
            f"The modified file is freely available at {PUBLIC_URL}"
        )
    }
    out = ASSETS / "stroke_order.jsonl"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(notice, ensure_ascii=False) + "\n")
        for ch in order:
            f.write(kept[ch] + "\n")

    missing = [c["hanja"] for c in chars if c["hanja"] not in kept]
    print(f"kept {len(order)} / {len(chars)} characters -> {out}")
    print(f"no stroke order ({len(missing)}): {''.join(missing)}")


if __name__ == "__main__":
    main(sys.argv[1])
