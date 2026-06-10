<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <div class="app-layout">
    <nav class="sidebar-nav">
      <div class="logo">仓库拣货优化</div>
      <router-link to="/" class="nav-item">总览</router-link>
      <router-link to="/picking" class="nav-item">路径优化</router-link>
      <router-link to="/waves" class="nav-item">波次分配</router-link>
      <router-link to="/slots" class="nav-item">储位优化</router-link>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f8f9fa; }

.app-layout { display: flex; min-height: 100vh; }

.sidebar-nav {
  width: 180px; background: #1a237e; color: #fff; padding: 20px 0;
  display: flex; flex-direction: column; flex-shrink: 0;
}
.logo { padding: 0 16px 20px; font-size: 15px; font-weight: 700; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 12px; }
.nav-item {
  display: block; padding: 10px 20px; color: rgba(255,255,255,0.7);
  text-decoration: none; font-size: 14px; transition: all 0.2s;
}
.nav-item:hover { color: #fff; background: rgba(255,255,255,0.1); }
.nav-item.router-link-active { color: #fff; background: rgba(255,255,255,0.15); border-left: 3px solid #64B5F6; }

.main-content { flex: 1; padding: 24px; overflow: auto; }

.view h2 { margin-bottom: 20px; color: #333; }
.view h3 { margin-bottom: 12px; color: #555; font-size: 15px; }
.section { margin-top: 24px; }

.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 16px; margin-bottom: 24px; }
.stat-card { background: #fff; border-radius: 8px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); text-align: center; }
.stat-value { font-size: 28px; font-weight: 700; color: #1a237e; }
.stat-label { font-size: 12px; color: #666; margin-top: 4px; }

.loading-state { display: flex; align-items: center; gap: 12px; padding: 40px; color: #666; font-size: 14px; }
.spinner { width: 24px; height: 24px; border: 3px solid #e0e0e0; border-top-color: #2196F3; border-radius: 50%; animation: spin 0.7s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.error-state { display: flex; align-items: center; gap: 12px; padding: 20px; background: #ffebee; border-radius: 8px; color: #c62828; font-size: 14px; }
.btn-retry { padding: 4px 12px; background: #fff; border: 1px solid #ef9a9a; border-radius: 4px; color: #c62828; cursor: pointer; font-size: 12px; }
.btn-retry:hover { background: #ffcdd2; }
</style>
