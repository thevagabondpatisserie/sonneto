import fraisier from '@/assets/fraisier-class.jpg'
import buche from '@/assets/buche.jpg'
import giaVon from '@/assets/gia-von.jpg'
import lop from '@/assets/class.jpg'
import { taoApiMau } from './fixtures.js'
const api = taoApiMau({ 'fraisier-class.jpg': fraisier, 'buche.jpg': buche, 'gia-von.jpg': giaVon, 'class.jpg': lop })
export function chonTinhHuong(value) {
  api.setScenario(value)
  window.dispatchEvent(new CustomEvent('sonneto-preview-state', { detail: value }))
}
export const goiMau = (ham, params) => api.call(ham, params)
