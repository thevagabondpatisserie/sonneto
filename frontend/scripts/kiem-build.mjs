// Build hai lần từ cùng cây nguồn, so byte toàn bộ đầu ra, không thay Git.
import { spawnSync } from 'node:child_process'
import { readFileSync, readdirSync } from 'node:fs'
import { dirname, resolve, relative } from 'node:path'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
const frontend = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const root = resolve(frontend, '..')
function run(args) {
  const result = spawnSync(process.execPath, args, { cwd: frontend, stdio: 'inherit' })
  if (result.status !== 0) process.exit(result.status || 1)
}
function files(dir) { return readdirSync(dir, {withFileTypes:true}).flatMap(e=>e.isDirectory()?files(resolve(dir,e.name)):[resolve(dir,e.name)]) }
function snapshot() {
  return Object.fromEntries([...files(resolve(root,'sonneto/public/frontend')),resolve(root,'sonneto/www/sonneto.html')].sort().map(file=>[relative(root,file),createHash('sha256').update(readFileSync(file)).digest('hex')]))
}
function build() { run(['node_modules/vite/bin/vite.js','build']);run(['scripts/chep-trang.mjs']) }
build();const first=snapshot();build();assert.deepEqual(snapshot(),first,'Hai lần build không trùng byte')
const js=files(resolve(root,'sonneto/public/frontend')).filter(f=>f.endsWith('.js')).map(f=>readFileSync(f,'utf8')).join('\n')
for(const forbidden of ['DON-MAU-', 'SONNETO XEM THU', 'Ngân hàng minh hoạ', '240.000', 'Mousse vani'])assert.ok(!js.includes(forbidden),`Dữ liệu mẫu lọt vào bản thật: ${forbidden}`)
assert.equal(readFileSync(resolve(root,'sonneto/www/sonneto.html'),'utf8'),readFileSync(resolve(root,'sonneto/public/frontend/index.html'),'utf8'))
console.log(`ĐẠT: ${Object.keys(first).length} tệp đầu ra trùng byte qua hai lần build. Không thấy chuỗi dữ liệu mẫu trong JavaScript bản thật.`)
console.log(JSON.stringify(first,null,2))
