/* Progressive reading tools. No network requests or external dependencies. */
(() => {
  'use strict';

  const select = (selector, scope = document) => scope.querySelector(selector);
  const selectAll = (selector, scope = document) => [...scope.querySelectorAll(selector)];
  const make = (tag, className, text) => {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  };
  const defer = typeof queueMicrotask === 'function' ? queueMicrotask : fn => Promise.resolve().then(fn);
  const reducedMotion = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const safeHistory = hash => {
    try { history.replaceState(null, '', hash); } catch (_) { /* file URLs may restrict history. */ }
  };
  const normalized = value => String(value || '').normalize('NFKC').toLocaleLowerCase('ko').replace(/\s+/g, ' ').trim();

  // A native modal supplies keyboard focus containment, Escape handling and inert background.
  let searchDialog;
  let searchInput;
  let searchResults;
  let searchStatus;
  let searchOpener;
  const topicIds = new Set(['sr', 'optics', 'multicam', 'reconstruction', 'lighting', 'reflection', 'flare', 'temporal', 'aiisp', 'blender']);
  const searchIndex = (Array.isArray(window.ATLAS) ? window.ATLAS : [])
    .filter(topic => topic && topicIds.has(topic.id))
    .map(topic => ({
      title: String(topic.title || ''),
      description: String(topic.subtitle || ''),
      searchable: [topic.title, topic.subtitle, topic.summary].map(normalized).join(' '),
      href: `${topic.id}.html`,
      type: '연구 주제'
    }));
  searchIndex.push(
    { title: 'Path A · 관측 통합', description: '영상 SR에서 다중 카메라 융합과 장면 재구성으로', searchable: normalized('Path A 관측 통합 SR super resolution 초해상도 다중 카메라 reconstruction 재구성 표면 기억'), href: 'path-a.html', type: '발전 경로' },
    { title: 'Path B · 카메라 적응', description: '광학 복원에서 가상 카메라 DB와 센서 적응형 AI ISP로', searchable: normalized('Path B 카메라 적응 광학 PSF Blender 가상 카메라 DB RAW 센서 AI ISP'), href: 'path-b.html', type: '발전 경로' },
    { title: 'Path C · 장면 성분 분해', description: '조명 보정에서 성분 표현과 반사·투과 분리로', searchable: normalized('Path C 장면 성분 분해 조명 relighting 고유 외관 albedo 반사 투과 reflection'), href: 'path-c.html', type: '발전 경로' }
  );

  function renderSearch() {
    const query = normalized(searchInput.value);
    const words = query.split(' ').filter(Boolean);
    const matches = searchIndex
      .map((entry, order) => ({ entry, order, score: words.reduce((score, word) => score + (normalized(entry.title).includes(word) ? 5 : normalized(entry.description).includes(word) ? 2 : 1), 0) }))
      .filter(({ entry }) => words.every(word => entry.searchable.includes(word)))
      .sort((a, b) => b.score - a.score || a.order - b.order);
    const shown = matches.slice(0, 10);
    searchResults.replaceChildren();
    for (const { entry } of shown) {
      const item = make('li', 'search-result-item');
      const link = make('a', 'search-result');
      link.href = entry.href;
      link.append(make('span', 'search-result-type', entry.type), make('strong', 'search-result-title', entry.title), make('p', 'search-result-description', entry.description));
      item.append(link);
      searchResults.append(item);
    }
    if (!shown.length) searchResults.append(make('li', 'search-empty', '검색 결과가 없습니다. 다른 주제명이나 기술 용어로 찾아보세요.'));
    searchStatus.textContent = query
      ? `${matches.length}개 결과${matches.length > shown.length ? ` 중 ${shown.length}개 표시` : ''}`
      : '주제명이나 기술 용어를 입력하세요. 주요 주제 10개를 표시합니다.';
  }

  function prepareSearch() {
    if (searchDialog) return;
    searchDialog = make('dialog', 'search-dialog');
    searchDialog.id = 'search-dialog';
    searchDialog.setAttribute('aria-labelledby', 'search-dialog-title');
    const panel = make('div', 'search-dialog-panel');
    const header = make('div', 'search-dialog-header');
    const title = make('h2', '', '연구 자료 검색');
    title.id = 'search-dialog-title';
    const close = make('button', 'search-close button', '닫기');
    close.type = 'button';
    close.setAttribute('aria-label', '검색 창 닫기');
    close.addEventListener('click', () => searchDialog.close());
    header.append(title, close);
    const label = make('label', 'search-label', '주제·기술 용어');
    label.htmlFor = 'global-search-input';
    searchInput = make('input', 'search-input');
    searchInput.id = 'global-search-input';
    searchInput.type = 'search';
    searchInput.placeholder = '예: SR, 가상 카메라, 반사';
    searchInput.autocomplete = 'off';
    searchInput.spellcheck = false;
    searchInput.setAttribute('aria-controls', 'global-search-results');
    searchInput.setAttribute('aria-describedby', 'global-search-status');
    searchInput.addEventListener('input', renderSearch);
    searchInput.addEventListener('keydown', event => {
      if (event.key === 'ArrowDown') {
        const first = select('a', searchResults);
        if (first) { event.preventDefault(); first.focus(); }
      }
    });
    searchStatus = make('p', 'search-status');
    searchStatus.id = 'global-search-status';
    searchStatus.setAttribute('role', 'status');
    searchStatus.setAttribute('aria-live', 'polite');
    searchStatus.setAttribute('aria-atomic', 'true');
    searchResults = make('ul', 'search-results');
    searchResults.id = 'global-search-results';
    searchResults.setAttribute('aria-label', '검색 결과');
    searchResults.addEventListener('keydown', event => {
      if (!['ArrowDown', 'ArrowUp'].includes(event.key)) return;
      const links = selectAll('a', searchResults);
      const position = links.indexOf(document.activeElement);
      if (position < 0) return;
      event.preventDefault();
      if (event.key === 'ArrowUp' && position === 0) searchInput.focus();
      else links[Math.max(0, Math.min(links.length - 1, position + (event.key === 'ArrowDown' ? 1 : -1)))].focus();
    });
    panel.append(header, label, searchInput, searchStatus, searchResults);
    searchDialog.append(panel);
    document.body.append(searchDialog);
    searchDialog.addEventListener('close', () => {
      if (searchOpener instanceof HTMLElement && searchOpener.isConnected) searchOpener.focus({ preventScroll: true });
    });
    searchDialog.addEventListener('click', event => {
      if (event.target !== searchDialog) return;
      const box = searchDialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) searchDialog.close();
    });
  }

  function openSearch(opener) {
    prepareSearch();
    if (searchDialog.open) { searchInput.focus(); return; }
    if (typeof searchDialog.showModal !== 'function') return;
    searchOpener = opener || document.activeElement;
    renderSearch();
    searchDialog.showModal();
    searchInput.focus();
    searchInput.select();
  }
  document.addEventListener('click', event => {
    const opener = event.target instanceof Element && event.target.closest('[data-search-open]');
    if (opener) { event.preventDefault(); openSearch(opener); }
  });
  document.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      openSearch(document.activeElement);
    }
  });

  // Copy controls also work for local files where the asynchronous clipboard API is absent.
  const copyTimers = new WeakMap();
  async function copyAddress(button) {
    let copied = false;
    const address = location.href;
    try {
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
        await navigator.clipboard.writeText(address);
        copied = true;
      }
    } catch (_) { /* Continue with the browser's legacy user-gesture copy path. */ }
    if (!copied) {
      const input = make('textarea');
      input.value = address;
      input.setAttribute('readonly', '');
      input.setAttribute('aria-label', '복사할 페이지 주소');
      input.style.cssText = 'position:fixed;left:-10000px;top:0;width:1px;height:1px;';
      document.body.append(input);
      input.select();
      try { copied = typeof document.execCommand === 'function' && document.execCommand('copy'); } catch (_) { copied = false; }
      input.remove();
      button.focus({ preventScroll: true });
    }
    let status = button.nextElementSibling;
    if (!status || !status.classList.contains('copy-feedback')) {
      status = make('span', 'copy-feedback');
      status.setAttribute('role', 'status');
      status.setAttribute('aria-live', 'polite');
      button.after(status);
    }
    status.textContent = copied ? '링크를 복사했습니다.' : '주소창의 링크를 직접 복사해 주세요.';
    clearTimeout(copyTimers.get(button));
    copyTimers.set(button, setTimeout(() => { status.textContent = ''; }, 4500));
  }
  document.addEventListener('click', event => {
    const button = event.target instanceof Element && event.target.closest('[data-copy-link]');
    if (button) { event.preventDefault(); void copyAddress(button); }
  });

  const documentLayout = select('.document-layout');
  if (!documentLayout) return;
  const readingRoot = select('.reading-main', documentLayout) || select('.document-body', documentLayout) || select('.article-content', documentLayout) || documentLayout;
  let rail = select('#page-outline');
  if (!rail) {
    rail = make('aside', 'reading-rail');
    rail.id = 'page-outline';
    documentLayout.append(rail);
  }
  rail.setAttribute('aria-label', '이 페이지의 목차');
  let headingCounter = 0;
  const headingsForDocument = () => selectAll('h2, h3', readingRoot).filter(heading => !rail.contains(heading) && !heading.closest('nav, header, footer, dialog, .reading-rail') && (!heading.closest('.transition') || heading.closest('summary')));
  // IDs are allocated across all panels once, so a section URL is stable after a tab switch.
  for (const heading of headingsForDocument()) {
    if (!heading.id) {
      let id;
      do { id = `read-section-${++headingCounter}`; } while (document.getElementById(id));
      heading.id = id;
    }
  }
  let outlineHeadings = [];
  let outlineLinks = new Map();
  let observer;
  let rebuildPending = false;
  const activeOutline = id => {
    outlineLinks.forEach((link, key) => {
      const active = key === id;
      link.classList.toggle('is-active', active);
      if (active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  };
  function updateActiveHeading() {
    const shown = outlineHeadings.filter(heading => heading.getClientRects().length);
    if (!shown.length) return;
    let current = shown[0];
    for (const heading of shown) {
      if (heading.getBoundingClientRect().top <= 150) current = heading;
      else break;
    }
    activeOutline(current.id);
  }
  function revealHeading(heading, moveFocus = true) {
    const panel = heading.closest('[role="tabpanel"]');
    if (panel && panel.hidden) {
      const tab = selectAll('[role="tab"]').find(button => button.getAttribute('aria-controls') === panel.id);
      if (tab) tab.click();
    }
    for (let ancestor = heading.parentElement; ancestor; ancestor = ancestor.parentElement) {
      if (ancestor instanceof HTMLDetailsElement) ancestor.open = true;
    }
    safeHistory(`#${encodeURIComponent(heading.id)}`);
    requestAnimationFrame(() => {
      heading.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
      if (moveFocus) {
        heading.setAttribute('tabindex', '-1');
        heading.focus({ preventScroll: true });
      }
      activeOutline(heading.id);
    });
  }
  function rebuildOutline() {
    rebuildPending = false;
    if (observer) observer.disconnect();
    outlineHeadings = headingsForDocument().filter(heading => !heading.closest('[hidden]'));
    outlineLinks = new Map();
    const title = make('p', 'outline-title', '이 페이지에서');
    const list = make('ol', 'outline-list');
    for (const heading of outlineHeadings) {
      const item = make('li', heading.tagName === 'H3' ? 'outline-subitem' : 'outline-item');
      const label = heading.cloneNode(true);
      label.querySelectorAll('small').forEach(node => node.remove());
      const link = make('a', 'outline-link', label.textContent.trim());
      link.href = `#${encodeURIComponent(heading.id)}`;
      link.addEventListener('click', event => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        revealHeading(heading);
      });
      item.append(link);
      list.append(item);
      outlineLinks.set(heading.id, link);
    }
    rail.replaceChildren(title, list);
    rail.hidden = !outlineHeadings.length;
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(updateActiveHeading, { rootMargin: '-100px 0px -60% 0px', threshold: 0 });
      outlineHeadings.forEach(heading => observer.observe(heading));
    }
    updateActiveHeading();
    scheduleProgress();
  }
  function scheduleOutline() {
    if (rebuildPending) return;
    rebuildPending = true;
    defer(rebuildOutline);
  }
  document.addEventListener('click', event => {
    if (event.target instanceof Element && event.target.closest('[role="tab"], [data-go-tab]')) scheduleOutline();
  });
  document.addEventListener('keydown', event => {
    if (event.target instanceof Element && event.target.closest('[role="tab"]') && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) scheduleOutline();
  });
  document.addEventListener('toggle', scheduleProgress, true);
  window.addEventListener('hashchange', () => {
    let id = '';
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    const heading = document.getElementById(id);
    if (heading && heading.matches('h2,h3') && readingRoot.contains(heading)) revealHeading(heading, false);
    scheduleOutline();
  });
  if ('MutationObserver' in window) {
    const panels = selectAll('[role="tabpanel"]', readingRoot);
    const panelObserver = new MutationObserver(scheduleOutline);
    panels.forEach(panel => panelObserver.observe(panel, { attributes: true, attributeFilter: ['hidden'] }));
  }

  let progress = select('#reading-progress');
  if (!progress) {
    progress = make('div');
    progress.id = 'reading-progress';
    document.body.append(progress);
  }
  progress.setAttribute('aria-hidden', 'true');
  const fill = make('span', 'reading-progress-fill');
  progress.replaceChildren(fill);
  let progressFrame = 0;
  function updateProgress() {
    progressFrame = 0;
    const bounds = readingRoot.getBoundingClientRect();
    const total = bounds.height - window.innerHeight;
    const fraction = total > 0 ? Math.max(0, Math.min(1, -bounds.top / total)) : 1;
    fill.style.transform = `scaleX(${fraction})`;
    updateActiveHeading();
  }
  function scheduleProgress() {
    if (!progressFrame) progressFrame = requestAnimationFrame(updateProgress);
  }
  window.addEventListener('scroll', scheduleProgress, { passive: true });
  window.addEventListener('resize', scheduleProgress, { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(scheduleProgress).observe(readingRoot);
  rebuildOutline();
  let initialId = '';
  try { initialId = decodeURIComponent(location.hash.slice(1)); } catch (_) { /* Malformed hashes do not block reading. */ }
  const initialHeading = document.getElementById(initialId);
  if (initialHeading && initialHeading.matches('h2,h3') && readingRoot.contains(initialHeading)) revealHeading(initialHeading, false);
})();
