import { chonChuyenDong } from './logic.js'
let truoc = null
try { const x = sessionStorage.getItem('sonneto-motion'); truoc = x === null ? null : Number(x) } catch {}
export const motionSettings = { full: false }
export function giayVao(root = document) {
  if (!motionSettings.full && matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const chosen = chonChuyenDong(truoc)
  truoc = chosen
  try { sessionStorage.setItem('sonneto-motion', String(chosen)) } catch {}
  const motions = ['translateX(-65px) rotate(-7deg)', 'translateX(65px) rotate(6deg)', 'translateY(60px) rotate(-4deg)', 'scale(.92) rotate(5deg)']
  root.querySelectorAll('.sheet,.folder').forEach((paper, i) => {
    const resting = getComputedStyle(paper).transform
    paper.dataset.motion = String(chosen)
    paper.getAnimations().forEach(a => a.cancel())
    const entrance = paper.matches('.payment .cover') ? ['translateX(-65px)', 'translateX(65px)', 'translateY(60px)', 'scale(.92)'][chosen] : motions[chosen]
    paper.animate([{ transform: entrance + (resting === 'none' ? '' : ' ' + resting), opacity: .3 }, { transform: resting, opacity: 1 }], { duration: 650, delay: Math.min(i * 80, 240), easing: 'cubic-bezier(.18,.8,.23,1)' })
  })
}
