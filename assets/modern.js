(() => {
  'use strict';
  const model = JSON.parse(document.getElementById('report-data').textContent);
  const root = document.documentElement;
  const themeBtn = document.getElementById('theme-toggle');
  const storageKey = 'evidence-report-theme:' + location.pathname;
  const darkQuery = typeof matchMedia === 'function' ? matchMedia('(prefers-color-scheme: dark)') : null;
  let explicitTheme = null;

  function resolveTheme(mode) {
    if (mode === 'dark' || mode === 'light') return mode;
    return darkQuery && darkQuery.matches ? 'dark' : 'light';
  }

  function applyTheme(mode, persist = false) {
    const actual = resolveTheme(mode);
    root.dataset.theme = actual;
    if (themeBtn) {
      const compact = themeBtn.classList.contains('theme-toggle-mini');
      themeBtn.textContent = compact ? (actual === 'dark' ? '亮色' : '暗色') : (actual === 'dark' ? '切至亮色' : '切至暗色');
      themeBtn.setAttribute('aria-pressed', String(actual === 'dark'));
    }
    if (persist) {
      explicitTheme = actual;
      try { sessionStorage.setItem(storageKey, actual); } catch {}
    }
  }

  const params = new URLSearchParams(location.search);
  const urlTheme = params.get('theme');
  let savedTheme = null;
  try { savedTheme = sessionStorage.getItem(storageKey); } catch {}
  if (urlTheme === 'dark' || urlTheme === 'light') {
    explicitTheme = urlTheme;
    applyTheme(urlTheme);
  } else if (savedTheme === 'dark' || savedTheme === 'light') {
    explicitTheme = savedTheme;
    applyTheme(savedTheme);
  } else {
    const defTheme = root.dataset.themeDefault || 'auto';
    if (defTheme === 'dark' || defTheme === 'light') explicitTheme = defTheme;
    applyTheme(defTheme);
  }

  darkQuery?.addEventListener?.('change', () => {
    if (!explicitTheme && (root.dataset.themeDefault || 'auto') === 'auto') applyTheme('auto');
  });
  themeBtn?.addEventListener('click', () => {
    applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true);
  });

  const detailMap = new Map((model.details || []).map(item => [item.id, item]));
  const evidenceMap = new Map((model.evidence || []).map((item, idx) => [item.id, { item, num: idx + 1 }]));
  const popover = document.getElementById('detail-popover');
  const detailDrawer = document.getElementById('detail-drawer');
  const detailTitle = document.getElementById('detail-drawer-title');
  const detailBody = document.getElementById('detail-drawer-body');
  const detailClose = document.getElementById('detail-drawer-close');
  let activePopoverTrigger = null;
  let lastDrawerTrigger = null;

  function hidePopover() {
    if (!popover) return;
    popover.classList.remove('is-visible');
    popover.hidden = true;
    if (activePopoverTrigger) {
      activePopoverTrigger.removeAttribute('aria-describedby');
      if (activePopoverTrigger.dataset.nativeTitle && !activePopoverTrigger.hasAttribute('title')) {
        activePopoverTrigger.setAttribute('title', activePopoverTrigger.dataset.nativeTitle);
      }
      activePopoverTrigger = null;
    }
  }

  function positionPopover(el) {
    const r = el.getBoundingClientRect();
    const box = popover.getBoundingClientRect();
    const left = Math.max(10, Math.min(window.innerWidth - box.width - 10, r.left));
    const top = r.bottom + 8 + box.height <= window.innerHeight - 10
      ? r.bottom + 8
      : Math.max(10, r.top - box.height - 8);
    popover.style.left = left + 'px';
    popover.style.top = top + 'px';
  }

  function showPopover(el) {
    if (!popover) return;
    const detail = detailMap.get(el.dataset.detail);
    if (!detail) return;
    const parent = el.closest('dialog') || document.body;
    if (popover.parentElement !== parent) parent.append(popover);
    if (el.hasAttribute('title')) {
      el.dataset.nativeTitle = el.getAttribute('title');
      el.removeAttribute('title');
    }
    const nodes = [];
    const head = document.createElement('div');
    head.className = 'pop-head';
    const titleEl = document.createElement('strong');
    titleEl.textContent = detail.title;
    head.append(titleEl);
    if (detail.tag) {
      const tagEl = document.createElement('span');
      tagEl.className = 'pop-tag';
      tagEl.textContent = detail.tag;
      head.append(tagEl);
    }
    nodes.push(head);
    if (detail.summary) {
      const sumEl = document.createElement('p');
      sumEl.className = 'pop-summary';
      sumEl.textContent = detail.summary;
      nodes.push(sumEl);
    }
    for (const row of (detail.rows || []).slice(0, 3)) {
      const line = document.createElement('div');
      line.className = 'pop-line';
      const label = document.createElement('b');
      label.textContent = row.label + '：';
      line.append(label, document.createTextNode(row.value));
      nodes.push(line);
    }
    const foot = document.createElement('div');
    foot.className = 'pop-foot';
    foot.textContent = el.dataset.jump ? '点击直达关联页签 →' : '点击打开右侧详情抽屉 →';
    nodes.push(foot);
    popover.replaceChildren(...nodes);
    if (activePopoverTrigger && activePopoverTrigger !== el) activePopoverTrigger.removeAttribute('aria-describedby');
    activePopoverTrigger = el;
    el.setAttribute('aria-describedby', 'detail-popover');
    popover.hidden = false;
    popover.classList.add('is-visible');
    positionPopover(el);
  }

  const isTabs = document.body.dataset.readingMode === 'tabs';
  const tabs = [...document.querySelectorAll('#report-tabs [role="tab"]')];
  const panels = [...document.querySelectorAll('#report-main > .tab-panel')];
  const decodeHash = h => { try { return decodeURIComponent(h.replace(/^#/, '')); } catch { return ''; } };

  function activateTab(rawId, { push = false, focus = false, scroll = false } = {}) {
    if (!isTabs || !panels.length) return false;
    const id = decodeHash(rawId || 'overview');
    const target = document.getElementById(id) || panels[0];
    const panel = target.closest('#report-main > .tab-panel') || panels.find(p => p.id === id) || panels[0];
    if (!panel) return false;
    hidePopover();
    document.dispatchEvent(new Event('report-panelchange'));
    for (const t of tabs) t.setAttribute('aria-selected', String(t.dataset.tab === panel.id));
    for (const p of panels) {
      const active = p === panel;
      p.hidden = !active;
      p.classList.toggle('tab-anim', active);
    }
    if (target.tagName === 'DETAILS') target.open = true;
    for (let parent = target.parentElement; parent && parent !== panel; parent = parent.parentElement) {
      if (parent.tagName === 'DETAILS') parent.open = true;
    }
    const newHash = '#' + (target.id || panel.id);
    if (push && location.hash !== newHash) history.pushState(null, '', newHash);
    requestAnimationFrame(() => {
      if (scroll) {
        if (target === panel) window.scrollTo({ top: 0, behavior: 'instant' });
        else target.scrollIntoView({ block: 'start', behavior: 'instant' });
      }
      if (focus) {
        const dest = target === panel ? panel.querySelector('h2') : target;
        if (dest) {
          if (!dest.hasAttribute('tabindex')) dest.setAttribute('tabindex', '-1');
          dest.focus({ preventScroll: true });
        }
      }
    });
    return true;
  }

  function openDrawer(detailId, trigger = null) {
    const detail = detailMap.get(detailId);
    if (!detail || !detailDrawer) return;
    lastDrawerTrigger = trigger;
    hidePopover();
    detailTitle.textContent = detail.title;
    const items = [];
    if (detail.tag) {
      const tag = document.createElement('span');
      tag.className = 'pill-badge tone-' + (detail.tone || 'primary');
      tag.style.width = 'fit-content';
      tag.textContent = detail.tag;
      items.push(tag);
    }
    if (detail.summary) {
      const sum = document.createElement('p');
      sum.className = 'detail-drawer-summary';
      sum.textContent = detail.summary;
      items.push(sum);
    }
    for (const row of detail.rows || []) {
      const card = document.createElement('div');
      card.className = 'd-card tone-' + (row.tone || 'muted');
      const lbl = document.createElement('div');
      lbl.className = 'd-label';
      lbl.textContent = row.label;
      const val = document.createElement('div');
      val.textContent = row.value;
      card.append(lbl, val);
      items.push(card);
    }
    for (const para of detail.paragraphs || []) {
      const p = document.createElement('p');
      p.style.margin = '0';
      p.textContent = para;
      items.push(p);
    }
    if ((detail.bullets || []).length) {
      const ul = document.createElement('ul');
      ul.style.margin = '0';
      ul.style.paddingLeft = '18px';
      for (const b of detail.bullets) {
        const li = document.createElement('li');
        li.textContent = b;
        ul.append(li);
      }
      items.push(ul);
    }
    for (const refId of detail.evidence || []) {
      const found = evidenceMap.get(refId);
      if (!found) continue;
      const ev = found.item;
      const box = document.createElement('div');
      box.className = 'd-evidence';
      const head = document.createElement('strong');
      head.textContent = `依据 [${found.num}] · ${ev.source}`;
      const body = document.createElement('div');
      body.textContent = ev.summary;
      box.append(head, body);
      if (ev.locator || ev.limitation) {
        const meta = document.createElement('small');
        meta.textContent = [ev.locator ? '定位：' + ev.locator : '', ev.limitation ? '限制：' + ev.limitation : ''].filter(Boolean).join(' · ');
        box.append(meta);
      }
      if (ev.href) {
        const a = document.createElement('a');
        a.href = ev.href;
        if (/^https?:/i.test(ev.href)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
        a.textContent = '打开原项材料 →';
        box.append(a);
      }
      items.push(box);
    }
    for (const link of detail.links || []) {
      const a = document.createElement('a');
      a.className = 'item-detail-link';
      a.href = link.href;
      if (/^https?:/i.test(link.href)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
      a.textContent = link.label + ' →';
      items.push(a);
    }
    if (detail.target) {
      const jumpBtn = document.createElement('button');
      jumpBtn.type = 'button';
      jumpBtn.className = 'btn';
      jumpBtn.textContent = '跳转关联章节 →';
      jumpBtn.addEventListener('click', () => {
        detailDrawer.close();
        if (isTabs) activateTab(detail.target, { push: true, focus: true, scroll: true });
        else document.getElementById(detail.target)?.scrollIntoView({ behavior: 'smooth' });
      });
      items.push(jumpBtn);
    }
    detailBody.replaceChildren(...items);
    if (!detailDrawer.open) detailDrawer.showModal();
    detailClose?.focus();
  }

  function closeDrawer() {
    if (detailDrawer?.open) detailDrawer.close();
  }

  detailClose?.addEventListener('click', closeDrawer);
  detailDrawer?.addEventListener('click', e => {
    if (e.target === detailDrawer) {
      const r = detailDrawer.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) closeDrawer();
    }
  });
  detailDrawer?.addEventListener('close', () => {
    hidePopover();
    lastDrawerTrigger?.focus?.({ preventScroll: true });
    lastDrawerTrigger = null;
  });

  if (isTabs) {
    document.addEventListener('click', e => {
      const tabBtn = e.target.closest?.('#report-tabs [role="tab"]');
      if (tabBtn) {
        activateTab(tabBtn.dataset.tab, { push: true, focus: true, scroll: false });
        return;
      }
      const jumpTrigger = e.target.closest?.('[data-jump]');
      if (jumpTrigger && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) {
        e.preventDefault();
        activateTab(jumpTrigger.dataset.jump, { push: true, focus: true, scroll: true });
        return;
      }
      const link = e.target.closest?.('a[href^="#"]');
      if (!link || link.classList.contains('term') || link.hasAttribute('data-detail') || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0) return;
      const destId = decodeHash(link.getAttribute('href') || '');
      const destEl = document.getElementById(destId);
      if (!destEl?.closest('#report-main > .tab-panel')) return;
      e.preventDefault();
      link.closest('dialog[open]')?.close();
      activateTab(destId, { push: true, focus: true, scroll: true });
    });

    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') { hidePopover(); return; }
      if (e.target.closest('input, textarea, select') || document.querySelector('dialog[open]')) return;
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return;
      const inTabList = e.target.closest?.('#report-tabs');
      if (!inTabList && !['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
      const idx = tabs.findIndex(t => t.getAttribute('aria-selected') === 'true');
      if (idx < 0 || !tabs.length) return;
      e.preventDefault();
      const next = e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : (idx + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      activateTab(tabs[next].dataset.tab, { push: true, focus: true, scroll: false });
      tabs[next].focus();
    });

    const restoreTab = () => activateTab(location.hash || '#overview', { focus: true, scroll: !!location.hash });
    addEventListener('popstate', restoreTab);
    addEventListener('hashchange', restoreTab);
    activateTab(location.hash || '#overview', { scroll: !!location.hash });
    root.classList.add('tabs-ready');
  }

  for (const evName of ['mouseover', 'focusin']) {
    document.addEventListener(evName, e => {
      const t = e.target.closest?.('[data-detail]');
      if (t) showPopover(t);
    });
  }
  for (const evName of ['mouseout', 'focusout']) {
    document.addEventListener(evName, e => {
      const t = e.target.closest?.('[data-detail]');
      if (t && !t.contains(e.relatedTarget)) hidePopover();
    });
  }
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') hidePopover();
    const target = e.target.closest?.('[data-detail]:not(a), [data-jump]:not(a)');
    if (target && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      target.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    }
  });
  document.addEventListener('scroll', () => {
    if (!activePopoverTrigger || popover.hidden) return;
    const rect = activePopoverTrigger.getBoundingClientRect();
    const visible = activePopoverTrigger.isConnected && rect.width > 0 && rect.bottom > 0 && rect.top < window.innerHeight && rect.right > 0 && rect.left < window.innerWidth;
    if (visible && (activePopoverTrigger.matches(':hover') || document.activeElement === activePopoverTrigger)) {
      positionPopover(activePopoverTrigger);
    } else {
      hidePopover();
    }
  }, true);
  addEventListener('resize', hidePopover);
  document.addEventListener('report-panelchange', hidePopover);

  document.addEventListener('click', e => {
    const t = e.target.closest?.('[data-detail]');
    if (t && !t.hasAttribute('data-jump') && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) {
      e.preventDefault();
      openDrawer(t.dataset.detail, t);
      return;
    }
    const filterBtn = e.target.closest?.('.sub-btn[data-filter-value]');
    if (filterBtn) {
      const sec = filterBtn.closest('.section') || document;
      const val = filterBtn.dataset.filterValue;
      sec.querySelectorAll('.sub-btn[data-filter-value]').forEach(b => {
        const selected = b === filterBtn;
        b.classList.toggle('active', selected);
        b.setAttribute('aria-pressed', String(selected));
      });
      sec.querySelectorAll('[data-filter-tag]').forEach(card => {
        card.hidden = !!val && card.dataset.filterTag !== val;
      });
      return;
    }
    const copyBtn = e.target.closest?.('[data-copy-target]');
    if (copyBtn) {
      const src = document.getElementById(copyBtn.dataset.copyTarget);
      const text = src?.textContent?.trim() || '';
      const orig = copyBtn.dataset.copyLabel || '复制内容';
      const done = () => {
        copyBtn.textContent = '已复制 ✓';
        setTimeout(() => { copyBtn.textContent = orig; }, 1500);
      };
      if (navigator.clipboard?.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(() => { copyBtn.textContent = '请手动选中复制'; });
      } else {
        copyBtn.textContent = '请手动选中复制';
      }
    }
  });

  const openId = params.get('open');
  if (openId && detailMap.has(openId)) {
    openDrawer(openId);
  }
})();
