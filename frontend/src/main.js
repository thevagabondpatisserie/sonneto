import { createApp } from 'vue'
import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import App from './App.vue'
import TrangChu from './pages/TrangChu.vue'
import HoSoLop from './pages/HoSoLop.vue'
import ThanhToan from './pages/ThanhToan.vue'
import BaiHoc from './pages/BaiHoc.vue'
import KhoaCuaToi from './pages/KhoaCuaToi.vue'
import SoTay from './pages/SoTay.vue'
import ChoQuan from './pages/ChoQuan.vue'
import KhongTimThay from './pages/KhongTimThay.vue'
import './styles/b10.css'
import './styles/base.css'
const router = createRouter({
  history: import.meta.env.MODE === 'preview' ? createWebHashHistory() : createWebHistory('/'),
  routes: [
    ...(import.meta.env.MODE === 'preview' ? [{ path: '/_dang-nhap', component: () => import('./pages/DangNhapMau.vue'), meta: { title: 'Đăng nhập xem thử' } }] : []),
    { path: '/', component: TrangChu, meta: { title: 'Học làm bánh online' } },
    { path: '/lop/:ma', component: HoSoLop, meta: { title: 'Hồ sơ lớp' } },
    { path: '/dat-mua/:ma', component: ThanhToan, meta: { title: 'Thanh toán' } },
    { path: '/khoa-cua-toi', component: KhoaCuaToi, meta: { title: 'Tủ của tôi' } },
    { path: '/hoc/:khoa/:bai', component: BaiHoc, meta: { title: 'Bàn học' } },
    { path: '/so-tay/:slug?', component: SoTay, meta: { title: 'Sổ tay trong bếp' } },
    { path: '/cho-quan', component: ChoQuan, meta: { title: 'Làm bánh cho quán' } },
    { path: '/:pathMatch(.*)*', component: KhongTimThay, meta: { title: 'Không tìm thấy' } },
  ],
  scrollBehavior() { return { top: 0 } },
})
router.afterEach(to => { document.title = `${to.path === '/cho-quan' && to.query.can === 'khoa' ? 'Quan tâm khoá học' : to.meta.title} · Sonneto` })
createApp(App).use(router).mount('#app')
