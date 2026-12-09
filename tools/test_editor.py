# editor.js (Ctrl+E 원고 편집 도구) 스모크 테스트 — playwright + 설치된 Edge
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BOOK = Path(__file__).resolve().parent.parent / "docs" / "book"
URL = (BOOK / "ch03.html").as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page()
    page.goto(URL)
    page.wait_for_load_state("networkidle")

    # MathJax 조판이 끝날 때까지 기다린다 (수식 TeX 복원 검사용)
    page.wait_for_function(
        "window.MathJax && MathJax.startup && MathJax.startup.document"
        " && document.querySelectorAll('mjx-container').length > 0",
        timeout=30000,
    )

    # 1) Ctrl+E → 편집 모드 (editor.js 가 이때 로드된다)
    page.keyboard.press("Control+e")
    page.wait_for_selector(".la-edit-banner")
    print("1. edit mode banner: OK")

    # 2) 수식이 든 문단 클릭 → 버튼 묶음
    para = page.locator("#sec1 ~ p", has_text="피타고라스 정리").first
    para.click()
    page.wait_for_selector(".la-edit-chooser")
    labels = page.locator(".la-edit-chooser button").all_inner_texts()
    print("2. chooser buttons:", labels)

    # 3) <문단 수정> → 대화창
    page.locator(".la-edit-chooser button", has_text="문단 수정").click()
    page.wait_for_selector("dialog.la-edit-dlg[open]")
    # 대화창이 열리면 본문 선택 모드는 해제되어야 한다
    page.wait_for_selector(".la-edit-banner", state="detached")
    print("   select mode released on dialog open: OK")
    loc_text = page.locator(".la-edit-loc").inner_text()
    orig = page.locator(".la-edit-orig").inner_text()
    label = page.locator(".la-edit-editlabel").inner_text()
    pre_filled = page.locator(".la-edit-text").input_value()
    print("3. dialog location:", loc_text)
    print("   edit label:", label)
    print("   original (first 120):", orig[:120])
    assert "\\(" in orig and "sqrt" in orig, "수식 TeX 복원 실패"
    assert pre_filled == orig, "수정 모드 미리 채움 실패"
    print("   math TeX recovered + prefill: OK")

    # 4) 내용 고치고 저장 → .md 다운로드
    page.locator(".la-edit-text").fill(orig + " (테스트 수정)")
    with page.expect_download() as dl:
        page.locator(".la-edit-foot button.save").click()
    download = dl.value
    out = BOOK.parent.parent / "tools" / "_dl" / download.suggested_filename
    out.parent.mkdir(exist_ok=True)
    download.save_as(out)
    print("4. downloaded:", download.suggested_filename)
    print("---- md file ----")
    print(out.read_text(encoding="utf-8"))

    # 5) 다른 방식(뒤 추가) + 코드 블록도 확인 — 선택 모드가 풀렸으니 다시 Ctrl+E
    page.keyboard.press("Control+e")
    page.wait_for_selector(".la-edit-banner")
    page.locator("#sec1 ~ p", has_text="피타고라스 정리").first.click()
    page.locator(".la-edit-chooser button", has_text="문단 뒤 추가").click()
    page.wait_for_selector("dialog.la-edit-dlg[open]")
    assert page.locator(".la-edit-text").input_value() == "", "추가 모드는 빈 입력이어야 함"
    print("5. add_after label:", page.locator(".la-edit-editlabel").inner_text())
    page.locator(".la-edit-foot button.cancel").click()

    page.keyboard.press("Control+e")
    page.wait_for_selector(".la-edit-banner")
    pre = page.locator("main.content pre").first
    pre.scroll_into_view_if_needed()
    pre.click()
    page.locator(".la-edit-chooser button", has_text="문단 수정").click()
    page.wait_for_selector("dialog.la-edit-dlg[open]")
    print("6. pre block location:", page.locator(".la-edit-loc").inner_text())
    print("   pre original (first 80):", page.locator(".la-edit-orig").inner_text()[:80])
    page.locator(".la-edit-foot button.cancel").click()

    # 7) Ctrl+E 로 켜고 끄기
    page.keyboard.press("Control+e")
    page.wait_for_selector(".la-edit-banner")
    page.keyboard.press("Control+e")
    page.wait_for_selector(".la-edit-banner", state="detached")
    print("7. toggle on/off: OK")

    browser.close()

print("ALL OK")
