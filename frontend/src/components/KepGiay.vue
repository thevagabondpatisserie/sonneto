<template>
  <svg v-if="!binder" aria-hidden="true" class="clip" viewBox="0 0 28 84"><path d="M9 61V14C9 0 25 0 25 14v52c0 16-22 17-22 0V23" fill="none" stroke="#595753" stroke-width="3"/><path d="M9 61V14C9 0 25 0 25 14v52c0 16-22 17-22 0V23" fill="none" stroke="#e3e1d9" stroke-width="1.6"/></svg>
  <svg v-else class="binder" viewBox="0 0 60 75" aria-hidden="true"><defs><linearGradient :id="gradient"><stop stop-color="#191a18"/><stop offset=".2" stop-color="#888b84"/><stop offset=".34" stop-color="#20241e"/><stop offset="1" stop-color="#373933"/></linearGradient></defs><path d="M8 48L11 71H50L53 48Z" :fill="`url(#${gradient})`" stroke="#131610" stroke-width="2"/><path d="M5 47H55M10 70H51" stroke="#96998c" stroke-width="3"/><path d="M17 55L22 30 18 12Q16 1 29 2Q43 0 41 13L37 31 44 55" stroke="#474943" stroke-width="4.5" fill="none"/><path d="M16 54L21 30 17 12Q16 2 29 2Q41 1 40 12L36 31 43 55" stroke="#efeee4" stroke-width="2" fill="none"/></svg>
</template>
<script setup>
import { useId } from 'vue'
defineProps({ binder: Boolean })
const gradient = `kep-${useId()}`
</script>
