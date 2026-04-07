<template>
  <div id="app">
    <Navigation v-if="showNavigation" />
    <div :class="['main-content', { 'with-navigation': showNavigation }]">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Navigation from '@/components/Navigation.vue'

const route = useRoute()
const authStore = useAuthStore()

// Show navigation on all pages except login and register
const showNavigation = computed(() => {
  const publicRoutes = ['/login', '/register']
  return !publicRoutes.includes(route.path) && authStore.isAuthenticated
})
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
  background-color: #f5f7fa;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.main-content {
  min-height: 100vh;
}

.main-content.with-navigation {
  padding-top: 60px;
  min-height: calc(100vh - 60px);
}
</style>
