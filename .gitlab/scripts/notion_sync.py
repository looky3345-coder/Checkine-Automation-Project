import os
import re
from notion_client import Client

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
NOTION_PAGE_ID = os.environ["NOTION_PAGE_ID"].replace("-", "")

client = Client(auth=NOTION_TOKEN)


def parse_inline(text):
    """굵게(**) 처리만 지원하는 간단한 인라인 파서"""
    parts = []
    segments = re.split(r'(\*\*[^*]+\*\*)', text)
    for seg in segments:
        if seg.startswith("**") and seg.endswith("**"):
            parts.append({"type": "text", "text": {"content": seg[2:-2]}, "annotations": {"bold": True}})
        elif seg:
            parts.append({"type": "text", "text": {"content": seg}})
    return parts or [{"type": "text", "text": {"content": text}}]


def md_to_blocks(content):
    blocks = []
    lines = content.split("\n")
    in_code = False
    code_lang = ""
    code_lines = []

    for line in lines:
        # 코드 블록 처리
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = line[3:].strip() or "plain text"
                code_lines = []
            else:
                blocks.append({
                    "type": "code",
                    "code": {
                        "rich_text": [{"type": "text", "text": {"content": "\n".join(code_lines)}}],
                        "language": code_lang if code_lang in [
                            "python", "javascript", "typescript", "bash", "sql",
                            "yaml", "json", "html", "css", "plain text"
                        ] else "plain text"
                    }
                })
                in_code = False
                code_lines = []
            continue

        if in_code:
            code_lines.append(line)
            continue

        # 구분선
        if line.strip() in ("---", "***", "___"):
            blocks.append({"type": "divider", "divider": {}})
            continue

        # 헤딩
        if line.startswith("### "):
            blocks.append({"type": "heading_3", "heading_3": {"rich_text": parse_inline(line[4:])}})
        elif line.startswith("## "):
            blocks.append({"type": "heading_2", "heading_2": {"rich_text": parse_inline(line[3:])}})
        elif line.startswith("# "):
            blocks.append({"type": "heading_1", "heading_1": {"rich_text": parse_inline(line[2:])}})

        # 체크리스트
        elif line.startswith("- [x] ") or line.startswith("- [X] "):
            blocks.append({"type": "to_do", "to_do": {"rich_text": parse_inline(line[6:]), "checked": True}})
        elif line.startswith("- [ ] "):
            blocks.append({"type": "to_do", "to_do": {"rich_text": parse_inline(line[6:]), "checked": False}})

        # 들여쓰기 목록
        elif line.startswith("  - "):
            blocks.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": parse_inline(line[4:])}})

        # 일반 목록
        elif line.startswith("- "):
            blocks.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": parse_inline(line[2:])}})

        # 테이블 행 (간단히 단락으로)
        elif line.startswith("|") and not re.match(r"^\|[-| ]+\|$", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            text = "  |  ".join(c for c in cells if c)
            if text:
                blocks.append({"type": "paragraph", "paragraph": {"rich_text": parse_inline(text)}})

        # 일반 단락
        elif line.strip():
            blocks.append({"type": "paragraph", "paragraph": {"rich_text": parse_inline(line)}})

    return blocks


def clear_page(page_id):
    while True:
        result = client.blocks.children.list(block_id=page_id)
        children = result.get("results", [])
        if not children:
            break
        for block in children:
            client.blocks.delete(block_id=block["id"])


with open("README.md", "r", encoding="utf-8") as f:
    content = f.read()

print("🗑️  기존 Notion 페이지 내용 삭제 중...")
clear_page(NOTION_PAGE_ID)

blocks = md_to_blocks(content)
print(f"📝 총 {len(blocks)}개 블록 생성, Notion 업로드 중...")

# Notion API 한 번에 최대 100개 블록
for i in range(0, len(blocks), 100):
    client.blocks.children.append(block_id=NOTION_PAGE_ID, children=blocks[i:i + 100])

print(f"✅ Notion 동기화 완료! ({len(blocks)} 블록)")
