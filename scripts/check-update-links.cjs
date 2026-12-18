// 同時覆核舊閱讀器（以reader.html解析）及新版閱讀器（以Markdown來源解析）。
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.join(__dirname, '..');
const site = 'https://cct7366488-collab.github.io/forestry-policy-knowledge/';
const target = site + 'updates.html';
let count = 0;
for (const name of fs.readdirSync(path.join(root, 'assets/resources'))) {
  if (!name.endsWith('.md')) continue;
  const text = fs.readFileSync(path.join(root, 'assets/resources', name), 'utf8');
  for (const match of text.matchAll(/\]\(([^\s)]*updates\.html(?:#[^\s)]*)?)\)/g)) {
    const href = match[1];
    for (const base of [site + 'reader.html?src=assets/resources/' + encodeURIComponent(name), site + 'assets/resources/' + encodeURIComponent(name)]) {
      assert.equal(new URL(href, base).href.split('#')[0], target, name + ' 在不同閱讀器版本導向錯誤位置');
    }
    count++;
  }
}
assert.equal(count, 3);
console.log('PASS: 3個教材更新紀錄連結，在新舊閱讀器皆保留專案目錄');
