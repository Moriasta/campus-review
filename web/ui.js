// This module only renders vetted server fields. Review text is never HTML.
function mount(root, api, names, limit) {
  const get = selector => root.querySelector(selector);
  const input = get('textarea');
  const submit = get('.submit-review');
  const refresh = get('.refresh');
  const status = get('.response');
  const note = get('.update');
  const help = get('dialog');
  const icons = ['🍱', '🍜', '☕', '🍛', '🏪', '🍳', '🥐'];
  const examples = ['二餐的咖哩飯很好吃，份量也很多！', '咖啡廳的拿鐵好喝，但有點貴。', '一餐的便當太鹹了。'];
  let index = 0;
  let generation = 0;
  let messageTimer;
  get('.how').onclick = () => help.showModal();
  get('.close').onclick = () => help.close();
  function count() {
    const size = Array.from(input.value).length;
    get('#length span').textContent = String(size);
    get('#length').classList.toggle('overflow', size > limit);
    status.textContent = '';
  }
  input.addEventListener('input', count);
  get('.example').onclick = () => {
    input.value = examples[index++ % examples.length];
    input.focus();
    count();
  };
  names.forEach(name => {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.textContent = name;
    chip.onclick = () => {
      input.setRangeText(name, input.selectionStart, input.selectionEnd, 'end');
      input.focus();
      count();
    };
    get('.chips').append(chip);
  });
  function render(rows) {
    const body = document.createDocumentFragment();
    for (const row of rows) {
      const tr = document.createElement('tr');
      const name = document.createElement('th');
      name.scope = 'row';
      const icon = document.createElement('span');
      icon.className = 'food';
      icon.setAttribute('aria-hidden', 'true');
      icon.textContent = icons[names.indexOf(row.name)] || '🍴';
      name.append(icon, row.name);
      tr.append(name);
      for (const value of [row.count, row.average, row.positive]) {
        const cell = document.createElement('td');
        cell.textContent = String(value);
        tr.append(cell);
      }
      if (row.count > 0) {
        tr.cells[2].className = 'score';
        tr.cells[2].insertAdjacentHTML('afterbegin', '<svg class="ic" aria-hidden="true"><use href="#icon-star"/></svg>');
        if (row.positive) tr.cells[3].className = 'positive';
      } else tr.cells[2].className = 'no-score';
      body.append(tr);
    }
    get('tbody').replaceChildren(body);
  }
  async function reload(explicit = false) {
    const request = ++generation;
    refresh.disabled = true;
    clearTimeout(messageTimer);
    note.textContent = '';
    try {
      const rows = await api.stats(null);
      if (generation !== request) return;
      render(rows);
      if (explicit) {
        note.textContent = '統計已更新';
        messageTimer = setTimeout(() => { note.textContent = ''; }, 2400);
      }
    } catch {
      if (generation === request) note.textContent = '讀取失敗，請重新整理統計。';
    } finally {
      if (generation === request) refresh.disabled = false;
    }
  }
  refresh.onclick = () => reload(true);
  submit.onclick = async () => {
    if (submit.disabled) return;
    const text = input.value;
    const controls = root.querySelectorAll('.write button, textarea');
    controls.forEach(el => { el.disabled = true; });
    get('.submit-review span').textContent = '分析中…';
    status.textContent = '';
    try {
      const result = await api.submit(text);
      if (result.ok) {
        input.value = '';
        count();
        await reload();
      }
      status.classList.toggle('failed', !result.ok);
      status.textContent = result.message;
    } catch {
      status.classList.add('failed');
      status.textContent = '無法確認送出結果，請先重新整理統計。';
    } finally {
      controls.forEach(el => { el.disabled = false; });
      get('.submit-review span').textContent = '送出評論';
    }
  };
  reload();
}
