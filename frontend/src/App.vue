<script setup>
import { ref } from 'vue'

const health = ref(null)
const healthError = ref('')
const helloMessage = ref('')
const question = ref('用一句话说明你现在运行在哪个环境里')
const answer = ref('')
const chatError = ref('')
const loading = ref({ health: false, hello: false, chat: false })

const currentHost = window.location.host || 'localhost'
const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname)

async function checkHealth() {
  loading.value.health = true
  healthError.value = ''
  health.value = null
  try {
    const res = await fetch('/api/health')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    health.value = await res.json()
  } catch (err) {
    healthError.value = String(err.message || err)
  } finally {
    loading.value.health = false
  }
}

async function sayHello() {
  loading.value.hello = true
  helloMessage.value = ''
  try {
    const res = await fetch('/api/hello')
    const data = await res.json()
    helloMessage.value = data.message || JSON.stringify(data)
  } catch (err) {
    helloMessage.value = `调用失败：${err.message || err}`
  } finally {
    loading.value.hello = false
  }
}

async function askAi() {
  loading.value.chat = true
  answer.value = ''
  chatError.value = ''
  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: question.value })
    })
    const data = await res.json()
    if (!data.ok) throw new Error(data.error || '未知错误')
    answer.value = data.answer
  } catch (err) {
    chatError.value = String(err.message || err)
  } finally {
    loading.value.chat = false
  }
}
</script>

<template>
  <main class="page">
    <header class="hero">
      <p class="badge">Vue + FastAPI · 部署链路验证</p>
      <h1>前端与后端已经跑在同一个容器里</h1>
      <p class="sub">
        当前访问地址：<code>{{ currentHost }}</code>
        <span v-if="isLocal" class="tag">本地</span>
        <span v-else class="tag tag-online">公网</span>
      </p>
    </header>

    <section class="card">
      <div class="card-head">
        <h2>1. 后端存活检查</h2>
        <button :disabled="loading.health" @click="checkHealth">
          {{ loading.health ? '请求中…' : '请求 /api/health' }}
        </button>
      </div>
      <p class="hint">验证 FastAPI 进程是否正常、环境变量是否注入成功。</p>
      <pre v-if="health" class="output ok">{{ JSON.stringify(health, null, 2) }}</pre>
      <p v-if="healthError" class="output error">{{ healthError }}</p>
    </section>

    <section class="card">
      <div class="card-head">
        <h2>2. 接口连通</h2>
        <button :disabled="loading.hello" @click="sayHello">
          {{ loading.hello ? '请求中…' : '请求 /api/hello' }}
        </button>
      </div>
      <p class="hint">确认 Vue 静态页面与 API 在同一域名下，没有跨域问题。</p>
      <p v-if="helloMessage" class="output ok">{{ helloMessage }}</p>
    </section>

    <section class="card">
      <div class="card-head">
        <h2>3. 调用云端模型</h2>
        <button :disabled="loading.chat" @click="askAi">
          {{ loading.chat ? '等待模型…' : '发送请求' }}
        </button>
      </div>
      <p class="hint">确认服务器能出网、API Key 通过环境变量生效。</p>
      <textarea v-model="question" rows="3" placeholder="输入一个问题"></textarea>
      <p v-if="answer" class="output ok">{{ answer }}</p>
      <p v-if="chatError" class="output error">{{ chatError }}</p>
    </section>

    <footer class="foot">
      <span>单容器部署 · 前端由 FastAPI 直接托管</span>
    </footer>
  </main>
</template>
