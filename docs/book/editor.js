// 원고 편집 도구 — 저자용 (Ctrl+E)
// book.js 가 Ctrl+E 첫 입력 때 이 파일을 올린다. 일반 독자에게는 영향이 없다.
//
// 흐름: Ctrl+E → 편집 모드(문단에 마우스를 올리면 강조) → 문단 클릭 →
// <문단 수정> <문단 앞 추가> <문단 뒤 추가> <편집 지시> 선택 → 대화창에서 내용 작성 →
// [.md 파일로 저장] → 위치(장·절·문단 번호)·방식·내용이 담긴 .md 다운로드.
// 저장된 .md 는 LaTeX 원고 반영 작업(편집 작업)에 그대로 넘긴다.
//
// <편집 지시>는 문장을 직접 쓰지 않고 지시만 적는다("더 간결하게", "예시 추가" 등).
// 수정·추가 대화창에도 "기타 지시"(선택)를 덧붙일 수 있다.

window.laEditor = (function () {
  'use strict';

  // ---- 선택 가능한 블록의 종류 ----
  // 먼저 맞는 것을 쓰므로 구체적인 선택자를 앞에 둔다. 번호는 같은 종류끼리
  // 같은 절 안에서 센다("3.1절의 5번째 문단").
  var TYPES = [
    { sel: 'p',            key: 'p',    label: '문단' },
    { sel: 'h2',           key: 'h2',   label: '절 제목' },
    { sel: 'h3',           key: 'h3',   label: '소제목' },
    { sel: 'pre',          key: 'pre',  label: '코드·출력 블록' },
    { sel: 'figure.fig',   key: 'fig',  label: '그림' },
    { sel: 'ul',           key: 'list', label: '목록' },
    { sel: 'ol',           key: 'list', label: '목록' },
    { sel: 'details.box',  key: 'box',  label: '박스' },
    { sel: 'div.box',      key: 'box',  label: '박스' },
    { sel: '.table-wrap',  key: 'tbl',  label: '표' }
  ];
  var SELECTOR = TYPES.map(function (t) { return '.content ' + t.sel; }).join(', ');

  var ACTIONS = {
    modify:     { btn: '문단 수정',    editLabel: '수정된 문단',
                  desc: '아래 "대상 문단"을 "작성 내용"으로 교체한다' },
    add_before: { btn: '문단 앞 추가', editLabel: '앞에 추가할 내용',
                  desc: '아래 "대상 문단" 바로 앞에 "작성 내용"을 새 문단으로 추가한다' },
    add_after:  { btn: '문단 뒤 추가', editLabel: '뒤에 추가할 내용',
                  desc: '아래 "대상 문단" 바로 뒤에 "작성 내용"을 새 문단으로 추가한다' },
    instruct:   { btn: '편집 지시',   editLabel: '편집 지시',
                  desc: '아래 "대상 문단"을 "편집 지시"대로 고친다' +
                        ' (구체적인 문장은 편집 작업이 작성한다)',
                  instructOnly: true }
  };

  var active = false;
  var hoverEl = null;
  var chooser = null;   // 문단 클릭 시 뜨는 작은 버튼 묶음
  var dlg = null;       // 편집 대화창
  var ui = {};
  var current = null;   // { el, loc, action }

  // ---- 스타일 ----
  var css = '\n' +
    'body.la-editing .content :hover { }\n' +
    '.la-edit-hover { outline: 2px dashed #b8743a; outline-offset: 4px;\n' +
    '  cursor: pointer; background: rgba(184,116,58,.06); }\n' +
    '.la-edit-banner { position: fixed; left: 50%; bottom: 18px;\n' +
    '  transform: translateX(-50%); z-index: 9990; background: #1d2b4f;\n' +
    '  color: #fff; font-size: .82rem; padding: 8px 16px; border-radius: 20px;\n' +
    '  box-shadow: 0 4px 14px rgba(0,0,0,.25); pointer-events: none; }\n' +
    '.la-edit-chooser { position: absolute; z-index: 9991; background: #fff;\n' +
    '  border: 1px solid #d8dbe4; border-radius: 10px; padding: 6px;\n' +
    '  box-shadow: 0 6px 20px rgba(0,0,0,.18); display: flex; gap: 6px; }\n' +
    '.la-edit-chooser button { border: 1px solid #c9cdd8; background: #f6f7fa;\n' +
    '  border-radius: 7px; padding: 6px 10px; font-size: .8rem; cursor: pointer; }\n' +
    '.la-edit-chooser button:hover { background: #1d2b4f; color: #fff; }\n' +
    '.la-edit-chooser button.cancel { border: none; background: none; color: #999; }\n' +
    'dialog.la-edit-dlg { width: min(720px, 92vw); border: none; border-radius: 14px;\n' +
    '  padding: 0; box-shadow: 0 12px 40px rgba(0,0,0,.3); }\n' +
    'dialog.la-edit-dlg::backdrop { background: rgba(20,25,40,.45); }\n' +
    '.la-edit-head { display: flex; align-items: center; gap: 10px;\n' +
    '  padding: 14px 18px; background: #1d2b4f; color: #fff; }\n' +
    '.la-edit-head b { font-size: .95rem; font-weight: 600; }\n' +
    '.la-edit-mode { background: #b8743a; color: #fff; font-size: .75rem;\n' +
    '  padding: 3px 10px; border-radius: 12px; }\n' +
    '.la-edit-body { padding: 16px 18px; }\n' +
    '.la-edit-loc { font-size: .82rem; color: #555; margin-bottom: 12px; }\n' +
    '.la-edit-loc code { background: #f0f1f5; padding: 1px 6px; border-radius: 4px; }\n' +
    '.la-edit-sub { font-size: .8rem; font-weight: 600; color: #1d2b4f;\n' +
    '  margin: 10px 0 6px; }\n' +
    '.la-edit-orig { max-height: 180px; overflow: auto; background: #f6f7fa;\n' +
    '  border: 1px solid #e2e5ec; border-radius: 8px; padding: 10px 12px;\n' +
    '  font-size: .84rem; line-height: 1.6; white-space: pre-wrap; }\n' +
    '.la-edit-text { width: 100%; box-sizing: border-box; min-height: 160px;\n' +
    '  border: 1px solid #c9cdd8; border-radius: 8px; padding: 10px 12px;\n' +
    '  font-size: .88rem; line-height: 1.6; font-family: inherit; resize: vertical; }\n' +
    '.la-edit-text:focus { outline: 2px solid #b8743a; }\n' +
    '.la-edit-note { min-height: 64px; }\n' +
    '.la-edit-sub .opt { font-weight: 400; color: #999; }\n' +
    '.la-edit-foot { display: flex; justify-content: flex-end; gap: 8px;\n' +
    '  padding: 12px 18px 16px; }\n' +
    '.la-edit-foot button { border-radius: 8px; padding: 8px 16px;\n' +
    '  font-size: .85rem; cursor: pointer; border: 1px solid #c9cdd8;\n' +
    '  background: #fff; }\n' +
    '.la-edit-foot button.save { background: #b8743a; border-color: #b8743a;\n' +
    '  color: #fff; font-weight: 600; }\n' +
    '.la-edit-foot button.save:hover { background: #9c5f2c; }\n' +
    '.la-edit-toast { position: fixed; left: 50%; bottom: 64px;\n' +
    '  transform: translateX(-50%); z-index: 9992; background: #2e7d32;\n' +
    '  color: #fff; font-size: .82rem; padding: 8px 16px; border-radius: 20px;\n' +
    '  transition: opacity .4s; }\n';

  function injectStyle() {
    if (document.getElementById('la-edit-style')) return;
    var st = document.createElement('style');
    st.id = 'la-edit-style';
    st.textContent = css;
    document.head.appendChild(st);
  }

  // ---- 위치 계산 ----

  // 이 페이지가 무엇인지 (ch03 / apxa / front)
  function pageName() {
    var m = location.pathname.match(/([^\/]+)\.html?$/);
    return m ? m[1] : 'index';
  }

  function chapterLabel() {
    var ind = document.querySelector('.ch-indicator');
    if (ind && ind.textContent.trim()) return ind.textContent.trim();
    return document.title.split('—')[0].trim();
  }

  // 블록이 속한 절의 h2 (없으면 null = 장 도입부)
  function sectionOf(el) {
    if (el.tagName === 'H2') return el;
    var sec = null;
    var h2s = document.querySelectorAll('main.content h2');
    for (var i = 0; i < h2s.length; i++) {
      // el 이 h2 보다 뒤에 있으면 그 h2 가 (현재까지의) 소속 절
      if (h2s[i].compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) {
        sec = h2s[i];
      }
    }
    return sec;
  }

  function typeOf(el) {
    for (var i = 0; i < TYPES.length; i++) {
      if (el.matches(TYPES[i].sel)) return TYPES[i];
    }
    return { sel: el.tagName.toLowerCase(), key: 'etc', label: '블록' };
  }

  // 수정할 LaTeX 파일 추정 (편집 작업의 출발점 힌트)
  function texHint(page, secId) {
    var m = page.match(/^ch(\d\d)$/);
    if (m) {
      var dir = 'latex/chapters/ch' + m[1] + '/';
      if (!secId) return dir + 'ch' + m[1] + '.tex';
      var s = secId.match(/^sec(\d+)$/);
      if (s) return dir + 'sec' + ('0' + s[1]).slice(-2) + '.tex';
      if (secId === 'labs') return dir + 'labs.tex';
      if (secId === 'summary') return dir + 'summary.tex';
      if (secId === 'exercises') return dir + 'exercises.tex';
      return dir;
    }
    if (page === 'apxa') return 'latex/backmatter/appendix_a_setup.tex';
    if (page === 'apxb') return 'latex/backmatter/appendix_b_template.tex (본체는 자동 생성)';
    if (page === 'apxc') return 'latex/backmatter/appendix_c_reference.tex';
    if (page === 'front') return 'latex/frontmatter/preface.tex 등';
    return '';
  }

  // 블록의 위치 정보를 한 번에 계산한다
  function locate(el) {
    var type = typeOf(el);
    var sec = sectionOf(el);
    var secTitle = sec ? sec.textContent.replace(/\s+/g, ' ').trim() : '(장 도입부)';
    var secNum = '';
    if (sec) {
      var m = secTitle.match(/^([A-C]?\.?\d+\.\d+|\d+\.\d+)/);
      secNum = m ? m[1] : (sec.id || secTitle);
    }
    // 같은 절 안에서 같은 종류의 블록 중 몇 번째인가 (1부터)
    var idx = 0, nth = 0;
    var all = document.querySelectorAll('main.content ' + type.sel);
    for (var i = 0; i < all.length; i++) {
      if (sectionOf(all[i]) === sec) {
        idx++;
        if (all[i] === el) { nth = idx; break; }
      }
    }
    return {
      page: pageName(),
      chapter: chapterLabel(),
      secId: sec ? (sec.id || '') : '',
      secTitle: secTitle,
      secNum: secNum,
      type: type,
      nth: nth,
      text: textOf(el)
    };
  }

  // ---- 본문 텍스트 추출 ----

  // MathJax 가 그린 수식 컨테이너에 원본 TeX 를 표시해 둔다 (복제 후에도 남게)
  function markMath(root) {
    try {
      if (!window.MathJax || !MathJax.startup || !MathJax.startup.document) return;
      MathJax.startup.document.getMathItemsWithin(root).forEach(function (it) {
        if (it.typesetRoot && !it.typesetRoot.hasAttribute('data-la-tex')) {
          var d = it.display;
          it.typesetRoot.setAttribute('data-la-tex',
            (d ? '\\[' : '\\(') + it.math + (d ? '\\]' : '\\)'));
        }
      });
    } catch (e) { /* 수식 복원 실패 시 아래 대체 문자열을 쓴다 */ }
  }

  function textOf(el) {
    markMath(el);
    var clone = el.cloneNode(true);
    // 수식 → 원본 TeX
    [].slice.call(clone.querySelectorAll('mjx-container')).forEach(function (m) {
      var tex = m.getAttribute('data-la-tex') || '[수식]';
      m.replaceWith(document.createTextNode(tex));
    });
    // 복사·실행 버튼 등 UI 요소 제거
    [].slice.call(clone.querySelectorAll('button, .codetools')).forEach(function (b) {
      b.remove();
    });
    // 굵은 글씨·용어 표기는 마크다운 형태로 남긴다
    [].slice.call(clone.querySelectorAll('strong')).forEach(function (s) {
      s.textContent = '**' + s.textContent + '**';
    });
    [].slice.call(clone.querySelectorAll('em')).forEach(function (s) {
      s.textContent = '*' + s.textContent + '*';
    });
    [].slice.call(clone.querySelectorAll('sup.term')).forEach(function (s) {
      s.textContent = '(' + s.textContent + ')';
    });
    if (el.tagName === 'PRE') {
      // 행번호 장식을 피해 code 요소에서 뽑는다 (pyout 등은 pre 그대로)
      var codeEl = clone.querySelector('code');
      return (codeEl || clone).textContent.replace(/\s+$/, '');
    }
    return clone.textContent.replace(/\s+/g, ' ').trim();
  }

  // ---- 편집 모드 (강조 + 클릭) ----

  var banner = null;

  function onOver(e) {
    var el = e.target.closest(SELECTOR);
    if (el === hoverEl) return;
    if (hoverEl) hoverEl.classList.remove('la-edit-hover');
    hoverEl = el;
    if (hoverEl) hoverEl.classList.add('la-edit-hover');
  }

  function onClick(e) {
    if (chooser && chooser.contains(e.target)) return;  // 버튼 묶음 자체의 클릭
    var el = e.target.closest(SELECTOR);
    closeChooser();
    if (!el) return;
    // 편집 모드에서는 링크 이동·실행 버튼 등 원래 동작을 막는다
    e.preventDefault();
    e.stopPropagation();
    openChooser(el, e.pageX, e.pageY);
  }

  function openChooser(el, x, y) {
    chooser = document.createElement('div');
    chooser.className = 'la-edit-chooser';
    Object.keys(ACTIONS).forEach(function (key) {
      var b = document.createElement('button');
      b.textContent = ACTIONS[key].btn;
      b.addEventListener('click', function () {
        closeChooser();
        openDialog(el, key);
      });
      chooser.appendChild(b);
    });
    var cancel = document.createElement('button');
    cancel.className = 'cancel';
    cancel.textContent = '✕';
    cancel.title = '취소';
    cancel.addEventListener('click', closeChooser);
    chooser.appendChild(cancel);
    document.body.appendChild(chooser);
    // 화면 밖으로 나가지 않게 자리를 잡는다
    var w = chooser.offsetWidth;
    chooser.style.left = Math.max(8, Math.min(x - w / 2,
      window.pageXOffset + document.documentElement.clientWidth - w - 8)) + 'px';
    chooser.style.top = (y + 10) + 'px';
  }

  function closeChooser() {
    if (chooser) { chooser.remove(); chooser = null; }
  }

  // ---- 편집 대화창 ----

  function buildDialog() {
    dlg = document.createElement('dialog');
    dlg.className = 'la-edit-dlg';
    dlg.innerHTML =
      '<div class="la-edit-head"><b>원고 편집</b>' +
      '<span class="la-edit-mode"></span></div>' +
      '<div class="la-edit-body">' +
      '<div class="la-edit-loc"></div>' +
      '<div class="la-edit-sub">대상 문단 (원문)</div>' +
      '<div class="la-edit-orig"></div>' +
      '<div class="la-edit-sub la-edit-editlabel"></div>' +
      '<textarea class="la-edit-text"></textarea>' +
      '<div class="la-edit-sub la-edit-notelabel">기타 지시 <span class="opt">(선택)</span></div>' +
      '<textarea class="la-edit-text la-edit-note" ' +
      'placeholder="작성 내용 외에 덧붙일 지시가 있으면 적습니다 (예: 수식 번호는 유지)"></textarea>' +
      '</div>' +
      '<div class="la-edit-foot">' +
      '<button class="cancel">취소</button>' +
      '<button class="save">.md 파일로 저장</button>' +
      '</div>';
    document.body.appendChild(dlg);
    ui.mode = dlg.querySelector('.la-edit-mode');
    ui.loc = dlg.querySelector('.la-edit-loc');
    ui.orig = dlg.querySelector('.la-edit-orig');
    ui.editlabel = dlg.querySelector('.la-edit-editlabel');
    ui.text = dlg.querySelector('.la-edit-text');
    ui.notelabel = dlg.querySelector('.la-edit-notelabel');
    ui.note = dlg.querySelector('.la-edit-note');
    dlg.querySelector('button.cancel').addEventListener('click', function () {
      dlg.close();
    });
    dlg.querySelector('button.save').addEventListener('click', saveMd);
  }

  function openDialog(el, action) {
    if (!dlg) buildDialog();
    // 대화창이 열리면 본문의 문단 선택 모드는 해제한다.
    // 다음 문단을 고치려면 다시 Ctrl+E 를 누른다. (.md 를 하나씩 모아 두었다가
    // 일괄적으로 LaTeX·웹에 반영하는 작업 흐름)
    exitSelectMode();
    var loc = locate(el);
    current = { el: el, loc: loc, action: action };
    var act = ACTIONS[action];
    ui.mode.textContent = act.btn;
    ui.loc.innerHTML =
      '<b>' + esc(loc.chapter) + '</b> · ' + esc(loc.secTitle) +
      ' · ' + loc.nth + '번째 ' + loc.type.label +
      (texHint(loc.page, loc.secId)
        ? ' &nbsp;→&nbsp; <code>' + esc(texHint(loc.page, loc.secId)) + '</code>' : '');
    ui.orig.textContent = loc.text;
    ui.editlabel.textContent = act.editLabel;
    ui.text.placeholder = act.instructOnly
      ? '이 문단을 어떻게 고칠지 지시를 적습니다 (예: 더 간결하게, 비유를 하나 추가)'
      : 'LaTeX 원고에 반영할 내용을 적습니다';
    ui.text.value = (action === 'modify') ? loc.text : '';
    // 편집 지시 모드에서는 본문 입력창 자체가 지시이므로 "기타 지시"는 숨긴다
    ui.notelabel.style.display = act.instructOnly ? 'none' : '';
    ui.note.style.display = act.instructOnly ? 'none' : '';
    ui.note.value = '';
    dlg.showModal();
    ui.text.focus();
    if (action === 'modify') ui.text.setSelectionRange(0, 0);
  }

  function esc(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // ---- .md 저장 ----

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function saveMd() {
    if (!current) return;
    var loc = current.loc, action = current.action;
    var act = ACTIONS[action];
    var body = ui.text.value.trim();
    if (!body) { ui.text.focus(); return; }
    var note = act.instructOnly ? '' : ui.note.value.trim();

    var now = new Date();
    var stampIso = now.getFullYear() + '-' + pad2(now.getMonth() + 1) + '-' +
      pad2(now.getDate()) + ' ' + pad2(now.getHours()) + ':' +
      pad2(now.getMinutes()) + ':' + pad2(now.getSeconds());
    var stampFile = stampIso.replace(/[- :]/g, '').slice(0, 14);

    var where = loc.chapter + ' > ' + loc.secTitle + ' > ' +
      loc.nth + '번째 ' + loc.type.label + '(' + loc.type.key + ')';
    var hint = texHint(loc.page, loc.secId);

    var md =
      '---\n' +
      'page: ' + loc.page + '.html\n' +
      'chapter: "' + loc.chapter.replace(/"/g, '\\"') + '"\n' +
      'section: "' + loc.secTitle.replace(/"/g, '\\"') + '"\n' +
      'block_type: ' + loc.type.key + '\n' +
      'block_index: ' + loc.nth + '\n' +
      'action: ' + action + '\n' +
      (hint ? 'tex_hint: ' + hint + '\n' : '') +
      'saved: ' + stampIso + '\n' +
      '---\n\n' +
      '# 원고 수정 요청: ' + act.btn + '\n\n' +
      '- 위치: ' + where + '\n' +
      '- 방식: ' + act.btn + ' — ' + act.desc + '\n\n' +
      '## 대상 문단 (웹에서 추출한 원문)\n\n' +
      loc.text.split('\n').map(function (l) { return '> ' + l; }).join('\n') +
      '\n\n' +
      '## ' + (act.instructOnly ? '편집 지시' : '작성 내용') + '\n\n' +
      body + '\n' +
      (note ? '\n## 기타 지시\n\n' + note + '\n' : '');

    var fname = 'edit-' + loc.page +
      (loc.secNum ? '-s' + loc.secNum : (loc.secId ? '-' + loc.secId : '-intro')) +
      '-' + loc.type.key + pad2(loc.nth) + '-' + action + '-' + stampFile + '.md';

    var blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });

    // 저장 위치·파일 이름을 직접 고르게 한다 (크롬·엣지의 파일 선택기).
    // id 를 주면 브라우저가 이 선택기의 마지막 폴더를 기억해 준다 —
    // .md 를 한 폴더에 누적해 두었다가 일괄 반영하는 흐름에 맞춘 것.
    if (window.showSaveFilePicker) {
      window.showSaveFilePicker({
        id: 'la-edit-md',
        suggestedName: fname,
        types: [{ description: 'Markdown', accept: { 'text/markdown': ['.md'] } }]
      }).then(function (handle) {
        return handle.createWritable().then(function (w) {
          return w.write(blob).then(function () { return w.close(); });
        }).then(function () {
          dlg.close();
          toast('저장됨: ' + handle.name);
        });
      }).catch(function (e) {
        if (e && e.name === 'AbortError') return;   // 사용자가 선택기를 취소
        downloadFallback(blob, fname);              // 그 밖의 실패는 다운로드로
      });
    } else {
      // 파일 선택기가 없는 브라우저(파이어폭스·사파리)는 다운로드 폴더로
      downloadFallback(blob, fname);
    }
  }

  function downloadFallback(blob, fname) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = fname;
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
    dlg.close();
    toast('저장됨: ' + fname);
  }

  function toast(msg) {
    var t = document.createElement('div');
    t.className = 'la-edit-toast';
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.style.opacity = '0'; }, 2600);
    setTimeout(function () { t.remove(); }, 3100);
  }

  // ---- 켜고 끄기 ----

  function enable() {
    injectStyle();
    active = true;
    document.body.classList.add('la-editing');
    document.addEventListener('mouseover', onOver);
    document.addEventListener('click', onClick, true);  // 링크보다 먼저 가로챈다
    banner = document.createElement('div');
    banner.className = 'la-edit-banner';
    banner.textContent = '편집 모드 — 수정할 문단을 클릭하세요 · Ctrl+E 로 종료';
    document.body.appendChild(banner);
  }

  // 본문의 문단 선택 모드만 해제한다 (열려 있는 대화창은 그대로 둔다)
  function exitSelectMode() {
    active = false;
    document.body.classList.remove('la-editing');
    document.removeEventListener('mouseover', onOver);
    document.removeEventListener('click', onClick, true);
    if (hoverEl) { hoverEl.classList.remove('la-edit-hover'); hoverEl = null; }
    closeChooser();
    if (banner) { banner.remove(); banner = null; }
  }

  function disable() {
    exitSelectMode();
    if (dlg && dlg.open) dlg.close();
  }

  function toggle() {
    if (dlg && dlg.open) return;   // 대화창이 열려 있을 때는 무시
    if (active) disable(); else enable();
  }

  return { toggle: toggle };
})();
