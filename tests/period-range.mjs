import {webRootURL} from './web-root.mjs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFile} from 'node:fs/promises';

const html=await readFile(new URL('settlement-workbench.html',webRootURL),'utf8');
const core=await readFile(new URL('assets/query-core.js',webRootURL),'utf8');
const context=vm.createContext({window:{}});
vm.runInContext(core,context);
const periodRange=context.window.SettlementQuery.periodRange;

// 自然月：当月首日 → 当月最后一天（含闰年 2 月）
assert.deepEqual({...periodRange('2026-10')},{start:'2026-10-01',end:'2026-10-31'});
assert.deepEqual({...periodRange('2026-02')},{start:'2026-02-01',end:'2026-02-28'});
assert.deepEqual({...periodRange('2028-02')},{start:'2028-02-01',end:'2028-02-29'});
assert.deepEqual({...periodRange('2026-04')},{start:'2026-04-01',end:'2026-04-30'});

// 半月：上月末 16 日 → 本月 15 日
assert.deepEqual({...periodRange('2026-09下/2026-10上')},{start:'2026-09-16',end:'2026-10-15'});
assert.deepEqual({...periodRange('2025-12下/2026-01上')},{start:'2025-12-16',end:'2026-01-15'});

// 未知期间名回退到空起止，不抛错
assert.deepEqual({...periodRange('乱七八糟')},{start:'',end:''});
assert.deepEqual({...periodRange('')},{start:'',end:''});

// 导出侧：明细表头必须有「期间/期间起/期间止」，起止由冻结的 period 换算
assert.match(html,/'期间':\s*period,\s*'期间起':\s*range\.start,\s*'期间止':\s*range\.end/);
assert.match(html,/QUERY\.periodRange\(period\)/);
// 期间在首次落账时冻结：旧记录缺 period 时按日期补写一次，之后改口径设置不改写历史
assert.match(html,/r\.record\.period\s*\|\|\s*QUERY\.periodKey\(r\.date\)/);
assert.match(html,/rec\.period\s*=\s*rec\.period\s*\|\|\s*QUERY\.periodKey\(rec\.date\)/);
assert.match(html,/ensurePeriods\(\)/);
// 重写版页面不再展示项目编号（displayNo），旧页面的 assignDisplayNumbers 断言随结构下架

console.log('PASS 期间：起止日期换算正确，导出写起止列，期间冻结不随设置改写');
