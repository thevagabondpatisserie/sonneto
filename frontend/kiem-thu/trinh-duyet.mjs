// Chạy trên bản build thật, không dùng Vite dev hay dữ liệu preview trong bundle.
// node kiem-thu/trinh-duyet.mjs [--anh /thu-muc-anh]
// PLAYWRIGHT_MODULE, PLAYWRIGHT_EXECUTABLE_PATH, SONNETO_TEST_WORKERS đều tuỳ chọn.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile, mkdir, stat } from 'node:fs/promises'
import { resolve, dirname, extname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { homedir } from 'node:os'
import { taoApiMau, qrMauMm } from '../src/data/fixtures.js'
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const arg = process.argv.indexOf('--anh')
const screenshots = arg >= 0 ? resolve(process.argv[arg + 1]) : process.env.SONNETO_SCREENSHOTS
if (screenshots) await mkdir(screenshots, { recursive: true })
const modPath = process.env.PLAYWRIGHT_MODULE || '/Applications/ChatGPT.app/Contents/Resources/cua_node/lib/node_modules/playwright'
const mod = (await stat(modPath)).isDirectory() ? join(modPath, 'index.mjs') : modPath
const { chromium } = await import(pathToFileURL(mod).href)
const exe = (process.env.PLAYWRIGHT_EXECUTABLE_PATH || '~/Library/Caches/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-mac-arm64/chrome-headless-shell').replace(/^~(?=\/)/, homedir())
const mime = { '.js':'text/javascript', '.css':'text/css', '.jpg':'image/jpeg', '.png':'image/png', '.ttf':'font/ttf', '.svg':'image/svg+xml', '.html':'text/html' }
const escaped = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const context = { tieu_de:'Sonneto kiểm thử', mo_ta:'Mô tả <b> & "Sonneto"', canonical:'http://localhost/', robots:'noindex,nofollow', og_anh:'', json_ld:'{"@context":"https://schema.org","@type":"WebSite","name":"Sonneto"}', csrf_token:'"csrf-kiem-thu"', noi_dung_tinh:'<h1>Nội dung tĩnh trước JavaScript</h1>' }
const html = (await readFile(resolve(root,'sonneto/www/sonneto.html'),'utf8')).replace(/\{% if json_ld is string %\}[\s\S]*?\{% endif %\}/g, context.json_ld).replace(/\{\{\s*(\w+)\s*\|\s*(\w+)\s*\}\}/g, (_, key, filter) => filter === 'e' ? escaped(context[key]) : context[key])
assert.ok(!html.includes('{{'), 'Máy chủ kiểm thử phải thay hết Jinja')
const server = createServer(async (req,res) => {
  try {
    const url = new URL(req.url,'http://localhost'), prefix = '/assets/sonneto/frontend/'
    let file
    if (url.pathname.startsWith(prefix)) file = resolve(root,'sonneto/public/frontend', url.pathname.slice(prefix.length))
    else if (url.pathname.startsWith('/anh-kiem-thu/')) file = resolve(root,'frontend/src/assets',url.pathname.split('/').pop())
    if (file && !file.startsWith(root + '/')) { res.writeHead(403); res.end(); return }
    const body = file ? await readFile(file) : html
    res.writeHead(200, { 'Content-Type': file ? mime[extname(file)] || 'application/octet-stream' : 'text/html; charset=utf-8' }); res.end(body)
  } catch { res.writeHead(404); res.end('Không tìm thấy') }
})
try { await new Promise((r,j)=>{server.once('error',j);server.listen(0,'127.0.0.1',r)}) }
catch(e) { console.error('BỊ CHẶN: môi trường không cho mở máy chủ kiểm thử trên 127.0.0.1. Claude cần chạy ngoài hộp cát.\n'+e.message); process.exit(2) }
const origin = `http://127.0.0.1:${server.address().port}`
let browser
try { browser = await chromium.launch({ executablePath:exe, headless:true }) }
catch(e) { server.close(); console.error('BỊ CHẶN: chưa khởi chạy được Chromium. Claude cần chạy ngoài hộp cát.\n'+e.message); process.exit(2) }
const jobs = []
function test(name, width, run, reducedMotion = 'no-preference') { jobs.push({name,width,run,reducedMotion}) }
async function setup(width,reducedMotion) {
  const context = await browser.newContext({viewport:{width,height:width===390?844:1000}, reducedMotion, acceptDownloads:true})
  const page = await context.newPage(); page.setDefaultTimeout(6000)
  const api=taoApiMau(), calls=[], errors=[], assets=[], state={ noteFail:false, noteDelay:0, noteGate:null, video:false, reads:0, failRead:false, formFail:false, logoutFail:false, events:[] }
  api.setScenario('chua_mua')
  await context.addCookies([{name:'user_id',value:'hoc-vien-kiem-thu',url:origin}])
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error' && !m.text().includes('Failed to load resource'))errors.push(m.text())})
  page.on('response',r=>{if(r.status()>=400&&!r.url().includes('/api/method/'))assets.push(`${r.status()} ${r.url()}`)})
  page.on('requestfailed',r=>{if(!r.url().includes('/api/method/')&&r.failure()?.errorText!=='net::ERR_ABORTED')assets.push(r.url())})
  await page.route('**/video-kiem-thu',r=>{state.reads++;return r.fulfill({contentType:'text/html',body:'<!doctype html><title>Video kiểm thử</title><p>Khung video kiểm thử</p>'})})
  await page.route('**/api/method/logout', async r => {
    const request = r.request()
    calls.push({ham:'logout',method:request.method(),csrf:request.headers()['x-frappe-csrf-token']})
    state.events.push('logout')
    if (state.logoutFail) return r.fulfill({status:417,json:{message:'Chưa kết nối được máy chủ đăng xuất.'}})
    api.setScenario('khach')
    return r.fulfill({json:{message:'ok'}})
  })
  await page.route('**/api/method/sonneto.api.*',async r=>{
    const request=r.request(),url=new URL(request.url()),ham=url.pathname.split('.').pop()
    const params=request.method()==='POST'?request.postDataJSON():Object.fromEntries(url.searchParams)
    calls.push({ham,params,method:request.method(),csrf:request.headers()['x-frappe-csrf-token']})
    try {
      if (state.formFail && ham==='gui_yeu_cau') throw new Error('Chưa gửi được yêu cầu. Anh chị thử lại giúp.')
      if (state.failRead && request.method()==='GET') throw new Error('Chưa tải được dữ liệu. Anh chị thử lại giúp.')
      if (ham==='luu_ghi_chu') { if(state.noteGate)await state.noteGate; if(state.noteDelay)await new Promise(r=>setTimeout(r,state.noteDelay)); if(state.noteFail)throw new Error('Mất mạng. Chưa lưu ghi chú.') }
      let result=await api.call(ham,params)
      if (ham==='bai_hoc'&&state.video) result.video=state.video==='tep'?{loai:'tep',url:'/private/files/bai.mp4'}:{loai:'nhung',url:'/video-kiem-thu'}
      if (ham==='luu_ghi_chu') state.events.push('note-saved')
      await r.fulfill({json:{message:result}})
    } catch(e) { await r.fulfill({status:/đăng nhập/.test(e.message)?403:417,json:{_server_messages:JSON.stringify([JSON.stringify({message:e.message})])}}) }
  })
  async function go(path) { await page.goto(origin+path); await ready() }
  async function ready() { await page.locator('#main-content').waitFor(); await page.locator('[aria-busy="true"]').waitFor({state:'hidden'}); await page.evaluate(()=>document.fonts.ready); await page.evaluate(()=>Promise.all(document.getAnimations().map(a=>a.finished.catch(()=>{})))) }
  async function clean() {
    assert.deepEqual(errors,[],'Lỗi JavaScript');assert.deepEqual(assets,[],'Tài nguyên lỗi')
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1),'Tràn ngang')
    assert.equal(await page.locator('img:not([width]), img:not([height])').count(),0,'Ảnh thiếu kích thước')
  }
  async function shot(name) { if(screenshots)await page.screenshot({path:join(screenshots,`${width}-${name}.jpg`),fullPage:true,type:'jpeg',quality:86}) }
  return {context,page,api,state,calls,go,ready,clean,shot}
}
// Kiểm giữa từng dòng chữ thật, sau cuộn, để bắt ảnh/giấy đè lên chữ.
async function readable(page) {
  const failures = await page.locator('.sheet').evaluateAll(async sheets => {
    const errors = []
    for (const sheet of sheets) {
      const walker = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT)
      let node
      while ((node = walker.nextNode())) {
        const owner = node.parentElement
        if (!node.textContent.trim() || owner.closest('svg,script,style,button,textarea,[hidden],.sr-only')) continue
        const range = document.createRange(); range.selectNodeContents(node)
        if (![...range.getClientRects()].some(r => r.width && r.height)) continue
        owner.scrollIntoView({block:'center'})
        const lines = range.getClientRects().length
        for (let i = 0; i < lines; i++) {
          let r = range.getClientRects()[i]
          window.scrollBy(0, r.y + r.height/2 - innerHeight/2)
          r = range.getClientRects()[i]
          const hit = document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)
          if (!hit || !owner.contains(hit)) errors.push({text:node.textContent.trim(),cover:hit?.tagName,cls:hit?.className})
        }
      }
    }
    return errors
  })
  assert.deepEqual(failures, [], 'Chữ bị ảnh hoặc giấy che ở giữa dòng')
  await page.evaluate(() => scrollTo(0,0))
}
async function clearClips(page) {
  const collisions = await page.locator('.sheet').evaluateAll(sheets => sheets.flatMap(sheet => {
    const label = sheet.querySelector(':scope > .label'), clip = sheet.querySelector(':scope > .clip, :scope > .binder')
    if (!label || !clip) return []
    const c = clip.getBoundingClientRect(), walker = document.createTreeWalker(label, NodeFilter.SHOW_TEXT)
    let node; const errors = []
    while ((node = walker.nextNode())) {
      const range = document.createRange(); range.selectNodeContents(node)
      for (const r of range.getClientRects()) if (r.width && r.left < c.right+4 && r.right > c.left-4 && r.top < c.bottom+4 && r.bottom > c.top-4) errors.push(node.textContent)
    }
    return errors
  }))
  assert.deepEqual(collisions, [], 'Nhãn chạm vào kẹp giấy')
}
async function checkQR(page, width) {
  const qr = page.locator('.qr svg'); await qr.waitFor()
  const metrics = await qr.evaluate(svg => {
    const box = svg.getBoundingClientRect(), wrapper = svg.parentElement, path = svg.querySelector('path').getBBox(), vb = svg.viewBox.baseVal
    const transforms = []
    for (let e = svg; e; e = e.parentElement) {
      const m = new DOMMatrix(getComputedStyle(e).transform)
      transforms.push([m.a,m.b,m.c,m.d])
    }
    return {width:box.width,height:box.height,background:getComputedStyle(wrapper).backgroundColor,svgBackground:getComputedStyle(svg).backgroundColor,padding:parseFloat(getComputedStyle(wrapper).paddingLeft),quiet:[path.x-vb.x,path.y-vb.y,vb.width-path.x-path.width,vb.height-path.y-path.height],transforms}
  })
  assert.ok(metrics.width >= (width===390?220:260)-.1, JSON.stringify(metrics))
  assert.ok(Math.abs(metrics.width-metrics.height)<.1,'QR phải vuông')
  assert.equal(metrics.background,'rgb(255, 250, 238)','Nền QR phải tiệp màu giấy')
  const lines = await page.locator('.payment-amount').evaluate(e => { const r = document.createRange(); r.selectNodeContents(e); return { rows: new Set([...r.getClientRects()].map(x => Math.round(x.top))).size, fits: e.scrollWidth <= e.clientWidth } })
  assert.deepEqual(lines, { rows: 1, fits: true }, 'Số tiền và chữ đ phải cùng một dòng')
  assert.ok(metrics.quiet.every(x=>x>=4),'QR cần viền trắng trống ít nhất bốn module')
  assert.ok(metrics.transforms.every(([a,b,c,d])=>Math.abs(b)<.0001&&Math.abs(c)<.0001&&a>0&&d>0),'QR và giấy chứa QR phải nằm thẳng')
}
for (const width of [390,1440]) {
  test('mọi màn',width,async t=>{
    const {maDon}=await t.api.call('tao_don',{khoa:'fraisier-entremets'})
    for(const [name,path] of [['tu-lop','/'],['ho-so','/lop/fraisier-entremets'],['thanh-toan',`/dat-mua/${maDon}`],['tu-cua-toi','/khoa-cua-toi'],['ban-hoc','/hoc/fraisier-entremets/do-mousse'],['so-tay','/so-tay'],['bai-viet','/so-tay/mousse-va-nhan'],['cho-quan','/cho-quan'],['de-lai-so','/cho-quan?can=khoa&khoa=fraisier-entremets'],['404','/khong-co-trang-nay']]) {
      await t.go(path);await t.clean();await clearClips(t.page)
      if (['ho-so','ban-hoc','so-tay','bai-viet'].includes(name)) await readable(t.page)
      if (name==='thanh-toan') {
        assert.equal(await t.page.locator('.qr svg').getAttribute('width'),null)
        await checkQR(t.page,width)
      }
      if (name==='tu-cua-toi') assert.ok(await t.page.locator('.pending').evaluate(e => Boolean(e.compareDocumentPosition(document.querySelector('.personal-cabinet')) & Node.DOCUMENT_POSITION_FOLLOWING)))
      if (name==='ban-hoc') {
        assert.equal(await t.page.locator('.skip-link').evaluate(e=>e.matches(':focus-visible')),false)
        assert.equal(await t.page.locator('.skip-link').evaluate(e=>getComputedStyle(e).clipPath),'inset(50%)')
      }
      if (name==='cho-quan') assert.ok(await t.page.locator('.business-steps li').evaluateAll(items=>items.every(li=>li.querySelector('.label').offsetLeft===li.querySelector('h2').offsetLeft && getComputedStyle(li.querySelector('.label')).paddingLeft==='0px')))
      if (name==='de-lai-so') {
        await t.page.getByRole('heading',{name:'Hẹn anh chị ở lớp làm bánh.'}).waitFor()
        assert.match(await t.page.title(),/Quan tâm khoá học/)
        assert.doesNotMatch(await t.page.locator('.cover').innerText(),/Làm bánh cho quán|quán cà phê/)
      }
      await t.shot(name)
    }
  })
  test('ghi danh không giới hạn và QR có kích thước mm',width,async t=>{
    t.api.setScenario('khong_gioi_han');await t.go('/khoa-cua-toi')
    assert.equal(await t.page.getByText('Không giới hạn ngày học',{exact:true}).count(),2)
    const folder=t.page.locator('.folder').first()
    assert.match(await folder.innerText(),/Vào học/);assert.doesNotMatch(await folder.innerText(),/Hết hạn|gia hạn/)
    await folder.click();await t.page.waitForURL(/\/hoc\//);await t.ready()
    await t.page.getByText('Không giới hạn ngày học',{exact:true}).waitFor();await t.clean()
    t.api.setScenario('chua_mua');const {maDon}=await t.api.call('tao_don',{khoa:'fraisier-entremets'})
    t.api.orders.get(maDon).qr=qrMauMm
    await t.go(`/dat-mua/${maDon}`);assert.match(await t.page.locator('.qr svg').getAttribute('width'),/mm$/)
    await checkQR(t.page,width);await t.clean();await t.shot('qr-mm')
  })
  test('bấm giữa mọi bìa, đóng và mở bìa cuối',width,async t=>{
    const paths=['/lop/fraisier-entremets','/lop/buche-de-noel','/lop/gia-von-bep-banh','/so-tay','/cho-quan']
    for(let i=0;i<paths.length;i++) {
      await t.go('/'); const folder=t.page.locator('.folder').nth(i); await folder.scrollIntoViewIfNeeded(); const b=await folder.boundingBox(); await t.page.mouse.click(b.x+b.width/2,b.y+b.height/2); await t.page.waitForURL(origin+paths[i]);await t.ready();await t.clean()
      await t.page.getByRole('link',{name:'← Về tủ',exact:true}).click(); await t.page.waitForURL(origin+'/');await t.ready()
    }
    const last=t.page.locator('.folder').last();await last.click();await t.page.waitForURL(origin+'/cho-quan')
  })
  test('rỗng, hết hạn, lỗi và thử lại',width,async t=>{
    t.api.setScenario('rong');await t.go('/');assert.equal(await t.page.locator('.folder').count(),3);await t.clean();await t.shot('tu-rong')
    await t.go('/khoa-cua-toi');await t.page.getByText('Tủ đang chờ lớp đầu tiên.').waitFor();await t.clean()
    await t.go('/so-tay');await t.page.getByText('Trang mới đang được viết.').waitFor();await t.clean()
    t.api.setScenario('het_han');await t.go('/lop/fraisier-entremets');await t.page.getByRole('button',{name:'Gia hạn lớp',exact:true}).waitFor();await t.clean()
    await t.go('/hoc/fraisier-entremets/do-mousse');await t.page.getByRole('alert').filter({hasText:'hết hạn'}).waitFor();await t.page.getByRole('heading',{name:'Lớp đã hết hạn'}).waitFor();await t.page.getByRole('link',{name:'Gia hạn lớp',exact:true}).waitFor();assert.equal(await t.page.getByRole('button',{name:'Thử lại',exact:true}).count(),0);await t.clean();await t.shot('het-han')
    t.api.setScenario('chua_mua');const {maDon}=await t.api.call('tao_don',{khoa:'fraisier-entremets'})
    t.state.failRead=true
    for (const path of ['/', '/lop/fraisier-entremets', `/dat-mua/${maDon}`, '/khoa-cua-toi', '/hoc/fraisier-entremets/do-mousse', '/so-tay/mousse-va-nhan']) {
      await t.go(path);await t.page.getByRole('button',{name:'Thử lại',exact:true}).waitFor();await t.clean()
    }
    await t.go('/so-tay');await t.page.getByRole('button',{name:'Thử lại',exact:true}).waitFor();t.state.failRead=false;await t.page.getByRole('button',{name:'Thử lại',exact:true}).click();await t.ready();await t.page.getByRole('link',{name:'Đọc bài viết'}).waitFor();await t.clean()
  })
}
test('đường mua từ đăng nhập đến mở lớp, huỷ đơn và CSRF',390,async t=>{
  t.api.setScenario('khach');await t.go('/lop/fraisier-entremets')
  await t.page.route('**/login?redirect-to=*',async r=>{ t.api.setScenario('chua_mua');const target=new URL(r.request().url()).searchParams.get('redirect-to'); await r.fulfill({status:302,headers:{location:target},body:''}) })
  assert.equal(await t.page.getByRole('link',{name:'Đăng nhập rồi mua lớp'}).getAttribute('href'),'/login?redirect-to=%2Flop%2Ffraisier-entremets')
  await t.page.getByRole('link',{name:'Đăng nhập rồi mua lớp'}).click();await t.page.getByRole('button',{name:'Mua lớp',exact:true}).click();await t.page.waitForURL(/\/dat-mua\//);await t.ready()
  assert.ok(await t.page.locator('.payment-amount').evaluate(e=>parseFloat(getComputedStyle(e).fontSize)>=40));assert.equal(await t.page.getByText(/đếm ngược/i).count(),0)
  const ma=t.page.url().split('/').pop();t.api.orders.get(ma).trangThai='Đã thanh toán'
  await t.page.getByRole('button',{name:'Kiểm tra thanh toán'}).click();await t.page.getByRole('link',{name:'Mở tủ của tôi để vào học'}).click();await t.ready();await t.page.getByRole('link').filter({hasText:'Fraisier & entremets'}).click();await t.page.waitForURL(/\/hoc\//)
  await t.go('/lop/buche-de-noel');await t.page.getByRole('button',{name:'Mua lớp',exact:true}).click();await t.page.waitForURL(/\/dat-mua\//);await t.ready();await t.page.getByRole('button',{name:'Huỷ đơn',exact:true}).click();await t.page.getByRole('button',{name:'Xác nhận huỷ đơn'}).click();await t.page.getByText('Đã huỷ',{exact:true}).waitFor()
  const writes=t.calls.filter(c=>['tao_don','huy_don'].includes(c.ham));assert.equal(writes.length,3);for(const c of writes){assert.equal(c.method,'POST');assert.equal(c.csrf,'csrf-kiem-thu')};await t.clean()
})
test('ghi chú lỗi, đổi bài khi đang lưu, iframe không tải lại, TXT và bàn phím',390,async t=>{
  t.state.video=true;await t.go('/hoc/fraisier-entremets/do-mousse');await t.page.locator('iframe').waitFor();const videoReads=t.state.reads
  await t.page.keyboard.press('Tab');await t.page.locator('.skip-link').focus();assert.equal(await t.page.locator('.skip-link').evaluate(e=>e.matches(':focus-visible')),true)
  assert.equal(await t.page.locator('.skip-link').evaluate(e=>getComputedStyle(e).clipPath),'none')
  await t.page.locator('h1').click();assert.equal(await t.page.locator('.skip-link').evaluate(e=>getComputedStyle(e).clipPath),'inset(50%)')
  await t.page.getByRole('tab',{name:'Nguyên liệu',exact:true}).focus();await t.page.keyboard.press('ArrowRight');await t.page.getByRole('tabpanel',{name:'Các bước',exact:true}).waitFor();assert.equal(await t.page.locator('.lesson-steps button').count(),0)
  await t.page.keyboard.press('ArrowRight');await t.page.getByRole('tabpanel',{name:'Ghi chú',exact:true}).waitFor()
  t.state.noteFail=true;await t.page.locator('#note').fill('Giữ chữ khi mất mạng');await t.page.getByRole('button',{name:'Thử lưu lại'}).waitFor();assert.equal(await t.page.locator('#note').inputValue(),'Giữ chữ khi mất mạng');await t.shot('ghi-chu-loi')
  t.state.noteFail=false;await t.page.getByRole('button',{name:'Thử lưu lại'}).click();await t.page.getByText('Đã lưu',{exact:true}).waitFor()
  assert.equal(t.state.reads,videoReads,'Đổi ngăn làm iframe tải lại')
  t.state.noteDelay=350;await t.page.locator('#note').fill('Nháp riêng bài mousse');await t.page.getByRole('link',{name:'Bài sau →',exact:true}).click();await t.ready();await t.page.getByRole('tab',{name:'Ghi chú',exact:true}).click();await t.page.locator('#note').fill('Nháp bài hoàn thiện');await t.page.getByText('Đã lưu',{exact:true}).waitFor()
  const notes=t.calls.filter(c=>c.ham==='luu_ghi_chu');assert.ok(notes.some(c=>c.params.bai==='do-mousse'&&c.params.noi_dung==='Nháp riêng bài mousse'));assert.ok(notes.some(c=>c.params.bai==='hoan-thien'&&c.params.noi_dung==='Nháp bài hoàn thiện'))
  await t.page.getByRole('tab',{name:'Nguyên liệu',exact:true}).click();for(let i=0;i<5;i++)await t.page.getByRole('button',{name:'Tăng số mẻ'}).click();assert.equal(await t.page.getByRole('button',{name:'Tăng số mẻ'}).isDisabled(),true)
  const download=t.page.waitForEvent('download');await t.page.getByRole('button',{name:'Tải phiếu công thức TXT'}).click();const d=await download;const txt=await readFile(await d.path(),'utf8');assert.match(txt,/6 mẻ/);assert.match(txt,/Sữa tươi: 1.500 g/)
  await t.page.getByRole('button',{name:'Đánh dấu đã học xong'}).click();await t.page.getByRole('button',{name:'Đã học xong bài này'}).waitFor();await t.clean()
  t.state.video='tep';await t.go('/hoc/fraisier-entremets/do-mousse');await t.page.locator('video[controls]').waitFor();assert.equal(await t.page.locator('iframe').count(),0,'Tệp video không được mở bằng iframe')
})
test('đăng xuất đợi ghi chú, POST kèm CSRF và tải trang chủ thật',390,async t=>{
  await t.go('/hoc/fraisier-entremets/do-mousse');await t.page.getByRole('tab',{name:'Ghi chú',exact:true}).click()
  let release; t.state.noteGate=new Promise(resolve=>{release=resolve})
  await t.page.locator('#note').fill('Lưu trước khi đăng xuất')
  await t.page.getByRole('link',{name:'Tủ của tôi ↗'}).click();await t.ready()
  assert.deepEqual(t.state.events,[],'Ghi chú phải còn đang lưu khi bấm đăng xuất')
  await t.page.evaluate(()=>{window.__sonnetoDocumentMarker='trang-cu'})
  await t.page.getByRole('button',{name:'Đăng xuất',exact:true}).click()
  assert.equal(await t.page.getByRole('button',{name:'Đang đăng xuất…'}).isDisabled(),true)
  assert.equal(t.calls.filter(c=>c.ham==='logout').length,0,'Chưa lưu xong thì chưa được POST logout')
  release()
  await t.page.waitForURL(origin+'/');await t.ready()
  assert.deepEqual(t.state.events,['note-saved','logout'])
  assert.equal(await t.page.evaluate(()=>window.__sonnetoDocumentMarker),undefined,'Phải tải tài liệu mới sau đăng xuất')
  const call=t.calls.find(c=>c.ham==='logout');assert.equal(call.method,'POST');assert.equal(call.csrf,'csrf-kiem-thu');await t.clean()
})
test('đăng xuất hỏi lại khi lưu lỗi, ở lại, lỗi POST và thử lại',1440,async t=>{
  await t.go('/hoc/fraisier-entremets/do-mousse');await t.page.getByRole('tab',{name:'Ghi chú',exact:true}).click()
  t.state.noteFail=true;await t.page.locator('#note').fill('Bản nháp cần giữ')
  await t.page.getByRole('link',{name:'Tủ của tôi ↗'}).click();await t.ready()
  await t.page.getByRole('button',{name:'Đăng xuất',exact:true}).click()
  await t.page.getByRole('region',{name:'Xác nhận đăng xuất'}).waitFor()
  assert.equal(t.calls.filter(c=>c.ham==='logout').length,0)
  assert.ok(await t.page.evaluate(()=>Object.keys(localStorage).some(k=>k.startsWith('sonneto-note:')&&localStorage[k]==='Bản nháp cần giữ')))
  await t.page.getByRole('button',{name:'Ở lại để lưu ghi chú'}).click();assert.equal(t.page.url(),origin+'/khoa-cua-toi')
  t.state.logoutFail=true;await t.page.getByRole('button',{name:'Đăng xuất',exact:true}).click()
  await t.page.getByRole('button',{name:'Vẫn đăng xuất'}).click();await t.page.getByRole('alert').filter({hasText:'Chưa đăng xuất được'}).waitFor()
  assert.equal(t.page.url(),origin+'/khoa-cua-toi');t.state.logoutFail=false
  await t.page.getByRole('button',{name:'Vẫn đăng xuất'}).click();await t.page.waitForURL(origin+'/');await t.ready()
  assert.ok(await t.page.evaluate(()=>Object.keys(localStorage).some(k=>k.startsWith('sonneto-note:')&&localStorage[k]==='Bản nháp cần giữ')))
  for(const call of t.calls.filter(c=>c.ham==='logout')){assert.equal(call.method,'POST');assert.equal(call.csrf,'csrf-kiem-thu')}
  await t.clean()
})
for(const reduced of ['reduce','no-preference']) test('chuyển động '+reduced,1440,async t=>{
  await t.page.goto(origin+'/');await t.page.locator('.folder').first().waitFor()
  if(reduced==='reduce') { assert.equal(await t.page.evaluate(()=>document.getAnimations().length),0);assert.equal(await t.page.locator('[data-motion]').count(),0) }
  else { await t.page.waitForFunction(()=>document.getAnimations().length>0);const first=await t.page.locator('.folder').first().getAttribute('data-motion');await t.ready();await t.page.locator('.folder').first().click();await t.page.locator('.sheet').first().waitFor();await t.page.waitForFunction(()=>document.querySelector('.sheet')?.dataset.motion!==undefined);const next=await t.page.locator('.sheet').first().getAttribute('data-motion');assert.notEqual(first,next);const frames=await t.page.evaluate(()=>document.getAnimations().flatMap(a=>a.effect.getKeyframes().map(k=>k.transform)));assert.ok(frames.every(x=>!/(?:rotate[XY]|perspective|matrix3d)/.test(x||'')));await t.ready() }
  await t.clean()
},reduced)
test('thanh toán chỉ hỏi trạng thái khi trang hiện',1440,async t=>{
  const {maDon}=await t.api.call('tao_don',{khoa:'fraisier-entremets'});await t.page.clock.install();await t.go(`/dat-mua/${maDon}`)
  const count=()=>t.calls.filter(c=>c.ham==='don_hang').length
  const first=count();await t.page.clock.runFor(20001);await t.page.waitForFunction(()=>!document.querySelector('button:disabled'));assert.equal(count(),first+1)
  await t.page.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))});await t.page.clock.runFor(60000);assert.equal(count(),first+1)
  await t.page.evaluate(()=>{Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))});await t.page.clock.runFor(20001);await t.page.waitForFunction(()=>!document.querySelector('button:disabled'));assert.equal(count(),first+2)
})
test('form chung giữ nội dung lỗi, gửi được và nhãn chưa mở bán',390,async t=>{
  t.api.setScenario('chua_mo_ban');await t.go('/lop/fraisier-entremets');await t.page.getByRole('link',{name:'Để lại số, Sonneto báo khi mở lớp'}).click();await t.ready();await t.page.getByLabel('Tên anh chị').fill('Lan');await t.page.getByLabel('Điện thoại hoặc Zalo').fill('0901234567');await t.page.getByLabel('Vài dòng về việc anh chị cần').fill('Xin báo khi mở lớp');t.state.formFail=true;await t.page.getByRole('button',{name:'Gửi yêu cầu'}).click();await t.page.getByRole('button',{name:'Thử gửi lại'}).waitFor();assert.equal(await t.page.getByLabel('Vài dòng về việc anh chị cần').inputValue(),'Xin báo khi mở lớp');t.state.formFail=false;await t.page.getByRole('button',{name:'Thử gửi lại'}).click();await t.page.getByText('Đã nhận yêu cầu. Sonneto sẽ liên hệ với anh chị.').waitFor();const c=t.calls.find(c=>c.ham==='gui_yeu_cau');assert.equal(c.params.khoa,'fraisier-entremets');assert.equal(c.params.can,'khoa');assert.equal(c.csrf,'csrf-kiem-thu');await t.clean()
})
let cursor=0,failed=0;const started=Date.now()
async function worker() {
  while(cursor<jobs.length) {
    const job=jobs[cursor++];let t
    try { t=await setup(job.width,job.reducedMotion);await job.run(t);console.log(`ĐẠT ${job.width} / ${job.name}`) }
    catch(e) { failed++;console.error(`LỖI ${job.width} / ${job.name}: ${e.stack}`);if(t&&screenshots)await t.shot('loi-'+job.name.replaceAll(' ','-')).catch(()=>{}) }
    finally { await t?.context.close() }
  }
}
try { await Promise.all(Array.from({length:Number(process.env.SONNETO_TEST_WORKERS||4)},()=>worker())) }
finally { await browser.close();await new Promise(r=>server.close(r)) }
console.log(`${jobs.length-failed}/${jobs.length} nhóm đạt, ${((Date.now()-started)/1000).toFixed(1)} giây.`)
if(Date.now()-started>=60000){console.error('LỖI: bộ kiểm trình duyệt vượt một phút');failed++}
process.exitCode=failed?1:0
