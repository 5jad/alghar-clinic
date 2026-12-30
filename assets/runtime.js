/*
 * محرّك صغير يعرض صفحات النموذج بدون build وبدون مكتبات.
 *
 * كل صفحة بيها <template id="view"> وكلاس يرث Screen ويرجّع القيم من renderVals().
 *   {{x.y}}                      قيمة داخل نص أو attribute
 *   data-for="list" data-as="x"  يكرر العنصر لكل عنصر بالقائمة
 *   data-if="flag"               يعرض العنصر إذا القيمة صحيحة
 *   data-on-click="fn"           يربط event
 */
(() => {
  const TOKEN = /\{\{(.*?)\}\}/g;
  const read = (path, scope) => path.trim().split('.').reduce((v, k) => (v == null ? v : v[k]), scope);
  const fill = (text, scope) => text.replace(TOKEN, (_, path) => read(path, scope) ?? '');

  function build(node, scope, out) {
    if (node.nodeType === Node.TEXT_NODE) { out.append(fill(node.data, scope)); return; }
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    const { for: list, as } = node.dataset;
    if (list) { for (const item of read(list, scope)) element(node, { ...scope, [as]: item }, out); return; }
    element(node, scope, out);
  }

  function element(node, scope, out) {
    if (node.dataset.if && !read(node.dataset.if, scope)) return;
    // عنصر جديد بدل cloneNode: الـ SVG يطلع أخطاء إذا وصلته قيمة {{...}} قبل تعبئتها.
    const el = document.createElementNS(node.namespaceURI, node.localName);
    el._on = {};
    for (const { name, value } of node.attributes) {
      if (name === 'data-for' || name === 'data-as' || name === 'data-if') continue;
      if (name.startsWith('data-on-')) el._on[name.slice(8)] = read(value, scope);
      else if (name === 'disabled' || name === 'checked') el.toggleAttribute(name, Boolean(read(value.replace(TOKEN, '$1'), scope)));
      else el.setAttribute(name, fill(value, scope));
    }
    for (const child of node.childNodes) build(child, scope, el);
    out.append(el);
  }

  // يحدّث الموجود بدل استبداله، حتى يبقى الـ focus والسحب على نفس العنصر.
  function patch(parent, next) {
    const fresh = [...next.childNodes];
    fresh.forEach((want, i) => {
      const have = parent.childNodes[i];
      if (!have) { parent.append(want); wire(want); return; }
      if (have.nodeType !== want.nodeType || have.nodeName !== want.nodeName) { have.replaceWith(want); wire(want); return; }
      if (have.nodeType === Node.TEXT_NODE) { if (have.data !== want.data) have.data = want.data; return; }
      for (const { name } of [...have.attributes]) if (!want.hasAttribute(name) && !(name === 'open' && have.localName === 'details')) have.removeAttribute(name);
      for (const { name, value } of want.attributes) {
        if (name === 'open' && have.localName === 'details') continue;
        if (have.getAttribute(name) !== value) have.setAttribute(name, value);
      }
      have._on = want._on;
      listen(have);
      patch(have, want);
      control(have);
    });
    while (parent.childNodes.length > fresh.length) parent.lastChild.remove();
  }

  function control(el) {
    if (el.localName === 'input' && el.type === 'checkbox') el.checked = el.hasAttribute('checked');
    else if ((el.localName === 'input' || el.localName === 'select') && el.hasAttribute('value') && el.value !== el.getAttribute('value')) el.value = el.getAttribute('value');
  }

  const EVENTS = ['click', 'input', 'focus', 'mouseenter', 'pointerdown', 'pointermove', 'pointerup', 'pointercancel'];
  function listen(el) {
    el._bound ??= new Set();
    for (const type of EVENTS) {
      if (!el._on?.[type] || el._bound.has(type)) continue;
      el._bound.add(type);
      el.addEventListener(type, (e) => el._on?.[type]?.(e));
    }
  }

  function wire(root) {
    if (root.nodeType !== Node.ELEMENT_NODE) return;
    for (const el of [root, ...root.querySelectorAll('*')]) {
      listen(el);
      control(el);
    }
  }

  window.Screen = class {
    setState(change) { Object.assign(this.state, change); this.render(); }
    render() {
      const next = document.createDocumentFragment();
      for (const node of this.view.content.childNodes) build(node, this.renderVals(), next);
      patch(this.root, next);
    }
    static start() {
      const screen = new this();
      screen.view = document.getElementById('view');
      screen.root = document.getElementById('app');
      screen.render();
      screen.componentDidMount?.();
      if (location.hash.length > 1) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
      return screen;
    }
  };
})();
