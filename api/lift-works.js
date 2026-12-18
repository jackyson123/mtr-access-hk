// 即時抓港鐵官方升降機維修公布，畀 app 入面「立即更新」掣用。
// 來源：https://www.mtr.com.hk/en/customer/services/lift_replacement.html
// 解析唔到就回 502，app 會保留原本警告，唔會清空。
// GitHub Pages 後備站冇呢個 API，app 會改為重新載入最新發布嘅 lift-works.json。

const SOURCE_URL =
  'https://www.mtr.com.hk/en/customer/services/lift_replacement.html';

const en2zh = { 'Disneyland Resort': '迪士尼', 'Yau Tong': '油塘' };
try {
  for (const s of require('../data.json').stations) en2zh[s.en] = s.zh;
} catch (e) {
  // 用後備表，唔好因為讀唔到 data.json 就成個 API 死
}

function descZh(en) {
  const m = en.match(/^Entrance\/Exit\s+(\S+)\s*<-->\s*Ground floor/);
  if (m) return `${m[1]} 出口 ↔ 地面升降機停用`;
  if (en.includes('Concourse') && en.includes('Platform')) {
    return '大堂 ↔ 月台升降機停用';
  }
  return en.replace(/<-->/g, '↔') + ' 升降機停用';
}

function doneZh(en) {
  const m = en.match(/^(First|Second|Third|Fourth) quarter of (\d{4})/);
  if (!m) return en;
  const q = {
    First: '第一季',
    Second: '第二季',
    Third: '第三季',
    Fourth: '第四季',
  }[m[1]];
  return `${m[2]} 年${q}`;
}

function decodeEntities(t) {
  return t
    .replace(/&nbsp;/gi, ' ')
    .replace(/&lt;/gi, '<')
    .replace(/&gt;/gi, '>')
    .replace(/&quot;/gi, '"')
    .replace(/&#0?39;|&apos;/gi, "'")
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&amp;/gi, '&');
}

function parseLiftWorks(page) {
  const text = decodeEntities(
    page
      .replace(/<script[\s\S]*?<\/script>/gi, '')
      .replace(/<style[\s\S]*?<\/style>/gi, '')
      .replace(/<[^>]+>/g, '\n')
  );
  const lines = text
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean);
  // 表格欄位：Station / Lift from-to / Start / Completion / For assistance, call
  const works = {};
  for (let i = 4; i < lines.length; i++) {
    if (/^\d{4} \d{4}$/.test(lines[i])) {
      const stationEn = lines[i - 4];
      const lift = lines[i - 3];
      const completion = lines[i - 1];
      const zh = en2zh[stationEn];
      if (zh) {
        works[zh] = {
          desc: descZh(lift),
          done: doneZh(completion),
          tel: lines[i].replace(/ /g, ''),
          telText: lines[i],
        };
      }
    }
  }
  return { works, lines };
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  if (req.method !== 'GET') {
    res.statusCode = 405;
    return res.end(JSON.stringify({ error: 'method not allowed' }));
  }
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 10000);
    let page;
    try {
      const r = await fetch(SOURCE_URL, {
        headers: { 'User-Agent': 'Mozilla/5.0' },
        signal: ctrl.signal,
      });
      if (!r.ok) throw new Error('MTR page HTTP ' + r.status);
      page = await r.text();
    } finally {
      clearTimeout(timer);
    }
    const { works, lines } = parseLiftWorks(page);
    if (!Object.keys(works).length && lines.join(' ').includes('not in use')) {
      // 頁面話有升降機停用但解析唔到：唔好回空表清空用戶警告
      res.statusCode = 502;
      return res.end(
        JSON.stringify({ error: 'could not parse MTR lift notices' })
      );
    }
    res.statusCode = 200;
    return res.end(
      JSON.stringify({
        works,
        updatedAt: new Date().toISOString(),
        source: SOURCE_URL,
      })
    );
  } catch (e) {
    res.statusCode = 502;
    return res.end(
      JSON.stringify({ error: 'failed to fetch MTR lift notices' })
    );
  }
};

// 畀本地測試用，唔影響 Vercel handler
module.exports.parseLiftWorks = parseLiftWorks;
